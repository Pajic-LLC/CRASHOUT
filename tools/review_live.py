"""Record uninterrupted wall-clock gameplay using VICE's frame and stereo outputs."""
import argparse
import csv
import json
import os
from pathlib import Path
import statistics
import subprocess

SPACE, A, D, E, G, Q, R, S, T, V, W, DAY, NIGHT = 5,16,19,20,22,32,33,34,35,37,38,43,44

# Native key events at times in seconds. Gameplay and physics own the motion.
H, J, K = 23, 25, 26
ROUTES = {
    "centre-wardrobe": (16, [
        *((Q,.6+.195*i,.69+.195*i) for i in range(11)),
        (V,4.8,4.94),(H,6.2,6.35),(J,6.5,6.65),(K,6.9,7.05),
        (V,8.1,8.25),(NIGHT,9.4,9.55),
        *((R,11+.185*i,11.09+.185*i) for i in range(11)),
    ]),
    "walk": (15, [
        (W,.8,4.45),(G,2.65,2.67),(SPACE,3.45,4.20),(G,4.25,4.27),
        (Q,5.15,5.17),(Q,5.45,5.47),(Q,5.75,5.77),
        (W,5.80,8.78),(V,9.35,9.38),(V,12.35,12.39),
    ]),
    "threshold": (17, [
        (W,.7,4.51),(G,2.65,2.67),(SPACE,3.45,4.13),(G,4.25,4.27),
        (Q,5.15,5.17),(Q,5.45,5.47),(Q,5.75,5.77),
        (W,5.80,8.78),(Q,8.98,9.0),(Q,9.23,9.25),(Q,9.48,9.5),
        (W,9.58,13.12),(V,13.65,13.67),
    ]),
    "promenade": (41, [
        *((Q,.22+i*.17,.26+i*.17) for i in range(6)),
        (G,1.22,1.27),(W,1.44,13.76),
        *((R,14.30+i*.17,14.35+i*.17) for i in range(6)),
        (W,15.46,20.53),(G,20.04,20.09),
        (S,21.65,25.22),
        *((Q,25.74+i*.17,25.79+i*.17) for i in range(6)),
        (G,26.70,26.75),(W,26.95,30.70),
        *((R,31.19+i*.17,31.24+i*.17) for i in range(6)),
        (G,32.22,32.27),(W,32.45,37.20),
        (V,38.0,38.05),
    ]),
    "eighth-street": (44, [
        *((Q,.22+i*.17,.26+i*.17) for i in range(6)),
        (G,1.22,1.27),(W,1.44,19.62),(A,19.90,20.58),
        (W,20.79,25.10),(R,25.56,25.61),(R,25.76,25.81),
        (NIGHT,28.30,28.38),(DAY,32.30,32.38),
        (Q,32.57,32.65),(Q,32.78,32.86),(W,33.0,35.53),
        (A,35.77,36.12),(W,36.30,40.15),(R,40.36,40.44),(R,40.56,40.64),
        (NIGHT,41.21,41.29),
    ]),
    "radio-drive": (18, [
        (D,0.,3.10),(S,2.35,4.32),(E,4.44,4.47),(T,4.82,4.85),
        (W,5.05,7.95),(T,7.30,7.34),(SPACE,7.95,13.80),
        (T,9.55,9.60),(NIGHT,10.45,10.50),(T,11.95,12.00),
        (T,14.5,14.55),(E,15.10,15.15),(DAY,16.15,16.20),
    ]),
    "drive": (14, [
        (D,0.,3.10),(S,2.35,4.32),(E,4.44,4.47),(T,4.82,4.85),
        (W,5.05,7.95),(T,7.30,7.34),(SPACE,7.95,11.80),
    ]),
}

# Continue from the transit route and inspect the furnished lobby from the public court.
ROUTES["biscayne-lobby"] = (48, [
    *(event for event in ROUTES["eighth-street"][1] if event[1] < 40.2),
    *((R, 40.35+i*.17, 40.40+i*.17) for i in range(6)),
    (W, 41.68, 45.55), (NIGHT, 46.20, 46.30),
])


