# Agent instructions: CRASHOUT

## Before starting work

Read the game README and applicable directory instructions. In the game worktree and the separate engine checkout, check the remote URL, current branch, HEAD, and `git status --short --branch --untracked-files=normal`. Note any unpublished commits, local assets, or edits before switching branches or generating outputs. Leave those in place; use a clean, isolated checkout or worktree instead. Never use a reset, clean, bulk copy or unrequested stash to make the workspace match GitHub.

The engine source of truth is [Pajic-LLC/VICE](https://github.com/Pajic-LLC/VICE). Verify the engine remote points there before fetching its `main`. Read the ownership and promotion rules from the fetched revision, **without checking it out over local work**. For example, from a verified engine clone:

```sh
git fetch origin refs/heads/main:refs/remotes/origin/main
git rev-parse refs/remotes/origin/main
git show refs/remotes/origin/main:docs/engine-sync.md
git show refs/remotes/origin/main:release/validated-engine.json
```

Read this branch’s [vice.lock.json](vice.lock.json). Confirm the canonical repository URL and full 40-character revision; distinguish (1) the game lock, (2) the VICE main head, (3) the published validated target and (4) the engine actually used to build. Check the pin is reachable from fetched main with `git merge-base --is-ancestor <full-pin> refs/remotes/origin/main` in a clone with sufficient history. A development exception is a named, isolated experiment, never a stable engine release. A newer head or an empty validated target is not permission to repin. If a ref, CI receipt or local-work check cannot be verified, report what is missing; do not substitute a fork, stale executable, old app bundle or cached build.

## Where changes belong

Keep reusable runtime, rendering, shader, SDK, tooling and shared-format changes in VICE, with a focused regression and a reviewed upstream PR. Keep game scenes, authored assets, action-to-role bindings, genre-specific tuning and acceptance fixtures here. Camera mathematics, common locomotion/vehicle handling, authoritative controller snapshots and radio selector/native HUD belong to the current shared VICE SDK; do not reintroduce local forks or native platform polling. Keep private station banks and track payloads local. When an engine fix originates locally or in a game experiment, preserve its provenance, port the minimal reusable change against current VICE and test it there. Never copy a legacy engine into this repository, merge one repository wholesale into another, or publish private assets or private consumer evidence.

For a shared change, coordinate a separate pin PR and compatibility evidence on **every maintained VICE consumer**, not just the game that exposed it. Follow [VICE’s release procedure](https://github.com/Pajic-LLC/VICE/blob/main/docs/engine-sync.md): test candidates on their exact SHAs, publish the validated target with evidence, then promote each eligible consumer through normal review. Build outside the source tree; verify the checkout used for the CLI equals the proposed pin. Record the old/new engine SHA, exact game SHA, tests, and any blocked consumer. Keep that consumer’s known-good pin in place if its checks fail. After a merge, read back its target branch’s actual lock; a green candidate does not prove the stable pin moved.

## CRASHOUT acceptance

Follow [VICE pin and promotion](docs/VICE_SYNC.md). Verify publication with `python tools/bootstrap.py --directory <dedicated-external-dir> --verify-published`; run the pin and presentation checks and both native first-block jobs in [consumer CI](.github/workflows/ci.yml). The default first-block smoke is not the Brickell production test. For changes affecting Brickell, smoke the maintained production scene against that same engine and record matched on-device visual or frame-time evidence as appropriate. Do not overwrite the active world, saves, local map changes, radio library or installed playtest to perform a pin update.
