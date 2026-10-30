# Protagonist authoring

Run in Blender 4.5.2 LTS with MPFB revision `6ff1eb358f6c1959ced77e79e6dd2406d9a71f49` and the CC0 MakeHuman core asset archive listed in the provenance document. The game has no runtime dependency on Blender or MPFB.

Set `CRASHOUT_AUTHORING_ROOT` to a dedicated scratch directory. Place MPFB in `work/vendor/mpfb2`, extracted core assets in `work/vendor/system-assets`, and create `work/character-authoring`. Run `create_actor.py`, then `animate_export.py` with Blender's `--background --python-exit-code 1 --python` flags. Run `normalize_glb.py` with Python to normalize only tiny uniform-scale decomposition roundoff and establish idle/walk/ride ordering. Import the exported GLB with `vice rig import` into a new directory. The importer remaps nodes into hierarchy order; derive slot and foot-node metadata from the imported node names after each topology change.

`foot_metadata.py` records the foot-to-strap transforms. It is an authoring aid for this specific rig, not a runtime pose database. The game reads current intent directly from VICE's presentation service each update.

After import, run `foot_metadata.py` against the imported hierarchy, then `tools/author_brickell.py` and `tools/add_game_physics.py`. The latter validates the foot node names and emits `game/foot_bindings.hpp`; mesh additions must never be handled by manually incrementing bone indices. The smoke test checks this source-to-import contract.
