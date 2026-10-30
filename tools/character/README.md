# Protagonist authoring

Run in Blender 4.5.2 LTS with MPFB revision `6ff1eb358f6c1959ced77e79e6dd2406d9a71f49` and the CC0 MakeHuman core asset archive listed in the provenance document. The game has no runtime dependency on Blender or MPFB.

Set `CRASHOUT_AUTHORING_ROOT` to a dedicated scratch directory. Place MPFB in `work/vendor/mpfb2`, extracted core assets in `work/vendor/system-assets`, and create `work/character-authoring`. Run `create_actor.py`, then `animate_export.py` with Blender's `--background --python-exit-code 1 --python` flags. Run `normalize_glb.py` with Python to normalize only tiny uniform-scale decomposition roundoff and establish idle/walk/ride ordering. Import the exported GLB with `vice rig import` into a new directory. The importer remaps nodes into hierarchy order; derive slot and foot-node metadata from the imported node names after each topology change.

`foot_metadata.py` records the foot-to-strap transforms. It is an authoring aid for this specific rig, not a runtime pose database. The game reads current intent directly from VICE's presentation service each update.

After import, run `foot_metadata.py` against the imported hierarchy, then `tools/author_brickell.py` and `tools/add_game_physics.py`. The latter validates the foot node names and emits `game/foot_bindings.hpp`; mesh additions must never be handled by manually incrementing bone indices. The smoke test checks this source-to-import contract.

## Supplied FaceBuilder head

`sources/head/head.obj` is the unchanged user export. The body authoring step fits this head with a documented 64 mm test interpupillary distance, attaches its neck/head weights, retains its UVs, separates glossy eye surfaces, and builds the groom on its actual scalp. `integrate_facebuilder.py` consumes the checked-in head atlas, so normal rebuilds do not need the reference photographs.

To rebake from the original references, set `CRASHOUT_REFERENCE_ROOT` to the folder containing the supplied frontal and side images, then run `inspect_facebuilder.py`, `texture_facebuilder.py`, and `bake_face_detail.py` with Blender. They write to `CRASHOUT_AUTHORING_ROOT/work/facebuilder-character`. Inspect all views and copy the approved maps/metadata into `sources/head` before rebuilding the actor. The photo projections retain lighting and are an initial texture study. Keep original photographs external to the repository.

`prepare_brickell_assets.py` requires Pillow and the downloaded source assets; set `CRASHOUT_ENGINE_SOURCE` when refreshing the project shader. Reimport the GLB, derive bindings from names, regenerate the World/foot header, then run normal consumer acceptance and native character review. `V` opens a close front inspection view; Q/R can rotate it to inspect the profile.
