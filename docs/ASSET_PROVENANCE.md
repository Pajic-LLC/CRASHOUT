# Asset provenance

The protagonist is an early reference-inspired test actor, not a final likeness. The supplied portrait and full-body reference remain local and is not redistributed here. No ancestry was inferred from it. The body uses a neutral MakeHuman base. The current head is the user-authored FaceBuilder mesh supplied on 2026-10-30; its original geometry and UV layout are retained in `sources/head/head.obj`. The head is not a CC0 MakeHuman asset.

## CC0 source assets

- MakeHuman Community core mesh, rig weights, targets, eyes, skin and clothing base: https://www.makehumancommunity.org/about/license.html and https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html. Core graphics are CC0. The core asset archive SHA-256 is recorded in `third-party-assets.json`.
- MPFB authoring software revision `6ff1eb358f6c1959ced77e79e6dd2406d9a71f49`: https://github.com/makehumancommunity/mpfb2. MPFB is an external Blender authoring dependency; its GPL code is not included in the game or engine. The legacy skin file name is an upstream asset name, not a classification of the reference subject.
- Asphalt 02: https://polyhaven.com/a/asphalt_02
- Concrete Layers 02: https://polyhaven.com/a/concrete_layers_02
- Sunflowers Pure Sky: https://polyhaven.com/a/sunflowers_puresky
- Poly Haven asset license: https://polyhaven.com/license (CC0).

Downloaded texture/HDR source hashes are recorded in `third-party-assets.json`. Color and normal maps were resized and converted to the engine's PPM input format. Roughness was packed into the ORM green channel, with full material AO and zero metalness. The skin and eye maps were converted from the core asset pack.

## Game-authored derivatives

The short summer outfit, slide and white crew sock geometry, gold chain, ear studs, hair clumps, three baked rig clips, compact and its separate bumper, fictional financial-district geometry, tiled UVs and scene layout were authored for this test. The actor's body, rig weights, garment base, eyes, fitted hair cap and skin derive from the CC0 core assets above. The compact is unbranded. No GTA assets are used.

The exported GLB is in `sources/protagonist.glb`; the engine-native rig and independently material-bound parts are in `assets/character/protagonist`. Clothing and much of appearance can be changed at the source/slot level; there is no player-facing customization menu yet.

## User-authored FaceBuilder head

The supplied OBJ and preview MTL are preserved byte-for-byte in `sources/head`. Derived albedo is baked through the head UVs from the supplied frontal and two side photographs. The raw photographs remain external authoring inputs and are not redistributed. Projection coefficients and landmark coordinates are recorded in `sources/head/projection.json`; they are authoring metadata, not runtime state.

The 4K albedo retains source-photo lighting and needs further delighting and seam work. A separate normal map adds subtle procedural skin microstructure; it is not a scan-derived displacement map. The roughness/ORM map is an authored material response. Hair geometry is fitted to the supplied cranium, with rigid bone parenting for the groom and studs. Eyes retain the supplied surface geometry and projected iris detail with a separate glossy material; a full expressive facial/gaze rig is not implemented.

The October 30 revision preserves the complete MakeHuman-based anatomical mesh independently of outfit masks. Hair fibers, eyebrows, studs, linked necklace sections, smooth sock toe envelopes and slide uppers are procedural Blender authoring geometry. Shorts albedo is a native procedural UV bake, not a photo of the reference outfit. The reference files are only identified by hash and remain external. No production likeness, groom or fidelity approval is claimed.
