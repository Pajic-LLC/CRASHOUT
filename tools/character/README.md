# Protagonist authoring

Run in Blender 4.5.2 LTS with MPFB revision `6ff1eb358f6c1959ced77e79e6dd2406d9a71f49` and the CC0 MakeHuman core asset archive listed in the provenance document. The game has no runtime dependency on Blender or MPFB.

Set `CRASHOUT_AUTHORING_ROOT` to a dedicated scratch directory. Place MPFB in `work/vendor/mpfb2`, extracted core assets in `work/vendor/system-assets`, and create `work/character-authoring`. Run `create_actor.py`, then `animate_export.py` with Blender's `--background --python-exit-code 1 --python` flags. Run `normalize_glb.py` with Python to normalize only tiny uniform-scale decomposition roundoff and establish idle/walk/ride ordering. Import the exported GLB with `vice rig import` into a new directory. The importer remaps nodes into hierarchy order; derive slot and foot-node metadata from the imported node names after each topology change.

`foot_metadata.py` records the foot-to-strap transforms. It is an authoring aid for this specific rig, not a runtime pose database. The game reads current intent directly from VICE's presentation service each update.

After import, run `foot_metadata.py` against the imported hierarchy, then `tools/author_brickell.py` and `tools/add_game_physics.py`. The latter validates the foot node names and emits `game/foot_bindings.hpp`; mesh additions must never be handled by manually incrementing bone indices. The smoke test checks this source-to-import contract.

After importing Tyler, run `blender --background --python-exit-code 1 --python tools/character/fit_driver_grip.py -- assets/character/protagonist/character.vrig` to fit the ride clip's wrists and fingers to the compact's steering wheel. The fit uses the rim geometry after the compact import and the carrier anchor from `game/game.cpp`. Recheck those dimensions if the compact or driver seat moves. Run `python tools/bake_cockpit_surfaces.py` with NumPy and Pillow after refreshing the skin atlas to regenerate its detail normal and the compact's cabin grain.

The grip fitter uses the wheel's elliptical centerline and tube radius to
position the finger joints. The thumb pad is pinned closer to the index finger,
and the elbow moves toward the hand's forward axis to reduce wrist bend. The
fitter keeps the straight and full-turn clip indices stable and appends a
halfway sample for each steering direction. The game blends neighboring
samples as the wheel turns.

## Supplied FaceBuilder head

`sources/head/head.obj` is the unchanged user export. The body authoring step fits this head with a documented 64 mm test interpupillary distance, attaches its neck/head weights, retains its UVs, replaces the isolated eye patch with independent ocular surfaces, and builds the groom on its actual scalp. `integrate_facebuilder.py` consumes the checked-in head atlas, so normal rebuilds do not need the reference photographs.

To rebake from the original references, set `CRASHOUT_REFERENCE_ROOT` to the folder containing the supplied frontal and side images, then run `inspect_facebuilder.py`, `texture_facebuilder.py`, and `bake_face_detail.py` with Blender. They write to `CRASHOUT_AUTHORING_ROOT/work/facebuilder-character`. Inspect all views and copy the approved maps/metadata into `sources/head` before rebuilding the actor. The photo projections retain lighting and are an initial texture study. Keep original photographs external to the repository.

`prepare_brickell_assets.py` requires Pillow and the downloaded source assets. It preserves the authored CRASHOUT shader. Reimport the GLB, derive bindings from names, regenerate the World/foot header, then run normal consumer acceptance and native character review. `V` opens a close front inspection view, and Q/R can rotate it to inspect the profile.

## October 30 modular revision

The complete `AnatomicalBase` is retained before outfit masks; `export_base.py` produces a separate four-object scene without clothing, groom or accessories. `groom_character.py` uses attachment-local mesh pivots, separate strand brows and stud assemblies. `secondary_metadata.py` must run after rig import; it derives names/COM-to-bone transforms and collar proxies. `secondary_physics.py` authors persistent guide bodies, the closed 12-section necklace and generated `secondary_bindings.hpp`. Do not animate rendered secondary poses in an external pose database.

Run `bake_outfit.py` after `animate_export.py`, then normalize/import the final GLB. This bakes garment color in its actual UV layout and avoids quantizing thin trim to vertex rows. Regenerate foot/secondary metadata, prepare materials, author the block, add physical bindings and build. Run `review_fit.py` over the saved animated source. All three actions have fake users so reloading the editable source retains them.

`V` inspects the face, `N` inspects footwear, and Q/R orbit. The supplied raw OBJ and reference images are never edited. Clean-skin masks exclude photographed hair, brow and ear jewelry; this does not establish final skin delighting/likeness quality.

## October 31 visible-asset revision

`texture_eyes.py` authors deterministic unlit ocular maps with Pillow. Run it before `create_actor.py`. `ocular_character.py` builds independent eyeballs with a corneal bulge in the fitted head coordinates; `FaceBuilderEyes` now uses its own UVs/albedo/ORM rather than the portrait atlas. The current opaque approximation has no corneal transmission/refraction, gaze or eyelid animation. The aperture is fitted to the supplied head; native front/profile review is required.

The groom distributes 900 overlapping locks with 16 fibers each, varied swept directions, curved tips, broad root distribution and warmer strand variation. It retains eight World-owned inertial guide groups. It is still opaque strand geometry using the surface material path, without a production hair BSDF or fine strand contacts. The tee is conformed toward the anatomical base before compression folds are authored, keeping an authored clearance instead of retaining the loose source garment's bulk. `tee-fit.json` records this shape operation; it is not runtime cloth validation.

`necklace_character.py` fits the entire rest loop to the nearest garment/head surface, allowing for link radius. The chest contact proxy is derived from the fitted tee. `garment_occlusion.py` closes a temporary garment volume for masking covered skin while explicitly protecting bare skin beyond sleeve openings. The complete `AnatomicalBase` remains unmasked. After baking, run `review_surfaces.py` to check weighted vertices, independent eye UVs and outward ocular normals. This integrity report is not visual acceptance.
