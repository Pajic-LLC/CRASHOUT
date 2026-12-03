Original CRASHOUT content is proprietary to Pajic LLC. First Block meshes and layout are procedural CRASHOUT prototypes. character/character.vrig and character/node_11.vmesh derive from Pajic-LLC/VICE examples/skinning-playground at eea1edb6a580815af6646713780c1e35f27483ee; IDs are reassigned. These are temporary studio-owned placeholders, not final character art. The third-party source assets below are under CC0.

The fronds, trunk rings and roof tiles are original procedural meshes
reproducible with `python3 tools/generate_art.py`. Architectural layout and
sun orientation are authored in first_block.vworld.

The sunset preset uses the 2K CC0 [Qwantani Sunrise (Pure Sky)](https://polyhaven.com/a/qwantani_sunrise_puresky)
HDR panorama by Greg Zaal and Jarod Guest. The preset places its low sun along
the street and cooks a separate sky-lighting map with the solar disc removed.

The arcade paving uses the 2K CC0 [Concrete Tiles 02](https://polyhaven.com/a/concrete_tiles_02)
material by Charlotte Baglioni. The Diffuse, Normal (GL), and ARM PNGs are
converted to RGB P6 PPM for the VICE texture cooker. The ARM channels carry
ambient occlusion, roughness, and metallicity. CRASHOUT authors the 1.8 m UV
repeat, the drain geometry, and the rain response.

The curbside concrete uses 2K CC0 [Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01)
by Rob Tuytel with 2 m repeats. The diffuse grade reduces warm saturation
and the roughness grade gives the walk a matte finish. The precast planter
shells use 2K CC0 [Concrete Wall 009](https://polyhaven.com/a/concrete_wall_009)
by Charlotte Baglioni with 1.8 m repeats. The three scan maps for each
material are converted to RGB P6 PPM. The planter rim, footing, soil,
and mulch are authored by CRASHOUT in `tools/compact-import/planter.mjs`.

The following source models are by [tevy](https://tevy.dev/) under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The original
GLBs are kept in `sources/vehicles` and `sources/street`.

- [Five-Door Hatchback](https://tevy.dev/models/hatchback), v1 LOD0. CRASHOUT
  repaints and fits it to the existing chassis and separates the breakaway
  bumper and steering wheel. The windows use the engine’s alpha-blended
  material and follow the chassis through a rigid presentation rig.
- [Storefront Base Module](https://tevy.dev/models/storefront-module), v2 LOD0,
  retained as a source reference. The current block uses the authored corner.
- [Concrete Planter](https://tevy.dev/models/concrete-planter), v1 LOD0,
  kept as the footprint reference for the authored shells.
- [City Street Lamp](https://tevy.dev/models/city-street-lamp), v1 LOD0.
- [Traffic Cone](https://tevy.dev/models/traffic-cone), v1 LOD0.
- [Traffic Signal Mast Arm](https://tevy.dev/models/traffic-signal-mast), v1 LOD0.
- [Apartment Block](https://tevy.dev/models/apartment-block), v2 LOD0 in the
  north sightline and v2 LOD2 in the southern background. The skyline also uses
  [Corner Shop Block](https://tevy.dev/models/corner-shop-block), v2 LOD0, and
  [Office Tower](https://tevy.dev/models/office-tower), v2 LOD1.
- [Office Facade Module](https://tevy.dev/models/facade-office-module), v1 LOD1.
- Tideway Market uses [Grocery Shelf Run](https://tevy.dev/models/grocery-shelf-run)
  and [Produce Display](https://tevy.dev/models/produce-display), both v2 LOD1.
- Luna Floral uses [Potted Houseplant](https://tevy.dev/models/potted-houseplant),
  v1 LOD1. Mora Repair uses [Tool Chest and Bench](https://tevy.dev/models/tool-chest-bench)
  and [Laptop](https://tevy.dev/models/laptop), both v1 LOD1.
- The street contact uses [Casual Walker](https://tevy.dev/models/casual-walker),
  v1 LOD1 with its idle animation and separate VICE material maps.
- The two parked cars use [Mid-Size SUV](https://tevy.dev/models/suv), v1 LOD0,
  and [Family Sedan](https://tevy.dev/models/family-sedan), v1 LOD1.
- Café Palma uses the [Coffee Bar Counter](https://tevy.dev/models/coffee-bar-counter),
  [Espresso Machine](https://tevy.dev/models/espresso-machine),
  [Pastry Display Case](https://tevy.dev/models/pastry-display-case),
  [Bentwood Cafe Chair](https://tevy.dev/models/bentwood-cafe-chair),
  [Dome Pendant Lamp](https://tevy.dev/models/dome-pendant-lamp), and
  [Espresso Cup](https://tevy.dev/models/espresso-cup), all pinned to v1 LOD0.
  The source GLBs are in `sources/cafe`. The fixture import packs their material maps.

To regenerate the VICE meshes and packed textures, run these commands from the
repository root.

```sh
npm ci --prefix tools/compact-import
node tools/compact-import/import.mjs
node tools/compact-import/street.mjs
node tools/compact-import/contact.mjs /absolute/path/to/vice
python3 tools/bake_first_block_corner.py
python3 tools/generate_art.py --palms
node tools/compact-import/corner.mjs
node tools/compact-import/cafe.mjs
python3 tools/bake_palma_room.py
node tools/compact-import/palma-room.mjs
```

The corner bake uses NumPy, Pillow, and Arial Narrow Bold. Pass `--font` to use
another font file. The storefronts use modeled rooms and fixtures. The original
interior photo atlas is retained in `sources/street/first-block-interiors.png`.
To rebuild the arcade backing around the openings, run
`CRASHOUT_AUTHORING_ROOT="$PWD" python3 tools/author_brickell.py --facade-meshes`.

Café Palma uses Poly Haven's CC0 [White Plaster 02](https://polyhaven.com/a/white_plaster_02),
[Terrazzo Tiles](https://polyhaven.com/a/terrazzo_tiles),
[Smoked Walnut Veneer](https://polyhaven.com/a/smoked_walnut_veneer), and
[Long White Tiles](https://polyhaven.com/a/long_white_tiles). The sidewalk uses
[Concrete Pavement](https://polyhaven.com/a/concrete_pavement). The original 2K maps
are in `sources/cafe/materials`. The room bake cooks them at 1K for VICE's texture
inputs. It also builds a local HDR probe from the dimensions of the room and
the existing outdoor panorama. The probe models the open side of the room and
an approximate bounce from the walls, floor, and ceiling.

The carriageway and market reflection probes use First Block's native linear
HDR scene captures. Each set contains six 90-degree views from the authored
probe origin and includes static geometry and daylight. The moving hatchback
and player are excluded from the capture. Run
`python3 tools/bake_street_reflections.py <captures>` to stitch the Radiance
panoramas and update the probe volumes from the `carriageway` and `market`
capture sets. Each set contains `forward`, `back`, `west`, `east`, `up`, and
`down` captures with the `.r16f` extension.

The hatchback importer fits modeled projector bowls, light guides, a badge and
grille louvers to the original front assembly. `front-details.mjs` projects the
new faces onto the source fascia in chassis coordinates. The generated compact
shader uses the fitted wheel dimensions to place circumferential and angled
tread grooves and raised sidewall bands on the original tire mesh.

The street importer separates the parked sedan and SUV into opaque bodywork,
clearcoated paint and transmissive meshes for window glass and the sedan's lamp
lenses. The cars retain the source seats, steering wheels, trim and wipers. Parked lamps are
unpowered. Rebuild the meshes with `node tools/compact-import/street.mjs`.
The street shader is authored directly in `assets/shaders/street-surfaces.hlsl`.

The eight sidewalk palms are original meshes based on the green crownshaft and
pinnate fronds of the [South Florida royal palm](https://ask.ifas.ufl.edu/publication/st574)
and the folded, deeply divided fans of the [cabbage palm](https://ask.ifas.ufl.edu/publication/FR357).
Both are authored as young streetscape specimens. Run
`python3 tools/generate_art.py --palms` to rebuild the geometry and place the
two crown types and their visible trunks.

The overcast preview uses the unmodified 2K Radiance source of Poly Haven's CC0
[Overcast Soil (Pure Sky)](https://polyhaven.com/a/overcast_soil_puresky), by
Sergej Majboroda with sky edits by Jarod Guest. The HDR file has MD5
`877caf0680d7269037995f6567a67103`. CRASHOUT authors the HDR intensity, rotation,
and residual directional light in the overcast preset.

The after-rain carriageway probe was captured from the native overcast scene at
`(0, 1.35, 3.8)` in world metres. The moving hatchback and characters were
hidden for the capture. The six 90-degree linear HDR faces were stitched at
1024 × 512 with `tools/bake_street_reflections.py --overcast-carriageway`.
The probe is an original render of the First Block environment.

The south crossing, sidewalk slabs, cast grates, utility cuts and tactile tiles
are original geometry laid out against the First Block world. The details draw
on the curb, gutter and detectable-warning placement in the City of Miami's
[Brickell Avenue roadway improvement plans](https://archive.miamigov.com/miamicapital/docs/ProjectPages/ProcurementOpportunities/ITB_Brickell_Avenue_Roadway_Improvements/Section1_CPW_100%25Approved.pdf#page=11).
Run `python3 tools/author_brickell.py --street-infrastructure` to regenerate the
sidewalk and street fixtures. The storefront importer owns the inner arcade
paving.

The night preset uses the unmodified 2K Radiance sky from Greg Zaal and Jarod
Guest. Its MD5 is `a2ef5b92f49f77b5bad15add5dad4feb`. The street light positions
are fitted below the original lantern lenses. Two café lights and a market
ceiling light illuminate their respective interiors.
[Qwantani Night (Pure Sky), CC0](https://polyhaven.com/a/qwantani_night_puresky)
