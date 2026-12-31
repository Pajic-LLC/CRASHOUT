# CRASHOUT agent notes

## VICE engine pin

CRASHOUT is an unreleased game. Every unreleased Pajic game tracks the latest `Pajic-LLC/VICE` `main` commit by exact 40-character SHA, and that pin is bumped promptly as `main` moves. Only a released game uses validated-release pinning against VICE `release/validated-engine.json`.

- Record the exact SHA in `vice.lock.json`. Do not put a floating branch name in `revision`.
- While CRASHOUT remains unreleased, keep `"released": false` and `"channel": "main"`.
- `python tools/bootstrap.py --verify-published` still requires the locked SHA to be published on VICE `main`.
- `python tools/vice_release_guard.py` accepts an unreleased game tracking `main`. After the game is released, set `"released": true` and pin the validated VICE release; the guard then fails closed on drift.
- Do not change VICE or its release pointers from this repository.
