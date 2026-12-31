# CRASHOUT

The current Brickell scene uses the [v34 City Centre build and test guide](tools/bcc/README.md). The 115 modeled frontage segments include 20 crossing interiors with estimated layouts. Modeled shoes, apparel, bags, eyewear and perfume use the updated retail material library. Rebuild the fitted actor with the scene to pick up the current movement clips. The [earlier Tyler and M3 guide](docs/CENTRE.md) covers the previous preview. The supplied car is restricted to noncommercial use.


CRASHOUT is VICE's first production-driving game project. This private repository
owns the world, assets, handling setup, player controls, vehicle damage rules,
contact relationships and its acceptance scenario. VICE remains a separate engine.

The current milestone is a small Florida-inspired prototype block: walk through a compact Brickell-inspired parody district, enter an unbranded compact, drive, hit an avoidable barrier, exit, talk to a
nearby contact, save and restart. The automated driver uses the same SDK controls
as human input. It never teleports to complete the scenario or fabricates damage.

The production target is the [first believable minute](docs/SHOWCASE_GATE.md): Tyler seated naturally in his car, convincing cabin presentation and audio, analog driving on this compact block, and authored daytime and night conditions. The current walk/crash/talk loop is a technical regression route. It does not replace or pass that showcase gate. Broad city and system expansion waits for the quality gate.

The exact Tyler source joins the supplied head to the Blender Realistic Male
base in its original A-pose. The First Block regression uses the existing rigged body
pending animation retargeting to the exact source. The Blender assembly keeps
the supplied head, groom and shorts separate from the base. The display masks
can be switched off to inspect the full original surfaces.

See [the renderer investigation and matched gameplay results](docs/BRICKELL_RENDERER_INVESTIGATION.md).
See [the Brickell technical investigation and benchmark](docs/BRICKELL_PRODUCTION_BENCHMARK.md).
See [Brickell presentation admission](docs/PRESENTATION.md) for the
required native evidence and asset review before presentation packaging.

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

For the playable arcade, use the neutral bundle produced by Project Hialeah's
`python -m brickell.package` workflow. Pass its directory, which contains
`district.json` and `runtime-assets/`, to CRASHOUT:

```sh
python3.11 tools/build.py --vice /path/to/vice --brickell-bundle /path/to/brickell-bundle
python3.11 tools/play.py --vice /path/to/vice --brickell-bundle /path/to/brickell-bundle
```

This starts Tyler at the public approach. **G** toggles jogging and **Space** sprints
while on foot. **B** changes shoulder, **C** cycles follow distance, and **Z/X**
adjust field of view. The coupe is parked by the avenue to the right and behind
the approach. **T** cycles Drift FM, Citrus FM and off. Follow the sidewalk east
past Side A and Verde to reach the Eighth Street transit block. Press **1** for
daylight or **2** for night in the composed Brickell world. Both profiles use the
same camera, character position and street layout. The arcade and the original
First Block route have separate project IDs and checkpoints. The original route remains the entry point for `tools/smoke.py`.

On Windows use `python`, and the reported `Release/vice.exe`. Textured materials require DXC; macOS additionally requires Apple's Metal Shader Converter. Pass their executable paths to bootstrap with `--dxc PATH` and `--metal-shader-converter PATH`. Keep dependency builds in the OS cache or another local directory outside cloud-synced folders.

Bootstrap verifies the published Brickell engine revision in `vice.lock.json`. This milestone integrates the physical joint/rig foundation, animation blending, lit material rendering and native playback. Hosted Windows game acceptance must be verified separately; a local Mac result does not establish it.

Build prints `game_executable`: launch that native executable for human play.
WASD/arrows move or drive, E enters/exits, Space brakes,
F interacts within two metres of the nearby contact. Stop before exiting. Escape
closes the native Runtime. Hold the right mouse button and drag to orbit; ordinary
mouse movement leaves the camera steady. Q/R rotate the camera in steps; C toggles a closer view; V opens a close front character inspection view; N inspects footwear. Camera distance and angle reconstruct from its saved World pose. The default authored world has no automated driver.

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

## VICE engine pin

CRASHOUT is unreleased. Every unreleased Pajic game tracks the latest `Pajic-LLC/VICE` `main` commit by exact SHA, and that pin is bumped promptly as `main` moves. Only a released game uses validated-release pinning.

