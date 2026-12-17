# Brickell lighting sample density

17 December 2026 · VICE a0e7c40 · M2 Pro 16 GB · Metal · 1920×1080

Keep standard as default. Quarter is an optional performance experiment. It traces diffuse GI and AO on opposite corners of each 2×2 block and rotates through all corners over four frames. It preserves ray shadows, reflections and output dimensions. A wider depth-aware AO filter reduces spatial noise. Four frames take about 0.72 seconds at the current cadence, so disocclusion and rapidly moving details remain at risk.

## Native window, spawn, HUD on

| Order | Profile | Frames | FPS | Wall p95 ms | GPU median ms | Over budget |
|---|---|---:|---:|---:|---:|---:|
| trial | quarter | 74 | 5.54 | 199.64 | 136.47 | 74 |
| trial | interleaved | 72 | 4.77 | 230.47 | 162.27 | 72 |
| trial | standard | 72 | 3.61 | 293.72 | 224.28 | 72 |
| repeat | standard | 48 | 3.61 | 290.99 | 228.29 | 48 |
| repeat | interleaved | 48 | 4.73 | 224.68 | 164.89 | 48 |
| repeat | quarter | 50 | 5.55 | 204.83 | 133.48 | 50 |

Quarter gained 16–17% over interleaved within this build. Every measured frame exceeded 16.67 ms. The previous session measured 5.96 FPS interleaved and 4.47 standard, both faster than their respective reruns. The cause of the slowdown remains unresolved. Do not infer a cross-session speedup. The clock discarded time on long frames, especially in standard. See the per-frame traces. These short spawn tests cannot establish sustained traversal performance.

## Matched image tests

All errors use standard as the baseline. The route uses 18 one-second checkpoints including driving and day/night transitions. Motion uses 16 frames at 20 physics ticks per image. These are deterministic offscreen captures. Some motion capture work overlapped a smoke test, so use the native runs for timing.

| Set | Variant | Resolved linear RGB RMSE | Display RGB RMSE | Edge RMSE | Luma change error | Max channel difference |
|---|---|---:|---:|---:|---:|---:|
| route | interleaved | 0.003987 | 2.86 | 3.38 | 1.71 | 166 |
| route | quarter initial | 0.007024 | 5.28 | 5.87 | 3.09 | 190 |
| route | quarter | 0.005531 | 3.97 | 4.50 | 2.35 | 186 |
| motion | interleaved | 0.003924 | 2.68 | 2.32 | 1.79 | 138 |
| motion | quarter | 0.005871 | 3.80 | 3.07 | 2.74 | 187 |

Values are medians except the maximum. Display metrics use 8-bit codes. Edge RMSE measures changes in adjacent luma differences on standard edges of at least 16 codes. The wider filter reduced error against the initial quarter implementation but still trails interleaving. Switching to cascades in an earlier trial saved just 3.30 ms median offscreen GPU time versus initial quarter and raised resolved RMSE from 0.00702 to 0.00902. That trial was removed. The odd-size check found finite raw and resolved RGB across four 641×361 frames. Border means list final row then final column.

These tests measure agreement, not physical accuracy. No independent Cycles, Windows, long-session or production asset sign-off. Next isolate the same-profile slowdown with alternating builds under controlled power conditions, then profile ray traversal and scene submission separately. Median GPU time alone remains over eight times the full frame target.

## Reproduction

Use the pinned VICE player and matching cooked kernels. From CRASHOUT run tools/native_cadence.py with the packaged Launch executable, fresh output directory, --profile and --samples 72, then reverse the order with 48. Polling may capture extra frames. Use VICE tools/render_reference/gameplay_sweep.py as documented in its README with docs/brickell-profiles/drive-final/inputs.txt. The default settings reproduce motion. Use --warmup 12 --frames 18 --stride 120 for the route. Measurements live in docs/quarter-sampling.
