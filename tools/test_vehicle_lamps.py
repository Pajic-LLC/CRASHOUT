"""Opt-in, exact local SDK test driver. No network, engine download or private asset."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

def main():
    params = argparse.ArgumentParser(description=__doc__)
    params.add_argument("--vice-include", required=True, type=Path)
    params.add_argument("--compiler", default=os.environ.get("CXX", "c++"))
    args = params.parse_args()
    root = Path(__file__).resolve().parent.parent
    inc = args.vice_include.resolve(strict=True)
    if not (inc / "vice/runtime/module_api.hpp").is_file():
        params.error("expected a VICE runtime SDK include directory")
    with tempfile.TemporaryDirectory(prefix="crashout-lamps-") as tmp:
        for case, flags in (
            ("vehicle_lamp_driver", ["-DNDEBUG", "-DCRASHOUT_REQUIRE_VEHICLE_LAMPS"]),
            ("brickell_controls", ["-UNDEBUG"]),
        ):
            exe = Path(tmp, case + (".exe" if os.name == "nt" else ""))
            subprocess.run([args.compiler, "-std=c++23", "-O1", *flags,
                            "-I" + str(inc), str(root / "tests" / (case + ".cpp")),
                            "-o", str(exe)], check=True)
            subprocess.run([str(exe)], check=True)
    print("Verified occupied vehicle input and handling against the supplied SDK (no display).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
