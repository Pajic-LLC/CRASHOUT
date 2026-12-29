"""Preflight the same DXC → Metal converter path used by CRASHOUT's Mac cook."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile


def executable(variable: str, fallback: str) -> Path:
    value = os.environ.get(variable) or shutil.which(fallback)
    if not value:
        raise ValueError(f"Missing {fallback}: provision it on the runner or set {variable}. "
                         "For the Apple converter see https://developer.apple.com/metal/shader-converter/.")
    path = Path(value).expanduser()
    if not path.is_file() or not os.access(path, os.X_OK):
        raise ValueError(f"{variable or fallback} is not an executable file: {path}")
    return path.resolve()


def run(tool: Path, *args: str | Path) -> str:
    result = subprocess.run([str(tool), *map(str, args)], capture_output=True,
                            timeout=20, text=True, check=False)
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip() or "(no diagnostics)"
        raise ValueError(f"{tool.name} exited {result.returncode}: {detail}")
    return (result.stdout + result.stderr).strip()


def require_container(path: Path, marker: bytes):
    if not path.is_file() or path.stat().st_size <= len(marker):
        raise ValueError(f"No shader container written: {path.name}")
    with path.open("rb") as f:
        if f.read(len(marker)) != marker:
            raise ValueError(f"Invalid shader container: {path.name}")


def verify(dxc: Path, msc: Path) -> dict[str, str]:
    receipt = dict(dxc_version=run(dxc, "--version"), msc_version=run(msc, "--version"))
    with tempfile.TemporaryDirectory(prefix="crashout-metal-toolchain-") as tmp:
        root = Path(tmp)
        source = root / "probe.hlsl"
        dxil = root / "probe.dxil"
        metallib = root / "probe.metallib"
        source.write_text(
            "float4 probe() : SV_Target { return float4(0.25, 0.5, 0.75, 1); }\n",
            encoding="utf-8",
        )
        run(dxc, "-T", "ps_6_6", "-E", "probe", "-Fo", dxil, source)
        require_container(dxil, b"DXBC")
        run(msc, dxil, "-o", metallib)
        require_container(metallib, b"MTLB")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if platform.system() != "Darwin" or platform.machine() != "arm64":
        parser.error("This preflight runs on the actual macOS ARM64 cook runner.")
    try:
        dxc = executable("VICE_DXC", "dxc")
        msc = executable("VICE_METAL_SHADER_CONVERTER", "metal-shaderconverter")
        print(json.dumps(verify(dxc, msc), sort_keys=True))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
