"""Optional exact 1080p architecture A/B; no gameplay or production rendering changes."""
import argparse
import math
import re
import statistics
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageStat
import glass_review as glass

VIEWS = {
    "skyline": ("canopy_silhouette", "podium_tower_separation", "foreground_context"),
    "gallery": ("blade_sky_slits", "bridge_soffit", "layered_depth"),
}
TIMES = tuple(glass.SKIES)
SETTINGS = dict(contract=glass.CONTRACT, profile=glass.PROFILE, exposure=glass.EXPOSURE,
                size=list(glass.SIZE), stride=glass.STRIDE, frames=glass.FRAMES,
                warmup=glass.WARMUP, settle=glass.SETTLE)
CUT = .001


def mask(points):
    if (not isinstance(points, list) or not 3 <= len(points) <= 20 or
        any(not isinstance(p, list) or len(p) != 2 or any(
            type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1
            for v in p) for p in points) or len({tuple(p) for p in points}) != len(points)):
        raise ValueError("Landmark polygons require unique normalized on-screen points")
    w, h = glass.SIZE
    result = Image.new("L", glass.SIZE)
    ImageDraw.Draw(result).polygon([(round(x*(w-1)), round(y*(h-1))) for x, y in points],
                                  fill=255)
    area = result.histogram()[255]
    if not .005*w*h <= area <= .60*w*h:
        raise ValueError("Landmark polygon covers too little or too much of the frame")
    return result


def plan(path):
    obj = glass.read(path)
    if obj["version"] != 1 or set(obj["views"]) != set(VIEWS):
        raise ValueError("Expected exactly the skyline and fictional gallery review views")
    cameras, masks = {}, {}
    for view, names in VIEWS.items():
        item = obj["views"][view]
        camera = item["camera"]
        pose = glass.authored_camera(camera)
        if not 32 <= pose[7] <= 65:
            raise ValueError("Use the declared wide framing, not a fisheye or tight crop")
        if set(item["landmarks"]) != set(names):
            raise ValueError(f"Missing or unexpected landmarks in {view}")
        cameras[view] = camera
        masks[view] = {name: mask(item["landmarks"][name]) for name in names}
        for i, a in enumerate(names):
            for b in names[i+1:]:
                aa, bb = masks[view][a], masks[view][b]
                overlap = ImageChops.darker(aa, bb).histogram()[255]
                if overlap > .75 * min(aa.histogram()[255], bb.histogram()[255]):
                    raise ValueError(f"Landmarks are effectively duplicate masks: {view}")
    if math.dist(cameras["skyline"]["position"], cameras["gallery"]["position"]) < 1:
        raise ValueError("Use distinct skyline and gallery viewpoints")
    return cameras, masks


def difference(a, b, region):
    diff = ImageChops.difference(a, b)
    r, g, z = diff.split()
    max_channel = ImageChops.lighter(ImageChops.lighter(r, g), z)
    bins = max_channel.histogram(mask=region)
    return dict(changed_fraction=sum(bins[3:])/sum(bins),
                mean_abs_rgb_code=statistics.mean(ImageStat.Stat(diff, mask=region).mean))


def capture(args):
    cameras, _ = plan(args.plan)
    build = glass.read(args.build)
    stage = build.get("glass_qa")
    if not stage or stage["district_sha256"] != glass.digest(args.district):
        raise ValueError("Expected an exact isolated QA build and its own source district")
    if not re.fullmatch(r"[0-9a-f]{40}", args.art_revision):
        raise ValueError("Record full art source commit SHA")
    glass.capture(args, camera_poses=cameras)
    glass.write(args.output / "architecture.json",
                dict(plan=glass.digest(args.plan), art_revision=args.art_revision,
                     capture=glass.digest(args.output / "capture.json")))


