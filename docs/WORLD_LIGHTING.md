# Brickell regression investigation and world lighting

17 December 2026 · VICE 20342ac · Apple M2 Pro 16 GB · Metal · 1920×1080

## Native regression investigation

Both revisions reproduced the slowdown. The older 119aa99 engine was rebuilt in Release and staged with its own kernels. The previous package at a0e7c40 supplied the game content and modules for every build. Their combined SHA-256 matched across all three variants. Each launch used the same native window at spawn with HUD. The machine reported AC power and low power mode off. The historical 5.96 FPS run lacks equivalent host telemetry. We did not isolate a host cause.

| Run | Engine | Profile | Frames | Wall FPS | Wall p95 ms | GPU median ms |
|---|---|---|---:|---:|---:|---:|
| 1-old | 119aa99 | interleaved | 49 | 4.70 | 292.29 | 157.31 |
| 2-new | a0e7c40 | interleaved | 48 | 4.87 | 216.92 | 159.17 |
| 3-new | a0e7c40 | interleaved | 49 | 4.76 | 247.87 | 158.67 |
| 4-old | 119aa99 | interleaved | 50 | 4.81 | 225.94 | 159.58 |
| 1-A | a0e7c40 | interleaved | 50 | 4.71 | 235.44 | 161.59 |
| 2-B | 20342ac | interleaved | 50 | 4.80 | 221.84 | 160.58 |
| 3-B | 20342ac | interleaved | 48 | 4.83 | 220.43 | 160.20 |
| 4-A | a0e7c40 | interleaved | 50 | 4.67 | 253.92 | 162.47 |
| final-standard | 20342ac | standard | 48 | 3.64 | 295.22 | 220.46 |
| final-interleaved | 20342ac | interleaved | 49 | 4.62 | 258.53 | 163.27 |
| final-quarter | 20342ac | quarter | 50 | 5.39 | 227.90 | 136.22 |
| world | 20342ac | interleaved | 48 | 4.66 | 228.78 | 168.31 |

The first four rows isolate the quarter-profile revision while running interleaved. The next four compare the previous package (A) with this candidate (B). The remaining launches are single checks, including the opt-in world cache on interleaved. Some single checks overlapped offline image analysis. Every measured frame exceeded 16.67 ms. No sustained traversal or statistically established FPS gain. The earlier 126.57 ms interleaved GPU median rose to 157–160 ms even on the rebuilt old revision. The difference is mostly GPU time. Do not attribute it to the new lighting code or a specific external cause from these data.

## Matched offscreen route

18 checkpoints with 12 warmups and 120 fixed ticks between images. All use interleaved lighting, the same camera and sky sequence and the input tape under docs/brickell-profiles/drive-final. The route includes vehicle movement and lighting changes. These captures measure differences relative to the existing engine. They do not provide Cycles ground truth.

* Light-relative point shadows reused 57 of 216 faces. All 18 displayed frames were byte identical against forced redraw. Four of 36 HDR buffers differed, with maximum absolute channel difference 0.0001221. Offscreen median GPU time changed from 127.19 to 125.63 ms. The mean increased slightly, so no reliable GPU speedup is established.
* Indexed ray scene preparation replaced repeated catalog, BLAS and ID searches. Median preparation fell from 4.47 to 4.11 ms on this route. All displayed images of the final ordinary path matched the forced-redraw control. Against a separate pre-index run three display pixels differed by one code across the sequence. Bit stability across repeated runs remains unproven.
* The experimental world cache uses two GPU banks totaling 8 MiB. It restores previously observed radiance for matching unresolved bounce hits. It still traces the same number of rays. The Metal test recovered an offscreen sample across camera origins, rejected mismatched tags, expired the cached result and tested reset. In the route comparison 23,237 display pixels changed across 18 frames, with a peak change of 29 codes. There is no independent evidence that all changes are improvements. The path remains off by default. No Windows validation.

## Reproduction and limits

Use Python 3.11 or newer and tools/native_compare.py with two staged crashout executables, a new output directory and --profile interleaved --samples 48. The command verifies game content, fingerprints players and kernels, then runs A, B, B, A. Keep power state and other GPU workloads fixed. Retain the full timing traces. The first historical comparison was run manually in the same order. Summary files report discarded simulation time separately.

See VICE tools/render_reference/README.md for matched world and point-shadow captures. Under docs/world-lighting, uncached and cached are before and after point shadow reuse. Screen and world compare standard screen history with optional world reuse before indexing. Indexed is the final default cache policy with interleaved lighting. The world-small directory records a 641×361 run. Hash files list reference then candidate.

The next experiment should isolate traversal cost with paired GPU counter traces under a stable power and clock state. Test world-space reuse against independent direct and indirect reference buffers before using it to skip rays. The present samples depend on visible screen color and can retain view-dependent or outdated local lighting.

## Exact sky-miss experiment (not enabled or pinned)

Use a Release Metal player, staged kernels (including `vice_runtime_world_ray_reuse`),
`vice_render_reference` with gameplay support, and `compare_gameplay_profiles.py`
from the **same** experimental VICE checkout. Install the VICE render-reference
Python dependencies. The existing 20342ac game pin cannot exercise this mode.
Use fresh output directories outside the repo. Keep at least 2.5 GiB free.

```sh
python3 tools/world_reuse.py "$PLAYER" "$CAPTURE" "$COMPARATOR" "$OUT/route" --profile interleaved
```

This runs the archived day/night drive at 1920×1080. The candidate requests
`VICE_WORLD_RAY_REUSE=1`. One control leaves it unset to expose any sampling
changes; the other uses `trace` to force traversal with the candidate's sample
sequence. The old post-hit `VICE_WORLD_RADIANCE` experiment stays off. All
five passes must match the 18 archived checkpoints (world time, camera, sky,
GI, directional ray state and ray instances). The three uninstrumented passes
retain display, raw and resolved captures. Check both per-frame JSON reports,
especially temporal changes, edges and transitions, not just the averages.

Two additional passes collect `VICE_WORLD_RAY_COUNTERS=1` logs without saving
images. The GPU reports the previous submission, so compare only the first
17 checkpoints after 12 warmups. Require consecutive, paired frame IDs, equal
eligible work and traced + reused = eligible. Missing evidence is not a hit.
Exit 2 means a visual difference, no demonstrated reduction or unavailable
counters; malformed data or a broken run raises an error. Exit 0 means fewer
diffuse rays versus forced trace and identical RGB on this route only. Neither
a pass nor a lower ray count proves better lighting or higher native FPS.

For native cadence, keep host power, activity and window state fixed. Leave
the player at spawn and do not run any capture or analysis alongside it.

```sh
for control in default trace; do
    python3 tools/native_compare.py "$PLAYER" "$PLAYER" "$OUT/native-$control" \
        --profile interleaved --warmup 12 --samples 48 --world-ray-reuse "$control" || exit 1
done
```

Each A/B/B/A run excludes the requested warmup, summarizes exactly 48 frames
and retains all complete rows in native.csv. Compare only completed reports
with the same staged fingerprints and profile as the route. These are requested
modes, not proof of shader activity. Never infer ray savings from timings, or
promote a sampling change without motion and independent lighting review.
