"""Capture and compare the eight authored Brickell glass checks; never approve visuals."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops, ImageStat
from presentation import build_fingerprint, digest, read
from review_live import DAY, NIGHT


CAMERAS = {
    "tower-frontal": "Glass tower frontal",
    "tower-grazing": "Glass tower grazing",
    "storefront-frontal": "Side A glass frontal",
    "storefront-grazing": "Side A glass grazing",
}
SKIES = {"day": ("clear", DAY), "night": ("night", NIGHT)}
SHOTS = [f"{view}-{sky}" for view in CAMERAS for sky in SKIES]
SIZE = (1920, 1080)
PROFILE, EXPOSURE = "standard", 1.0
WARMUP, FRAMES, STRIDE, SETTLE = 8, 12, 12, 6
CONTRACT = "VICE fixed camera and exposure contract: 2"


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def authored_camera(pose):
    position, rotation = pose["position"], pose["rotation"]
    lens = [pose[key] for key in ("field_of_view", "near", "far")]
    if (len(position) != 3 or len(rotation) != 4 or
        not all(math.isfinite(value) for value in [*position, *rotation, *lens]) or
        not math.isclose(sum(x*x for x in rotation), 1, abs_tol=1e-4) or
        not (1 <= lens[0] <= 179 and 0 < lens[1] < lens[2])):
        raise ValueError("Invalid authored glass camera")
    return [*position, *rotation, *lens]


def trace_summary(path, camera, sky):
    with path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    if [int(row["frame"]) for row in rows] != list(range(FRAMES)):
        raise ValueError("Missing or unordered captures")
    expected_ticks = [round((i + 1) * STRIDE * 1e6 / 120) for i in range(FRAMES)]
    if [int(r["world_ticks"]) for r in rows] != expected_ticks:
        raise ValueError("Capture time drift")
    columns = [f"camera_{axis}" for axis in ("x", "y", "z", "qx", "qy", "qz", "qw")]
    for r in rows:
        if (r["presentation_profile"] != PROFILE or r["camera_sky"] != sky or
            not all(math.isclose(float(r[key]), value, abs_tol=3e-4, rel_tol=0)
                    for key, value in zip(columns, camera))):
            raise ValueError("Wrong fixed camera, authored sky or rendering preset")
    settled = rows[-SETTLE:]
    result = {"samples": SETTLE, "gi_active": sum(r["gi_active"] == "1" for r in settled),
              "ray_shadows": sum(r["shadow_ray"] == "1" for r in settled)}
    for metric in ("render_ms", "gpu_ms"):
        values = sorted(float(row[metric]) for row in settled)
        if not all(math.isfinite(v) and v > 0 for v in values):
            raise ValueError(f"Invalid {metric}; expected Metal timing evidence")
        result[f"{metric}_median"] = statistics.median(values)
        result[f"{metric}_p95"] = values[math.ceil(len(values)*0.95)-1]
    return result


def image(path):
    with Image.open(path) as source:
        if source.size != SIZE or source.mode != "RGB":
            raise ValueError(f"Expected full RGB 1080p evidence: {path.name}")
        return source.copy()


def slice_center(bitmap):
    w, h = bitmap.size
    return bitmap.crop((w//4, h//4, 3*w//4, 3*h//4))


def signal(a, b):
    diff = ImageChops.difference(slice_center(a), slice_center(b))
    red, green, blue = diff.split()
    histogram = ImageChops.lighter(ImageChops.lighter(red, green), blue).histogram()
    return {"mean_abs_rgb_code": statistics.mean(ImageStat.Stat(diff).mean),
            "fraction_over_two_codes": sum(histogram[3:]) / sum(histogram),
            "peak_code": max(i for i, count in enumerate(histogram) if count)}


def capture(args, *, camera_poses=None):
    if any(not re.fullmatch(r"[0-9a-f]{40}", revision)
           for revision in (args.game_revision, args.engine_revision)):
        raise ValueError("Record full game and engine source commit SHAs")
    build, district = read(args.build), read(args.district)
    if "glass_qa" in build and build["glass_qa"]["engine"] != args.engine_revision:
        raise ValueError("Engine label differs from the recorded glass QA build")
    if build["project_id"] != "c9000000-0000-4000-8000-000000002329":
        raise ValueError("Expected the composed Brickell game build")
    if camera_poses is None:
        cameras = {view: authored_camera(district["review_cameras"][label])
                   for view, label in CAMERAS.items()}
        for surface in ("tower", "storefront"):
            if math.dist(cameras[f"{surface}-frontal"][:3], cameras[f"{surface}-grazing"][:3]) < .5:
                raise ValueError("Frontal and grazing fixtures must use distinct viewpoints")
    else:
        cameras = {view: authored_camera(pose) for view, pose in camera_poses.items()}
    sky_ids = {time: district["sky_profiles"][key] for time, (key, _) in SKIES.items()}
    if len(set(sky_ids.values())) != 2:
        raise ValueError("Day and night must use distinct authored skies")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    binary = args.capture.resolve(strict=True)
    receipt = dict(contract=CONTRACT, profile=PROFILE, exposure=EXPOSURE, size=list(SIZE),
                   stride=STRIDE, frames=FRAMES, warmup=WARMUP, settle=SETTLE,
                   source_labels=dict(game=args.game_revision, engine=args.engine_revision),
                   fingerprints=dict(build=build_fingerprint(build), capture=digest(binary),
                                     district=digest(args.district)), shots={})
    if "glass_qa" in build:
        receipt["fingerprints"]["qa_build"] = build["glass_qa"]
    for name in (f"{view}-{time}" for view in cameras for time in SKIES):
        view, time = name.rsplit("-", 1)
        camera = cameras[view]
        tape = output / f"{name}.input"
        tape.write_text(f"0 key {SKIES[time][1]} 1\n1 key {SKIES[time][1]} 0\n", encoding="ascii")
        env = {k: v for k, v in os.environ.items() if not k.startswith("VICE_")}
        env.update(VICE_GAMEPLAY_RENDER_PROFILE=PROFILE,
                   VICE_REFERENCE_FIXED_CAMERA=" ".join(format(x, ".12g") for x in camera))
        log = output / f"{name}.log"
        with TemporaryDirectory(dir=output) as folder:
            scratch = Path(folder)
            with log.open("w", encoding="utf-8") as stream:
                subprocess.run([binary, build["runtime_manifest"], build["runtime_content_root"],
                                scratch, *map(str, SIZE), str(WARMUP), str(FRAMES), "0",
                                str(EXPOSURE), "0", "--gameplay", tape, str(STRIDE)],
                               check=True, env=env, stdout=stream, stderr=subprocess.STDOUT)
            if CONTRACT not in log.read_text(encoding="utf-8"):
                raise ValueError("VICE capture did not acknowledge fixed camera, lens and exposure")
            trace = scratch / "frames.csv"
            timings = trace_summary(trace, camera, sky_ids[time])
            trace_path = output / f"{name}.csv"
            trace_path.write_bytes(trace.read_bytes())
            dest = output / f"{name}.png"
            image(scratch / f"{FRAMES-1}-display.ppm").save(dest)
            receipt["shots"][name] = dict(camera=camera, sky=sky_ids[time], image=digest(dest),
                                          trace=digest(trace_path), input=digest(tape), timings=timings)
    if build_fingerprint(build) != receipt["fingerprints"]["build"]:
        raise ValueError("Staged game build changed during capture")
    write(output / "capture.json", receipt)


def load_capture(root):
    receipt = read(root / "capture.json")
    settings = dict(contract=CONTRACT, profile=PROFILE, exposure=EXPOSURE, size=list(SIZE),
                    stride=STRIDE, frames=FRAMES, warmup=WARMUP, settle=SETTLE)
    if (any(receipt.get(k) != v for k, v in settings.items()) or
        set(receipt["shots"]) != set(SHOTS)):
        raise ValueError("Incompatible or incomplete glass evidence")
    images = {}
    for name in SHOTS:
        shot = receipt["shots"][name]
        for ext, key in (("png", "image"), ("csv", "trace"), ("input", "input")):
            path = root / f"{name}.{ext}"
            if digest(path) != shot[key]:
                raise ValueError(f"Artifact fingerprint mismatch: {path.name}")
        timings = trace_summary(root / f"{name}.csv", shot["camera"], shot["sky"])
        if timings != shot["timings"]:
            raise ValueError(f"Timing evidence mismatch: {name}")
        images[name] = image(root / f"{name}.png")
        if max(high-low for low, high in slice_center(images[name]).getextrema()) < 8:
            raise ValueError(f"Blank or featureless center crop: {name}")
    for view in CAMERAS:
        day, night = (receipt["shots"][f"{view}-{time}"] for time in SKIES)
        if day["camera"] != night["camera"] or day["sky"] == night["sky"]:
            raise ValueError(f"Day/night framing or sky mismatch: {view}")
        if signal(images[f"{view}-day"], images[f"{view}-night"])["fraction_over_two_codes"] < .001:
            raise ValueError(f"No interpretable day/night signal in center crop: {view}")
    for surface in ("tower", "storefront"):
        for time in SKIES:
            a, b = (f"{surface}-{angle}-{time}" for angle in ("frontal", "grazing"))
            if signal(images[a], images[b])["fraction_over_two_codes"] < .001:
                raise ValueError(f"No interpretable frontal/grazing signal: {surface}-{time}")
    return receipt, images


def compare(baseline, candidate):
    left, a = load_capture(baseline)
    right, b = load_capture(candidate)
    left_stage = left["fingerprints"].get("qa_build")
    right_stage = right["fingerprints"].get("qa_build")
    if left_stage is not None or right_stage is not None:
        if (left_stage is None or right_stage is None or
            (left_stage["room_count"], right_stage["room_count"]) != (0, 16) or
            left["fingerprints"]["capture"] != right["fingerprints"]["capture"] or
            any(left_stage[k] != right_stage[k]
                for k in ("engine", "shader_sha256", "cli_sha256")) or
            left_stage["district_sha256"] == right_stage["district_sha256"]):
            raise ValueError("Expected matched QA engine/cooker and the authored 0-to-16 room comparison")
    report = {}
    for name in SHOTS:
        x, y = (receipt["shots"][name] for receipt in (left, right))
        if any(x[key] != y[key] for key in ("camera", "sky", "input")):
            raise ValueError(f"Baseline/candidate settings changed for {name}")
        report[name] = dict(delta=signal(a[name], b[name]),
                            baseline=x["timings"], candidate=y["timings"])
    inactive = [surface for surface in ("tower", "storefront")
                if not any(metrics["delta"]["fraction_over_two_codes"] >= .001
                           for name, metrics in report.items() if name.startswith(surface))]
    return dict(status="no_measurable_change" if inactive else "needs_visual_review",
                unchanged_surfaces=inactive, baseline=left["fingerprints"],
                candidate=right["fingerprints"], source_labels=[left["source_labels"],
                                                                 right["source_labels"]],
                preset=PROFILE, exposure=EXPOSURE, shots=report)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_subparsers(dest="mode", required=True)
    c = modes.add_parser("capture")
    for key in ("build", "district", "capture", "output"):
        c.add_argument("--"+key, required=True, type=Path)
    for key in ("engine-revision", "game-revision"):
        c.add_argument("--"+key, required=True)
    d = modes.add_parser("compare")
    for key in ("baseline", "candidate", "output"):
        d.add_argument("--"+key, required=True, type=Path)
    args = p.parse_args()
    if args.mode == "capture":
        capture(args)
        return 0
    report = compare(args.baseline, args.candidate)
    write(args.output, report)
    print(report["status"])
    return 2 if report["unchanged_surfaces"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