def load(root, plan_path, cameras):
    sidecar = glass.read(root / "architecture.json")
    receipt = glass.read(root / "capture.json")
    shots = {f"{view}-{time}" for view in VIEWS for time in TIMES}
    if (sidecar["plan"] != glass.digest(plan_path) or
        sidecar["capture"] != glass.digest(root / "capture.json") or
        not re.fullmatch(r"[0-9a-f]{40}", sidecar["art_revision"]) or
        any(receipt.get(k) != v for k, v in SETTINGS.items()) or
        set(receipt["shots"]) != shots):
        raise ValueError("Incompatible or incomplete architecture evidence")
    stage = receipt["fingerprints"].get("qa_build")
    if (not stage or stage["district_sha256"] != receipt["fingerprints"]["district"] or
        stage["engine"] != receipt["source_labels"]["engine"]):
        raise ValueError("Capture was not bound to its recorded engine and bundle")
    pictures = {}
    for view in VIEWS:
        for time in TIMES:
            name = f"{view}-{time}"
            frame = receipt["shots"][name]
            if frame["camera"] != glass.authored_camera(cameras[view]):
                raise ValueError(f"Frame departed from the frozen review camera: {name}")
            for ext, key in (("png", "image"), ("csv", "trace"), ("input", "input")):
                path = root / f"{name}.{ext}"
                if glass.digest(path) != frame[key]:
                    raise ValueError(f"Artifact fingerprint mismatch: {path.name}")
            expected_event = f"0 key {glass.SKIES[time][1]} 1\n1 key {glass.SKIES[time][1]} 0\n"
            if ((root/f"{name}.input").read_text(encoding="ascii") != expected_event or
                glass.trace_summary(root/f"{name}.csv",frame["camera"],frame["sky"]) !=
                    frame["timings"]):
                raise ValueError(f"Invalid sky-only input or frame timing evidence: {name}")
            pictures[name] = glass.image(root/f"{name}.png")
            if max(hi-lo for lo, hi in pictures[name].getextrema()) < 8:
                raise ValueError(f"Featureless frame: {name}")
        if receipt["shots"][f"{view}-day"]["sky"] == receipt["shots"][f"{view}-night"]["sky"]:
            raise ValueError(f"Expected distinct authored skies: {view}")
    for time in TIMES:
        if len({receipt["shots"][f"{view}-{time}"]["sky"] for view in VIEWS}) != 1:
            raise ValueError(f"All angles must use the same authored {time} profile")
    return receipt, sidecar, pictures


def compare(baseline, candidate, plan_path):
    cameras, masks = plan(plan_path)
    left, before, a = load(baseline, plan_path, cameras)
    right, after, b = load(candidate, plan_path, cameras)
    lf, rf = left["fingerprints"], right["fingerprints"]
    qa = ("engine", "shader_sha256", "cli_sha256", "room_count")
    if (left["source_labels"] != right["source_labels"] or lf["capture"] != rf["capture"] or
        any(lf["qa_build"][key] != rf["qa_build"][key] for key in qa) or
        lf["district"] == rf["district"] or lf["build"] == rf["build"] or
        before["art_revision"] == after["art_revision"]):
        raise ValueError("Use same game, engine, shader, cooker and room setting; vary exact art only")
    incomplete, metrics = [], {}
    for view, regions in masks.items():
        changed = {label: 0.0 for label in regions if label != "foreground_context"}
        for time in TIMES:
            name = f"{view}-{time}"
            aa, bb = left["shots"][name], right["shots"][name]
            if any(aa[k] != bb[k] for k in ("camera","sky","input")):
                raise ValueError(f"Unmatched atmosphere, viewpoint or input: {name}")
            per_clip = {label: difference(a[name],b[name],region) for label,region in regions.items()}
            for label in changed:
                changed[label] = max(changed[label], per_clip[label]["changed_fraction"])
            for pixels in (a, b):
                if max(difference(pixels[f"{view}-day"],pixels[f"{view}-night"],r)
                       ["changed_fraction"] for r in regions.values()) < CUT:
                    raise ValueError(f"No measurable day/night signal near the landmarks: {view}")
            metrics[name] = dict(landmarks=per_clip, baseline=aa["timings"], candidate=bb["timings"])
        incomplete.extend(f"{view}:{label}" for label, frac in changed.items() if frac < CUT)
    return dict(status="missing_landmark_change" if incomplete else "needs_visual_review",
                unchanged_landmarks=incomplete, game=left["source_labels"]["game"],
                engine=left["source_labels"]["engine"],
                baseline_art=before["art_revision"], candidate_art=after["art_revision"],
                baseline_fingerprints=lf, candidate_fingerprints=rf, plan=before["plan"],
                frame_settings=SETTINGS, shots=metrics)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="command",required=True)
    run = subs.add_parser("capture")
    for arg in ("build", "district", "capture", "plan", "output"):
        run.add_argument(f"--{arg}",type=Path,required=True)
    for arg in ("game-revision", "engine-revision", "art-revision"):
        run.add_argument(f"--{arg}",required=True)
    diff = subs.add_parser("compare")
    for arg in ("baseline", "candidate", "plan", "output"):
        diff.add_argument(f"--{arg}",type=Path,required=True)
    check = subs.add_parser("check-plan")
    check.add_argument("--plan",type=Path,required=True)
    args = cli.parse_args()
    if args.command == "capture":
        capture(args)
    elif args.command == "compare":
        if args.output.exists():
            raise ValueError("Use a new evidence output path")
        result = compare(args.baseline,args.candidate,args.plan)
        glass.write(args.output,result)
        return 2 if result["unchanged_landmarks"] else 0
    else:
        plan(args.plan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
