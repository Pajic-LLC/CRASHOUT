"""Preflight the same DXC → Metal converter path used by CRASHOUT's Mac cook.

This is a toolchain diagnostic, not a replacement for the normal native game
build and save/restart smoke. No software is downloaded or installed here.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tempfile


TOOL_SOURCES = {
    "dxc": "https://github.com/microsoft/DirectXShaderCompiler",
    "metal-shaderconverter": "https://developer.apple.com/metal/shader-converter/",
}
MAX_PROBE_BYTES = 4 * 1024 * 1024


def executable(variable: str, fallback: str) -> Path:
    value = os.environ.get(variable) or shutil.which(fallback)
    if not value:
        raise ValueError(f"Missing {fallback}: provision it on the runner or set {variable}. "
                         f"Official source: {TOOL_SOURCES[fallback]}")
    path = Path(value).expanduser()
    if not path.is_file() or not os.access(path, os.X_OK):
        raise ValueError(f"{variable} is not an executable file: {path}")
    return path.resolve()


def toolchain() -> tuple[Path, Path]:
    """Report every unavailable tool in one failure, not sequential CI retries."""
    paths, errors = [], []
    for variable, fallback in (("VICE_DXC", "dxc"),
                               ("VICE_METAL_SHADER_CONVERTER", "metal-shaderconverter")):
        try:
            paths.append(executable(variable, fallback))
        except (OSError, ValueError) as error:
            errors.append(str(error))
    if errors:
        raise ValueError("\n".join(errors))
    return paths[0], paths[1]


def run(tool: Path, *args: str | Path) -> str:
    result = subprocess.run([str(tool), *map(str, args)], capture_output=True,
                            timeout=20, text=True, check=False)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "(no diagnostics)"
        raise ValueError(f"{tool.name} exited {result.returncode}: {detail}")
    return (result.stdout + result.stderr).strip()


def read_probe(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file() or not 0 < path.stat().st_size <= MAX_PROBE_BYTES:
        raise ValueError(f"Missing or oversized shader probe output: {path.name}")
    return path.read_bytes()


def require_container(path: Path, marker: bytes):
    data = read_probe(path)
    if len(data) <= len(marker) or not data.startswith(marker):
        raise ValueError(f"Invalid shader container: {path.name}")


def require_dxil(path: Path):
    """A DXBC tag alone does not distinguish legacy D3D bytecode from DXIL.

    Structural checks follow Microsoft's documented DXIL container format.
    The real compiler and converter still own validation of the program.
    """
    data = read_probe(path)
    if len(data) < 32 or data[:4] != b"DXBC":
        raise ValueError("Expected a DXIL container, not SPIR-V or other bytecode")
    major, minor, size, count = struct.unpack_from("<HHII", data, 20)
    table_end = 32 + count * 4
    if (major, minor) != (1, 0) or size != len(data) or not count or table_end > size:
        raise ValueError("Invalid DXIL container header")
    spans = []
    dxil = []
    for i in range(count):
        off, = struct.unpack_from("<I", data, 32 + i * 4)
        if off < table_end or off + 8 > size:
            raise ValueError("Invalid DXIL part-table offset")
        part_size, = struct.unpack_from("<I", data, off + 4)
        end = off + 8 + part_size
        if end > size:
            raise ValueError("Truncated DXIL part")
        spans.append((off, end))
        if data[off:off + 4] == b"DXIL":
            dxil.append(data[off + 8:end])
    sorted_spans = sorted(spans)
    if any(left[1] > right[0] for left, right in zip(sorted_spans, sorted_spans[1:])):
        raise ValueError("Overlapping DXIL parts")
    if len(dxil) != 1 or len(dxil[0]) < 24 or dxil[0][8:12] != b"DXIL":
        raise ValueError("No unique DXIL program in the DXBC container")
    program = dxil[0]
    words, = struct.unpack_from("<I", program, 4)
    bitcode_offset, bitcode_size = struct.unpack_from("<II", program, 16)
    begin = 8 + bitcode_offset
    end = begin + bitcode_size
    if words * 4 != len(program) or begin < 24 or end > len(program) or bitcode_size < 4:
        raise ValueError("Malformed DXIL program bounds")
    if program[begin:begin + 4] != b"BC\xc0\xde":
        raise ValueError("DXIL program does not contain LLVM bitcode")


def no_duplicate_keys(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError(f"Duplicate reflection entry: {key}")
        values[key] = value
    return values


def require_reflection(assembly: Path, reflection: Path):
    text = read_probe(assembly).decode("utf-8")
    if not re.search(r"^;\s+ProbeData\s+cbuffer\s+\S+\s+\S+\s+\S+\s+cb0(?:,space0)?\s+1\s*$",
                     text, re.M):
        raise ValueError("DXC did not report the expected b0 ProbeData binding")
    data = json.loads(read_probe(reflection), object_pairs_hook=no_duplicate_keys)
    roots = data.get("TopLevelArgumentBuffer") if isinstance(data, dict) else None
    if not isinstance(roots, list) or len(roots) != 1 or not isinstance(roots[0], dict):
        raise ValueError("Metal reflection did not preserve the unique probe resource")
    entry = roots[0]
    if entry.get("Type") != "CBV" or any(type(entry.get(k)) is not int for k in ("Slot", "Space", "EltOffset", "Size")):
        raise ValueError("Invalid Metal CBV reflection metadata")
    if (entry["Slot"], entry["Space"]) != (0, 0) or entry["EltOffset"] < 0 or entry["EltOffset"] % 8:
        raise ValueError("Metal CBV reflection binding or offset changed")
    if entry["Size"] < 24 or entry["Size"] % 24:
        raise ValueError("Metal CBV reflection descriptor size changed")


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(dxc: Path, msc: Path) -> dict:
    # Record exact executable identities. A later qualified build must still
    # separately bind its dependencies, source, commands and test artifacts.
    receipt = dict(dxc_version=run(dxc, "--version"), msc_version=run(msc, "--version"),
                   dxc_sha256=sha256(dxc), msc_sha256=sha256(msc), probes={})
    if not receipt["dxc_version"] or not receipt["msc_version"]:
        raise ValueError("Both compiler tool versions must be available")
    with tempfile.TemporaryDirectory(prefix="crashout-metal-toolchain-") as tmp:
        root = Path(tmp)
        source = root / "probe.hlsl"
        source.write_text(
            "cbuffer ProbeData : register(b0) { float4 probe_value; };\n"
            "float4 probe_vs(uint id : SV_VertexID) : SV_Position {\n"
            "    return float4(probe_value.xy + float2(float(id & 1u), float(id >> 1u)), 0, 1);\n}\n"
            "float4 probe_ps() : SV_Target { return probe_value; }\n",
            encoding="utf-8",
        )
        for stage, profile, entry in (("vertex", "vs_6_6", "probe_vs"),
                                      ("fragment", "ps_6_6", "probe_ps")):
            dxil = root / (stage + ".dxil")
            assembly = root / (stage + ".dxc.txt")
            metallib = root / (stage + ".metallib")
            reflection = root / (stage + ".metal.json")
            # Match VICE's ordinary release shader-cooker flags.
            run(dxc, "-T", profile, "-E", entry, "-HV", "2021", "-Ges", "-WX",
                "-Zpr", "-O3", "-Qstrip_debug", "-Fc", assembly, "-Fo", dxil, source)
            require_dxil(dxil)
            flags = ["--positionInvariance"] if stage == "vertex" else []
            run(msc, dxil, "-o", metallib, "--output-reflection-file", reflection, *flags)
            require_container(metallib, b"MTLB")
            require_reflection(assembly, reflection)
            receipt["probes"][stage] = {p.suffix[1:] if p not in (assembly, reflection) else
                                        ("assembly" if p == assembly else "reflection"): sha256(p)
                                        for p in (dxil, assembly, metallib, reflection)}
    # Prevent a tool changing during the two probes from being blessed.
    if sha256(dxc) != receipt["dxc_sha256"] or sha256(msc) != receipt["msc_sha256"]:
        raise ValueError("Compiler executable changed during preflight")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("This preflight runs on the actual macOS ARM64 cook runner.")
    try:
        dxc, msc = toolchain()
        print(json.dumps(verify(dxc, msc), sort_keys=True))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
