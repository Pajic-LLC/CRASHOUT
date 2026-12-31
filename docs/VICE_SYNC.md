# VICE engine pin and promotion

`vice.lock.json` records the exact VICE commit built by CRASHOUT. Do not use a floating branch or replace the pin with an engine that drops the current game’s runtime features.

1. Validate changes in VICE and land the engine commit upstream on VICE `main`. Keep experimental renderer paths off until measured and reviewed.
2. Propose a separate CRASHOUT pin PR on each maintained branch. Run both native consumer gates against the exact SHA, and verify the VICE-main ancestry check passes. A draft may test a candidate that is not published yet; do not merge it while the publication check fails.
3. Compare an exact-pin preview on real hardware when runtime, shaders or packaging change. CI alone does not verify Brickell motion, frame cadence or visible quality. No FPS uplift is inferred from a pin change.
4. Retain the exact engine and consumer commits and their checks with the pin change. Revert the lock through a reviewed commit to restore the prior verified build if needed.

Production Brickell and the older default game build are tested independently. Historical showcase and prototype branches are not release targets. The lock does not enable engine feature flags.

## Non-release development pins

A lock may record `"channel": "dev"` when CRASHOUT needs an immutable VICE `main` SHA for measurement before VICE publishes `release/validated-engine.json`. Mark that lock `NON-RELEASE` in `status` and keep the exact 40-character revision. This is a development reference only.

Release gating stays unchanged. `tools/vice_release_guard.py` still requires the game lock to match a published validated VICE revision once that channel is published. A `channel: "dev"` pin is not a validated release and is not a production promotion.
