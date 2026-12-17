# Brickell glass review

Use the four authored Hialeah district camera names in `review_cameras`:
`Glass tower frontal`, `Glass tower grazing`, `Side A glass frontal` and
`Side A glass grazing`. The expected position, rotation, and near/far/FOV
are read from that export. The CRASHOUT Brickell composer places the district
at its exported positions; do not translate the camera again. Supply the
same review camera export to both captures, including when the baseline's
district predates those camera names. It is a view recipe, not a substitute
for building each version with its own assets.

The tower is non-enterable. Review depth, repeat patterns, believable variation
and the façade reflection at both angles. Side A is a reachable storefront:
look for an actual readable interior at normal incidence and increasing
reflection at grazing incidence; reject a flat/opaque pane, doubled interior,
side leaks or night lighting that reads as a uniform orange card. Review
wet and specular effects on their own; these shots cover only the two
authored skies. Automated image difference is not a taste or physics score.

## Exact comparison

On the same supported Apple Silicon Mac, build two staged games and use the
same display/host power conditions, view recipe and rendering preset.
Use an engine capture executable supporting the fixed camera, lens and
exposure contract (VICE capture-only draft #469 or a verified descendant).
A non-matching ordinary executable fails closed. This branch changes no game
engine pin; don't use a production user build as a stand-in for the candidate.
If comparing content alone, use the same engine build and executable for both.
If comparing engine code, use the same authored content for both, carrying
only the intended engine changes and the same capture support. Record the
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
