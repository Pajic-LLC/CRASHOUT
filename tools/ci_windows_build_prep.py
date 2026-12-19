#!/usr/bin/env python3
"""Prepare Microsoft SDK DXC and a short immutable-cache root on hosted Windows."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def run(*args, env=None):
    return subprocess.run(list(map(str, args)), env=env, check=True)


def find_windows_sdk_dxc(program_files):
    root = Path(program_files) / "Windows Kits" / "10" / "bin"
    versions = []
    for version in root.glob("*"):
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", version.name):
            dx = version / "x64" / "dxc.exe"
            if dx.is_file():
                versions.append((tuple(map(int, version.name.split("."))), dx))
    if not versions:
        raise RuntimeError("Microsoft Windows SDK x64 DXC was not found")
    path = max(versions)[1].resolve(strict=True)
    if not path.is_relative_to(root.resolve(strict=True)):
        raise RuntimeError("Windows SDK DXC escaped its installed SDK directory")
    return path


def verified_windows_sdk_dxc():
    dxc = find_windows_sdk_dxc(os.environ["ProgramFiles(x86)"])
    # The GitHub Windows image provides Microsoft's SDK. Do not use an
    # executable from PATH or download an unsigned replacement.
    env = dict(os.environ, CRASHOUT_DXC_VERIFY=str(dxc))
    powershell = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    run(powershell, "-NoProfile", "-NonInteractive", "-Command",
        "$ErrorActionPreference='Stop'; "
        "$s=Get-AuthenticodeSignature -LiteralPath $env:CRASHOUT_DXC_VERIFY; "
        "if ($s.Status -ne 'Valid' -or "
        "$s.SignerCertificate.Subject -notmatch '(^|,\\s*)O=Microsoft Corporation(,|$)') "
        "{ throw 'Windows SDK DXC signature is not verified Microsoft code' }", env=env)
    return dxc


def verify_dxil(dxc, work):
    # Verify translation itself, not just that the filename is present.
    shader, output = work / "probe.hlsl", work / "probe.dxil"
    shader.write_text(
        "float4 main(float4 p : SV_Position) : SV_Target { return float4(p.xy, 0, 1); }\n",
        encoding="ascii",
    )
    run(dxc, "-T", "ps_6_0", "-E", "main", "-Fo", output, shader)
    with output.open("rb") as artifact:
        if artifact.read(4) != b"DXBC":
            raise RuntimeError("Windows SDK DXC did not emit a DXIL container")


def write_job_environment(output, dxc, cache):
    options = {"VICE_DXC": str(dxc), "CRASHOUT_BUILD_CACHE_ROOT": str(cache)}
    if any("\r" in value or "\n" in value for value in options.values()):
        raise RuntimeError("CI paths must be single-line environment values")
    with output.open("a", encoding="utf-8", newline="\n") as f:
        for key, value in options.items():
            f.write(f"{key}={value}\n")


def main():
    if (sys.platform != "win32" or os.environ.get("GITHUB_ACTIONS") != "true"
            or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted"):
        raise RuntimeError("Only supported on a Windows GitHub-hosted Actions worker")

    drive = os.environ["SystemDrive"]
    if not re.fullmatch(r"[A-Za-z]:", drive):
        raise RuntimeError("Windows CI requires a local SystemDrive")
    runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
    dxc = verified_windows_sdk_dxc()
    with tempfile.TemporaryDirectory(prefix="ci-dxc-", dir=runner_temp) as temporary:
        verify_dxil(dxc, Path(temporary))
    # Keep the full SHA-256 project key; shorten only its parent on this
    # disposable VM. This avoids the observed MAX_PATH in MSBuild FileTracker.
    cache = Path(tempfile.mkdtemp(prefix="co", dir=drive + "\\"))
    write_job_environment(Path(os.environ["GITHUB_ENV"]), dxc, cache)
    print("Verified Microsoft SDK DXIL toolchain and isolated Windows build cache")


if __name__ == "__main__":
    main()
