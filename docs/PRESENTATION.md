# Brickell presentation admission

Use the current shared standard in VICE at `docs/presentation-standard.md`.
The native game and replay both use VICE's standard profile for presentation.
Balanced and probes are development modes. The First Block mechanics smoke test
can pass independently of this gate.

The required route checkpoints, regional thresholds and P95 render-time budget live in
`tools/brickell-presentation.json`. They cover the arcade, transit block and Biscayne lobby by day and night,
Caliza, Side A, Verde, and a close gameplay view of Tyler. The
capture records normal input at fixed simulation ticks, checks the active sky
and renderer, and keeps camera pose and timing with each image.

Capture a candidate with `tools/presentation.py --build BUILD_JSON --bundle
BUNDLE --capture VICE_CAPTURE --output NEW_EVIDENCE_DIRECTORY`. The VICE
checkout and capture tool must include the presentation setup in the CRASHOUT
engine lock. The input bundle is the one used for the build.

Review each tenant and all visible content along the route, including pedestrians,
clothing, vegetation and the near and distant building envelope. Retain specific
approval evidence for every category in the profile. Reject placeholders and
document repair work. The capture thresholds detect drift against the approved
native baseline. Review thresholds and baseline updates alongside the frames and
motion before approval.

Production builds use `tools/build.py --presentation SETTINGS.json` with the
ordinary `--vice` and `--brickell-bundle` arguments. The settings contain
`engine`, `capture`, `baseline`, `review` and `output` paths. The review
contains `version: 1`, a `reviewer`, an `approval_reference`, the candidate
`build_sha256`, the SHA-256 of the baseline `capture.json` as `baseline_sha256`,
and the named `reviews` with `status: approved` and specific `evidence`.
Packaging for presentation requires the gate's approved build output. Keep the
review and verified evidence with it. Development builds are available for
diagnosis and must remain identified as such.

No Brickell baseline or approval is currently recorded. The first evidence run
is audit material. Area expansion stays on hold pending the asset, native visual
and performance review.