Before resuming engine/game development, run `python tools/vice_release_guard.py`. CI also checks this on every push and pull request. While CRASHOUT remains unreleased, keep `"released": false`, `"channel": "main"`, and the exact VICE `main` SHA in `vice.lock.json`. After the game is released, pin the validated VICE release and run `python tools/vice_release_guard.py --apply` in a dedicated branch/worktree; review the exact lock change, then rebuild, cook and pass the native macOS ARM64 and Windows x64 save/restart gates before merging the pin update.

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
See `docs/PHASE0.md` for current gaps and production priorities.

## Brickell protagonist capability test

The provisional head comes from the user's `FBHead` Blender mesh. Its collar is fitted
to Tyler's existing body and the original atlas is retained. Walk, jog and sprint
use new authored two-bone gait poses with authored foot roll and support clearance.
The coverage fit applies to the default outfit. See
[the editable character](sources/Tyler-review3.blend) and
[its slot manifest](sources/appearance.json).

Locomotion accelerates from measured World velocity, turns gradually and blends idle/walk by actual speed. Each slide sole is a dynamic rubber body connected to a sampled forefoot target by a bounded hinge. This tests contact, friction, heel lag and checkpoint reconstruction. It does not implement soft rubber, foot release, full-body balance or terrain-aware whole-leg IK.

The front assembly has a solver-breakable structural connection. A failed connection releases the physical part and cuts its dependent light. Its measured impulse, failure state and dependency cause persist across saves. Scalar cosmetic damage remains for the original relationship scenario. This is not a deformable chassis, suspension-damage model or occupant injury simulation.

The block uses tiled asphalt/concrete color, normal and roughness maps, an HDR environment, sun shadows and separate glass/metal surfaces. These establish material and rendering capability; they do not establish the target production fidelity.

## Canonical product and quality requirements

Read [SHOWCASE_GATE.md](docs/SHOWCASE_GATE.md), [GAME_SCOPE.md](docs/GAME_SCOPE.md), and [PRODUCT_SCOPE.md](docs/PRODUCT_SCOPE.md) together. The next gate is Tyler and his car on one compact block in daytime and night. Technical checks do not establish presentation quality. Controller support is a Phase 0 requirement; keyboard-only acceptance does not pass the showcase.

The character remains an unapproved likeness study. Latest pose authoring uses an anatomical two-link solve to avoid the earlier mirrored limb twists. Slides have padded straps and dynamic soles; they do not supply body balance or soft rubber simulation.

The arcade pass includes thinner probe-lit glazing, less intense daylight, distinct
shop displays, window hardware, drains and café service details. Glass uses the
architectural dielectric approximation in VICE's Brickell rendering branch.
The engine lock pins the published VICE Brickell integration commit. The packaged review uses `VICE_GAMEPLAY_RENDER_PROFILE=probes` for
stable cascaded shadows and authored reflection probes. Use `balanced` to retain
interleaved ray-traced indirect lighting. The probe profile keeps the baked indirect
environment while disabling the per-frame ray-traced GI and reflections.

The arcade includes three independently fitted Realistic Male and Female pedestrian actors selecting nearby
goals and avoiding other walkers. Vehicle, station and spatial audio are World-owned.
Press **T** for [four original instrumental stations](docs/RADIO.md) and off. Room effects remain prototypes. Facial animation, live terrain IK, independent
animation layers, garment simulation and production NPC assets remain open.

`tools/review_live.py` records a continuous route using the VICE wall clock,
native frame timestamps and the VICE stereo mix. It requires the patched
`vice_render_reference` tool and an FFmpeg executable. The capture cadence is
variable and the rendered frame sample count is reported separately.

### Brickell native lighting comparison

Run the macOS app for standard rendering. The sibling
`CRASHOUT Brickell.interleaved.command` launches the same package with an
alternate lighting profile. Keep both together. It traces diffuse lighting
and ambient visibility on complementary pixels each frame, retaining
directional ray shadows and reflections. Thin geometry and moving edges can
show more noise. The HUD identifies the active profile and actual pixel size.

On the M2 Pro the initial 1080p window runs measured 4.64 and 6.20 FPS
respectively. Both fail the gameplay budget. Reproduce with
`tools/native_cadence.py` and the same staged executable, once per
`--profile standard` and `--profile interleaved`. Pass a fresh output directory
for each. The tool stops its own test process after sampling. Use the
engine's compare_gameplay_profiles.py on fixed-tick replay captures to check
visual drift separately.
