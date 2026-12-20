# Brickell lighting and input measurements

Apple M2 Pro, 16 GB, Metal, 1920×1080. The final package uses VICE 119aa99. Standard remains the default. The optional interleaved profile alternates diffuse GI and ambient occlusion rays across complementary pixels each frame. Reconstruction excludes untraced values. This saves ray work at full output resolution and can lose local detail.

## Native window at spawn with HUD

| Run | Profile | Frames | FPS | Wall p95 ms | GPU median ms | Frames over 16.67 ms |
|---|---|---:|---:|---:|---:|---:|
| final-full | standard | 62 | 4.47 | 230.25 | 178.91 | 62 |
| final-alt | interleaved | 61 | 5.96 | 172.71 | 126.57 | 61 |
| native-standard | standard | 122 | 4.64 | 220.47 | 171.51 | 122 |
| native-interleaved | interleaved | 123 | 6.20 | 169.86 | 121.32 | 123 |

The longer native runs preceded the input change. The final runs reversed the order. FPS uses wall time. The GPU column measures a subset of frame work. These short runs cannot establish sustained driving performance. Startup clock clamping discarded over a second in each final trace. See brickell-profiles for the CSV and JSON records.

Run from CRASHOUT with the packaged executable path in LAUNCH and fresh output directories.

```sh
python3 tools/native_cadence.py "$LAUNCH" full --profile standard --samples 60
python3 tools/native_cadence.py "$LAUNCH" alt --profile interleaved --samples 60
```

## Motion and image error

The 24-frame moving offscreen run reduced median render time from 199.68 to 146.99 ms and median GPU time from 172.91 to 121.17 ms. Earlier ray sorting trials took 256.07 and 262.68 ms against a 256.16 ms control and were dropped.

A separate comparison used 12 warmup frames and 18 matched checkpoints spaced 120 fixed ticks apart through changing light and vehicle input. Capture both profiles with VICE_GAMEPLAY_LINEAR=1 and compare the two capture directories using VICE tools/render_reference/compare_gameplay_profiles.py. The input tape, frame metadata and paired.json retain the measurements. Raw image dumps are transient.

Median resolved scene-linear RGB RMSE was 0.00399, worst 0.00577 and worst center 0.00665. Median display RGB RMSE was 2.86 codes, with an isolated peak of 166 out of 255. The baseline is standard VICE. Large local differences need motion review and independent Cycles comparisons before enabling this by default. Four 641×361 frames also produced finite results including the final column.

## Input

VICE assigns queued key transitions to 120 Hz simulation ticks using [AppKit event timestamps](https://developer.apple.com/documentation/appkit/nsevent/timestamp) and [Windows message time](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getmessagetime). The runtime profile test preserved six ticks of movement for a press from 53 to 103 ms even within one 200 ms frame. This tests simulation timing. Display latency remains high and Windows execution is unverified.

## Next checks

Profile the remaining GPU work by pass, measure disocclusion error in consecutive frames and repeat on independently authored scenes. Require sustained native traversal within 16.67 ms and independent visual review before production acceptance.
