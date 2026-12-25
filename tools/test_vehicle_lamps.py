"""Opt-in, exact local SDK test driver. No network, engine download or private asset."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

def main():
    params = argparse.ArgumentParser(description=__doc__)
    params.add_argument("--vice-include", required=True, type=Path)
    params.add_argument("--compiler", default=os.environ.get("CXX", "c++"))
    params.add_argument("--cmake", action="store_true", help="Use platform-native CMake/CTest compiler and enforce SDK capability")
    params.add_argument("--jobs", type=int, default=2, help="Explicit CMake compile parallelism")
    args = params.parse_args()
    if args.jobs not in (1, 2): params.error("Only one or two explicit fixture compile jobs are supported")
    root = Path(__file__).resolve().parent.parent
    inc = args.vice_include.resolve(strict=True)
    if not (inc / "vice/runtime/module_api.hpp").is_file():
        params.error("expected a VICE runtime SDK include directory")
    with tempfile.TemporaryDirectory(prefix="crashout-lamps-") as tmp:
        if args.cmake:
            subprocess.run(["cmake", "-S", str(root / "tests" / "vehicle_lamps"), "-B", tmp,
                            "-DCMAKE_BUILD_TYPE=Release", "-DVICE_SDK_INCLUDE:PATH=" + str(inc)], check=True)
            subprocess.run(["cmake", "--build", tmp, "--config", "Release", "--parallel", str(args.jobs)], check=True)
            discovery = json.loads(subprocess.check_output(["ctest", "--test-dir", tmp, "-C", "Release", "--show-only=json-v1"], text=True))
            tests = discovery.get("tests", [])
            if len(tests) != 3 or {test["name"] for test in tests} != {"vehicle_lamp_driver", "brickell_controls", "radio_adapter"}:
                raise RuntimeError("Required exact native fixture tests were not discovered")
            subprocess.run(["ctest", "--test-dir", tmp, "-C", "Release", "--output-on-failure"], check=True)
            print("Verified actual driver, handling, and radio adapter tests against exact platform-native SDK.")
            return 0
        for case, flags in (
            ("vehicle_lamp_driver", ["-DNDEBUG", "-DCRASHOUT_REQUIRE_VEHICLE_LAMPS"]),
            ("brickell_controls", ["-UNDEBUG"]),
            ("radio_adapter", ["-DNDEBUG"]),
        ):
            exe = Path(tmp, case + (".exe" if os.name == "nt" else ""))
            subprocess.run([args.compiler, "-std=c++23", "-O1", *flags,
                            "-I" + str(inc), str(root / "tests" / (case + ".cpp")),
                            "-o", str(exe)], check=True)
            subprocess.run([str(exe)], check=True)
    print("Verified occupied vehicle input, handling and station receiver against the supplied SDK (no display/audio output).")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