def quote_concat(path):
    return "'" + str(path).replace("'", "'\\''") + "'"


def capture(args):
    build = json.loads(args.build.read_text())
    if build["project_id"] != "c9000000-0000-4000-8000-000000002329":
        raise ValueError("Use the Brickell Arcade project")
    duration, keys = ROUTES[args.route]
    frames = args.scratch/"frames"
    frames.mkdir(parents=True,exist_ok=False)
    tape = args.scratch/"inputs.txt"
    events = sorted((round(t*120),key,pressed)
                    for key,start,end in keys for t,pressed in ((start,1),(end,0)))
    tape.write_text("".join(f"{tick} key {key} {pressed}\n" for tick,key,pressed in events))
    environment = dict(os.environ,VICE_GAMEPLAY_RENDER_PROFILE=args.profile,
                       VICE_REFERENCE_REALTIME_SECONDS=str(duration))
    subprocess.run([args.capture,build["runtime_manifest"],build["runtime_content_root"],frames,
                    str(args.width),str(args.height),"14","8000","0","1","0",
                    "--gameplay",tape,"8"],check=True,env=environment)
    return frames, duration


def encode(args, frames, duration):
    with (frames/"capture-time.csv").open() as source:
        rows = list(csv.DictReader(source))
    if len(rows) < 3:
        raise ValueError("Capture produced insufficient gameplay frames")
    timestamps = [float(row["seconds"]) for row in rows]
    intervals = [b-a for a,b in zip(timestamps,timestamps[1:])]
    if timestamps[-1] < duration-.75 or any(gap<=0 for gap in intervals):
        raise ValueError("Capture timeline is incomplete or invalid")
    with (frames/"audio.f32le").open("rb") as audio:
        expected = 48000*2*4*duration
        audio.seek(0, 2)
        if audio.tell() != expected:
            raise ValueError("Stereo mix duration differs from simulation clock")
    entries = []
    for row,step in zip(rows,[*intervals,duration-timestamps[-1]],strict=True):
        path = frames/f"{row['frame']}-display.ppm"
        entries.extend((f"file {quote_concat(path)}", "option framerate 120", f"duration {step:.8f}"))
    entries.extend((f"file {quote_concat(frames/f'{len(rows)-1}-display.ppm')}", "option framerate 120"))
    manifest = args.scratch/"sequence.ffconcat"
    manifest.write_text("ffconcat version 1.0\n"+"\n".join(entries)+"\n")
    subprocess.run([args.ffmpeg,"-hide_banner","-loglevel","error","-y",
                    "-f","concat","-safe","0","-i",manifest,
                    "-f","f32le","-ar","48000","-ac","2","-i",frames/"audio.f32le",
                    "-t",str(duration),"-fps_mode","vfr","-enc_time_base","1/120",
                    "-c:v","libx264","-crf","19","-pix_fmt","yuv420p",
                    "-c:a","aac","-b:a","160k","-af","volume=5dB,alimiter=limit=0.92",
                    "-movflags","+faststart",args.output],check=True)
    print(json.dumps({"route":args.route,"profile":args.profile,
                      "resolution":[args.width,args.height],"frames":len(rows),
                      "seconds":duration,"observed_capture_fps":len(rows)/duration,
                      "median_frame_interval_ms":statistics.median(intervals)*1000,
                      "longest_frame_interval_ms":max(intervals)*1000},indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","capture","scratch","ffmpeg","output"):
        parser.add_argument(f"--{name}",type=Path,required=True)
    parser.add_argument("--route",choices=ROUTES,required=True)
    parser.add_argument("--profile",choices=("standard","interleaved","quarter","balanced","probes"),default="standard")
    parser.add_argument("--width",type=int,default=1920)
    parser.add_argument("--height",type=int,default=1080)
    args = parser.parse_args()
    frames,duration = capture(args)
    encode(args,frames,duration)


if __name__ == "__main__":
    main()
