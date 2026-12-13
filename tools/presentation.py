"""Capture fixed-tick Brickell footage and verify presentation release evidence."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory

from PIL import Image
from review_live import NIGHT, ROUTES

SPEC = Path(__file__).with_name("brickell-presentation.json")
STRIDE = 12
WARMUP = 24


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source,"sha256").hexdigest()


def build_fingerprint(build):
    root = Path(build["game_output_root"])
    paths = [Path(build["runtime_manifest"]), Path(build["game_executable"]),
             Path(build["game_module"]["output"])]
    paths.extend(path for path in Path(build["runtime_content_root"]).rglob("*") if path.is_file())
    identity = hashlib.sha256()
    for path in sorted(paths):
        identity.update((path.relative_to(root).as_posix() + "\0").encode())
        identity.update(bytes.fromhex(digest(path)))
    return identity.hexdigest()


def input_tape(route):
    name = route.removesuffix("-night")
    _, keys = ROUTES[name]
    if name != route:
        keys = [*keys, (NIGHT,.10,.14)]
    ticks = ((round(t*120),key,pressed)
             for key,start,stop in keys for t,pressed in ((start,1),(stop,0)))
    return "".join(f"{tick} key {key} {pressed}\n" for tick,key,pressed in sorted(ticks))


def capture(build, bundle, binary, output, build_id):
    if build["project_id"] != "c9000000-0000-4000-8000-000000002329":
        raise ValueError("Build the composed Brickell gameplay world")
    spec = read(SPEC)
    district = read(bundle / "district.json")
    output.mkdir(parents=True,exist_ok=False)
    receipt = {"version":1, "profile":"standard", "build_sha256":build_id,
               "renderer_contract":2, "size":spec["size"], "backend":"metal",
               "capture_executable_sha256":digest(binary), "exposure":spec["exposure"],
               "frames":{}, "routes":{}, "timings":{}}

    for route in sorted({view["route"] for view in spec["views"].values()}):
        views = {name:v for name,v in spec["views"].items() if v["route"]==route}
        ticks = [view["tick"] for view in views.values()]
        if any(t < STRIDE or t % STRIDE for t in ticks):
            raise ValueError(f"{route}: view tick must be a positive multiple of {STRIDE}")
        tape = output / f"{route}.input"
        tape.write_text(input_tape(route),encoding="utf-8")
        receipt["routes"][route] = {"tape_sha256":digest(tape), "stride":STRIDE, "warmup":WARMUP}
        count = max(ticks) // STRIDE
        environment = {k:v for k,v in os.environ.items() if not k.startswith("VICE_")}
        environment["VICE_GAMEPLAY_RENDER_PROFILE"] = "standard"
        with TemporaryDirectory(prefix="vice-frames-",dir=output) as temp:
            frames = Path(temp)
            log = output / f"{route}.log"
            with log.open("w",encoding="utf-8") as stream:
                subprocess.run([binary,build["runtime_manifest"],build["runtime_content_root"],frames,
                                *map(str,spec["size"]),str(WARMUP),str(count),"0",
                                str(spec["exposure"]),"0","--gameplay",tape,str(STRIDE)],
                               check=True,env=environment,stdout=stream,stderr=subprocess.STDOUT)
            if "VICE gameplay capture contract: 2" not in log.read_text(encoding="utf-8"):
                raise ValueError("Capture executable lacks the shared VICE presentation setup")
            with (frames/"frames.csv").open(newline="") as source:
                rows = list(csv.DictReader(source))
            if [int(row["frame"]) for row in rows] != list(range(count)):
                raise ValueError(f"{route}: missing or unordered captured frames")
            (output/f"{route}.csv").write_bytes((frames/"frames.csv").read_bytes())
            render_times = sorted(float(row["render_ms"]) for row in rows)
            receipt["timings"][route] = {
                "median_render_ms":statistics.median(render_times),
                "p95_render_ms":render_times[(95 * len(render_times) - 1) // 100],
                "peak_ray_scene_bytes":max(int(row["ray_scene_bytes"]) for row in rows),
            }
            for name, view in views.items():
                index = view["tick"]//STRIDE - 1
                row = rows[index]
                if int(row["world_ticks"]) != round(view["tick"]*1_000_000/120):
                    raise ValueError(f"{name}: wrong simulation tick")
                if row["presentation_profile"]!="standard" or row["camera_sky"]!=district["sky_profiles"][view["sky"]]:
                    raise ValueError(f"{name}: wrong gameplay profile or authored sky")
                motion = []
                for number, prior in enumerate(range(index-spec["motion_frames"]+1,index)):
                    target = output/f"{name}-motion-{number}.png"
                    with Image.open(frames/f"{prior}-display.ppm") as image:
                        image.save(target)
                    motion.append(digest(target))
                path = output/f"{name}.png"
                with Image.open(frames/f"{index}-display.ppm") as image:
                    image.save(path)
                receipt["frames"][name] = {
                    "route":route, "tick":view["tick"], "image_sha256":digest(path), "motion_sha256":motion,
                    "camera_xyz":[float(row[f"camera_{axis}"]) for axis in "xyz"],
                    "camera_quaternion":[float(row[f"camera_q{axis}"]) for axis in "xyzw"],
                    "sky":row["camera_sky"], "gi_active":row["gi_active"]=="1",
                    "ray_shadow":row["shadow_ray"]=="1",
                }
    (output/"capture.json").write_text(json.dumps(receipt,indent=2,sort_keys=True)+"\n",encoding="utf-8")


def release(build, bundle, binary, engine, baseline, review, output):
    gate = engine/"tools/render_reference/gameplay_gate.py"
    approved = read(review)
    fingerprint = build_fingerprint(build)
    if approved.get("build_sha256") != fingerprint:
        raise ValueError(f"Presentation blocked. No visual approval for build {fingerprint}")
    capture(build,bundle,binary,output,fingerprint)
    subprocess.run([sys.executable,gate,"--spec",SPEC,"--baseline",baseline,
                    "--candidate",output,"--review",review,"--report",output/"verdict.json"],check=True)


def check_spec():
    spec = read(SPEC)
    looks = {view["sky"] for view in spec["views"].values()}
    if looks != {"clear","night"} or len(set(spec["required_reviews"])) != 6:
        raise ValueError("Incomplete Brickell presentation contract")
    for name, view in spec["views"].items():
        route, tick = view["route"], view["tick"]
        duration, _ = ROUTES[route.removesuffix("-night")]
        if tick < STRIDE*spec["motion_frames"] or tick % STRIDE or tick > duration*120 or not input_tape(route):
            raise ValueError(f"Invalid presentation shot: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","bundle","capture","output"):
        parser.add_argument(f"--{name}",type=Path)
    parser.add_argument("--check-spec",action="store_true",help="Validate the checked-in replay contract")
    args = parser.parse_args()
    check_spec()
    if args.check_spec:
        return
    if any(getattr(args,name) is None for name in ("build","bundle","capture","output")):
        parser.error("Capture requires --build, --bundle, --capture and --output")
    build = read(args.build)
    capture(build,args.bundle,args.capture,args.output,build_fingerprint(build))


if __name__ == "__main__":
    main()
