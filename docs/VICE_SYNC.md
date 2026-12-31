# VICE engine pin and promotion

`vice.lock.json` records the exact VICE commit built by CRASHOUT. Do not use a floating branch or replace the pin with an engine that drops the current game’s runtime features.

Every unreleased Pajic game tracks the latest `Pajic-LLC/VICE` `main` commit by exact SHA, and that pin is bumped promptly as `main` moves. Only a released game uses validated-release pinning.

1. Validate changes in VICE and land the engine commit upstream on VICE `main`. Keep experimental renderer paths off until measured and reviewed.
2. Propose a separate CRASHOUT pin PR on each maintained branch. Run both native consumer gates against the exact SHA, and verify the VICE-main ancestry check passes. A draft may test a candidate that is not published yet; do not merge it while the publication check fails.
3. Compare an exact-pin preview on real hardware when runtime, shaders or packaging change. CI alone does not verify Brickell motion, frame cadence or visible quality. No FPS uplift is inferred from a pin change.
4. Retain the exact engine and consumer commits and their checks with the pin change. Revert the lock through a reviewed commit to restore the prior verified build if needed.

Production Brickell and the older default game build are tested independently. Historical showcase and prototype branches are not release targets. The lock does not enable engine feature flags.

## Unreleased games track VICE main

CRASHOUT is unreleased. Its lock records `"released": false`, `"channel": "main"`, and the exact 40-character VICE `main` SHA. Bump that SHA promptly when VICE `main` moves.

`tools/vice_release_guard.py` accepts this unreleased main-tracking pin. `tools/bootstrap.py --verify-published` still requires the SHA to be published on VICE `main`.

## Released games pin a validated VICE release

After a game is released, set `"released": true` and pin the revision published in VICE `release/validated-engine.json`. The release guard then requires the game lock to match that validated revision and fails closed on drift.
