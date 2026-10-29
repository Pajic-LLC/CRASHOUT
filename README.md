# CRASHOUT — First Block

CRASHOUT is VICE's first production-driving game project. This private repository
owns the world, assets, handling setup, player controls, vehicle damage rules,
contact relationships and its acceptance scenario. VICE remains a separate engine.

The current milestone is a small Florida-inspired prototype block: walk from a
home, enter an unbranded compact, drive, hit an avoidable barrier, exit, talk to a
nearby contact, save and restart. The automated driver uses the same SDK controls
as human input. It never teleports to complete the scenario or fabricates damage.

Before broad game expansion, CRASHOUT must pass the showcase quality gate in
`docs/SHOWCASE_GATE.md`: one tiny Tyler-and-car slice must look and feel genuinely
premium in both daytime and night conditions. The purpose is to prove the visual,
physical and sensory ceiling before scaling the city and feature set.

## Game direction

Read the design docs together before making product assumptions:

- `docs/PHASE0.md` — immediate technical production milestone and current blockers.
- `docs/SHOWCASE_GATE.md` — quality gate that must be proven before broad game
  expansion: Tyler, car, one block, day/night, presentation-grade graphics/audio/
  camera/driving.
- `docs/GAME_SCOPE.md` — current story, protagonist, relationships, dynamic social
  casting and narrative guardrails.
- `docs/PRODUCT_SCOPE.md` — broader long-term CRASHOUT world and systems scope,
  preserving the 2026-10-27 game/VICE reference so narrower later discussions do
  not accidentally erase vehicles, traffic, economy, property, weather, audio,
  phone, population, persistence and other product pillars.

Where the documents differ, `PHASE0.md` governs what is being built technically
right now, `SHOWCASE_GATE.md` governs the quality threshold before expansion,
`GAME_SCOPE.md` governs current narrative decisions, and `PRODUCT_SCOPE.md`
preserves the broader target. Game-specific semantics stay here; VICE remains
generic.

## Build

Requires Python 3, Git, CMake 3.28+ and the platform C++ compiler (Apple command-line
tools on macOS ARM64; Visual Studio C++ tools on Windows x64).

```
python3 tools/bootstrap.py --directory /absolute/path/outside/CRASHOUT/dependency
python3 tools/build.py --vice /absolute/path/to/dependency/build/tools/vice_cli/vice
python3 tools/smoke.py --vice /absolute/path/to/vice --output evidence/first-block.json
python3 tools/play.py --vice /absolute/path/to/vice
python3 tools/play.py --vice /absolute/path/to/vice --resume SLOT
```

On Windows use `python`, and the reported `Release/vice.exe`. Bootstrap verifies the
exact engine revision in `vice.lock.json`. It currently pins a **candidate revision
of VICE PR #432**, which adds generic headless project playback. The game does not
require the separate physical-rig research PR #431. Update the lock only after
validating both this project's CI and VICE's regressions.

Build prints `game_executable`: launch that native executable for human play.
WASD/arrows move or drive, mouse orbits camera, E enters/exits, Space brakes,
F interacts within two metres of the nearby contact. Stop before exiting. Escape
closes the native Runtime. The default authored world has no automated driver.

`tools/play.py` opens native play with a development console: type `save SLOT`
there, then `quit`. Restart with `--resume SLOT`. Immutable World checkpoints and
an atomic metadata-only slot pointer live in the OS user-data directory, outside
the repository. Revision/checksum validation prevents accidental incompatible
loads. This console is temporary development UX; an in-game save menu is pending.

Build inputs are explicitly listed in `build-inputs.json`, copied into an immutable
content-keyed OS cache outside cloud-synced source directories, and cooked/staged
through the standard VICE CLI. The cache also includes the CLI installation path
so CMake module caches cannot leak absolute SDK paths between engine checkouts.
Game builds contain no vendored engine source.

## What is proven

`tools/smoke.py` builds the actual native module, then runs it against VICE's real
physics/presentation lifecycle. Four separate Runtime sessions checkpoint and
resume during walking, mounted driving, completed collision/interaction, and after
completion. Assertions cover persistent IDs, contact damage, safe exit, relationship
consequences, retained causal parents, time, and absence of duplicated damage or
interaction. CI runs this on macOS ARM64 and Windows x64.

These are prototype visuals and a technical first playable, not final character
animation, driving quality, a polished conversation system or finished game UI.
Headless tests do not establish rendering, actual input or audible playback quality.
See `docs/PHASE0.md` for current gaps and `docs/SHOWCASE_GATE.md` for the presentation
bar the project must prove next.
