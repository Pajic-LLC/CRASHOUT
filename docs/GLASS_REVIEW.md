# Brickell glass review

Use the four authored Hialeah district camera names in `review_cameras`:
`Glass tower frontal`, `Glass tower grazing`, `Side A glass frontal` and
`Side A glass grazing`. The expected position, rotation, and near/far/FOV
are read from that export. The CRASHOUT Brickell composer places the district
at its exported positions; do not translate the camera again. Supply the
same review camera export to both captures, including when the baseline's
district predates those camera names. It is a view recipe, not a substitute
for building each version with its own assets.

The BCC Rise tower rooms are non-enterable. Review depth, repeat patterns, believable variation
and the façade reflection at both angles. Side A is a reachable storefront:
look for an actual readable interior at normal incidence and increasing
reflection at grazing incidence; reject a flat/opaque pane, doubled interior,
side leaks or night lighting that reads as a uniform orange card. Review
wet and specular effects on their own; these shots cover only the two
authored skies. Automated image difference is not a taste or physics score.

## QA build admission

Keep the production `vice.lock.json` untouched. On an ARM64 Mac with Xcode
Metal tools, Blender 4.5, Git LFS, CMake 3.28+, Python 3.11+ and the Hialeah
Python requirements, point `VICE_DXC` and `VICE_METAL_SHADER_CONVERTER` at
already provisioned working tools. Use a fresh build of the exact QA commit
and both neutral bundles exported using that checkout:

```sh
cmake -S "$QA_VICE" -B "$SCRATCH/vice-build" -DCMAKE_BUILD_TYPE=Release \
  -DVICE_BUILD_TESTS=OFF -DVICE_BUILD_EDITOR=OFF -DVICE_BUILD_LAB=OFF \
  -DVICE_BUILD_TOOLS=ON -DVICE_BUILD_PLAYER=ON -DVICE_ENABLE_JOLT_RIGID_BODY=ON
cmake --build "$SCRATCH/vice-build" --config Release --parallel 4
VICE_CLI="$SCRATCH/vice-build/tools/vice_cli/vice"
BASE_CAPTURE="$SCRATCH/vice-build/tools/render_reference/vice_render_reference"
CANDIDATE_CAPTURE="$BASE_CAPTURE"
for side in before after; do
  python tools/build.py --vice "$VICE_CLI" --brickell-bundle "$SCRATCH/$side-bundle" \
    --glass-qa-engine "$QA_VICE" --cache-root "$SCRATCH/$side-cache" > "$SCRATCH/$side-build.json" || exit 1
done
```

`--glass-qa-engine` is deliberately separate from the normal build and cannot
be combined with the release, smoke, Tyler or M3 preview paths. It requires
a clean engine tree at the exact SHA, matches the CLI's CMake source, and
accepts only byte-identical reviewed `vice_surface_v3.hlsl` in the bundle
(SHA-256 `71ea0694e3a74633f25bb2e48c8e0340d5a0310fb10e3c7c7d58a4f287b874a4`). The stock path
still rejects unreviewed shaders. No private preview materials are needed.
The baseline and candidate share the same mapped Blender scene from
Hialeah [`cd554ea`](https://github.com/leonpajicc/ProjectHialeah/commit/cd554ea38163f40851dec7f0b35834b1a29fe337).
Hydrate `brickell/art/arcade.blend` with Git LFS (131,211,386 bytes), then
run these steps from that Hialeah checkout:

```sh
"$BLENDER" -b --factory-startup brickell/art/arcade.blend --python-exit-code 1 \
  -P brickell/art/city_centre.py -- "$SCRATCH/centre.blend"
"$BLENDER" -b --factory-startup "$SCRATCH/centre.blend" --python-exit-code 1 \
  -P brickell/art/glass_review.py -- --output "$SCRATCH/glass.blend"
python -m brickell.package --bundle-only --blend "$SCRATCH/centre.blend" \
  --blender "$BLENDER" --engine-source "$QA_VICE" --bundle "$SCRATCH/before-bundle"
python -m brickell.package --bundle-only --window-rooms --blend "$SCRATCH/glass.blend" \
  --blender "$BLENDER" --engine-source "$QA_VICE" --bundle "$SCRATCH/after-bundle"
```

Use `$SCRATCH/after-bundle/district.json` as the common `DISTRICT_JSON`
camera recipe. The build receipt retains each actual bundle hash separately.
The isolated room comparison requires zero pilot rooms before and exactly
16 after, with the same capture binary and exact engine/cooker.

## Exact comparison

On the same supported Apple Silicon Mac, build two staged games and use the
same display/host power conditions, view recipe and rendering preset.
Use the combined QA VICE checkout
`2e4c78a61fb61e791f6bd514d299dd9b63a72c34`, which contains the optional room material and
the fixed camera, lens and exposure support (VICE drafts #469 and #470).
A non-matching ordinary executable fails closed. This branch changes no game
engine pin; don't use a production user build as a stand-in for the candidate.
If comparing content alone, use the same engine build and executable for both.
A broader engine-only review using the same authored content should be
a separate ordinary comparison, not a 0-to-16 room admission result. Record the
source SHAs from the actual build inputs. The receipt distinguishes these
operator-supplied source labels from measured binary and staged-build hashes.

```sh
python tools/glass_review.py capture --build "$BASE_BUILD_JSON" --district "$DISTRICT_JSON" \
  --capture "$BASE_CAPTURE" --game-revision "$BASE_GAME_SHA" --engine-revision "$BASE_ENGINE_SHA" \
  --output "$SCRATCH/baseline"
python tools/glass_review.py capture --build "$CANDIDATE_BUILD_JSON" --district "$DISTRICT_JSON" \
  --capture "$CANDIDATE_CAPTURE" --game-revision "$CANDIDATE_GAME_SHA" --engine-revision "$CANDIDATE_ENGINE_SHA" \
  --output "$SCRATCH/candidate"
python tools/glass_review.py compare --baseline "$SCRATCH/baseline" \
  --candidate "$SCRATCH/candidate" --output "$SCRATCH/glass-comparison.json"
```

The review consists of eight RGB 1920×1080 shots per build. A normal game
key selects day/night. Each shot has the same fixed stepping, the standard
lighting profile and fixed exposure 1.0 (no auto exposure), using the exact
camera across the two skies. Keep its final image, CSV, input, log, checked
build and capture fingerprints. Frame times are offscreen Metal render and
GPU samples, not gameplay FPS. Capture directories are private evidence; do
not commit captures or external licensed assets.

Comparison verifies hashes, exact camera and sky, all eight views, matched
tapes, profile and exposure, ordered simulation ticks, nonblank crops and
discernible day/night and frontal/grazing differences. It computes absolute
RGB deltas over the center half of each shot; retain the full frame for
manual reflection and edge review. If either surface has no matched region
with at least 0.1% of pixels differing by more than two 8-bit codes, the
status is `no_measurable_change` (exit 2). Otherwise it is
`needs_visual_review`, **not** quality approval. The threshold screens out
trivial changes, not all possible renderer noise. Compare a second unchanged
baseline if repeatability is uncertain.

`python tests/test_glass_review.py` exercises synthetic images and telemetry,
including missing, blank and no-op evidence. It does not run Metal.
