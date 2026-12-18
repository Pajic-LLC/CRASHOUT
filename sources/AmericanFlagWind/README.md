# American flag: wind cloth

A flag-only asset for CRASHOUT and VICE. Its hoist is fixed; broad gusts travel toward the fly and break into smaller folds. This is a repeating, authored, 24-second wind animation, not a live weather simulation. The 50 five-point stars and 13 stripes are cut into the fabric geometry, so the reverse face mirrors naturally and nothing floats off the cloth. The longest triangle edge is 4.28 cm on a 2.12 m fly.

**State:** Staged for authoring, not enabled in the packaged Brickell.app. Nothing in the source map, shipped map, original pole, radio, or station files was edited. Copying in a static mesh won't implement the motion.

### Asset files
- `flag-cloth.blend`: isolated reusable Blender collection. It has just the new cloth and armature, no map, pole or base. Press Play in this file to scrub the animation.
- `flag.gltf`: neutral portable rig, in metres. X runs out from the hoist, Y is up. The two rendered cloth surfaces are 2 mm apart.
- `vice/`: pre-imported VICE mesh and rig, plus a tested rough nonmetallic cloth material. The vertex colors carry the artwork. The renderer must bind the material to the rig-part mesh; the vertex-color-only fallback does not shade the folds. The stock VICE PBR shader is referenced, not vendored.
- `authoring/`: reproducible geometry and Blender-collection generators, and the optional swap hook.

### Opt in / undo in Blender
With an **already open authoring file** and the original foreground flag prop selected, run:
```python
import sys, pathlib, importlib, bpy
kit = pathlib.Path("/absolute/path/to/sources/AmericanFlagWind")
sys.path.insert(0, str(kit / "authoring"))
import attach_flag
attach_flag.attach(bpy.context.active_object, kit / "flag-cloth.blend")
```
The hook checks the exact mesh, topology, vertex positions and materials. It masks only the old three cloth slots and aligns the new cloth to the original upper and lower pole attachment. Pole and base remain the original geometry. No file is saved by the hook. To undo even after saving and reopening, call `attach_flag.detach(original_flag_object)`; the original mesh is never destroyed.

### Native VICE integration
`vice/bindings.fragment` is a prop binding example, **not** a map. Its animation component plays clip 0 (`wind`) on a loop at normal speed. Place its root at the native counterpart of the hoist found by the Blender hook, preserving the original parent transform. Keep the existing base and pole. Register the mesh, rig, material and three texture sources under project-relative paths; reuse VICE's stock `assets/shaders/vice_gpu_pbr_surface.hlsl`. Texture and material descriptors assume the `textures/` and `shaders/` roots shown. The source texture names are isolated under `pajic_flag/`.

The Brickell exporter batches static triangles by optical material and area. On a future game build, **exclude only the three original fabric slots from that static pass and bind the separate animated rig**. Do not flatten the rig back into the environment, replace a shared batch, or render both copies. This kit deliberately does not modify the full exporter, map or app.

### Reproduce
1. `blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python authoring/build_flag.py -- /tmp/new-flag`
2. `blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python authoring/build_blend_asset.py -- /tmp/new-flag`
3. `vice rig import /tmp/new-flag/flag.gltf /tmp/new-flag/new-rig f4000000-0000-4000-8000-000000000213 f2000000-0000-4000-8000-000000000213`. This produces unlit binding hints; preserve the material binding shown in this kit.

Design proportions follow [Executive Order 10834, 1959](https://www.govinfo.gov/content/pkg/FR-1959-08-25/pdf/FR-1959-08-25.pdf#page=1). All model geometry, animation and colors in this kit are procedural, with no third-party art dependencies.


### Verified
Stock VICE imported and cooked the final asset. A separate neutral Mac Metal render showed the front and reverse in motion with the matte shader. All 170 measured hoist vertices stayed fixed and the sampled 24-second loop returned exactly to the first pose. The non-destructive swap and exact pole/base rollback were tested against the named mesh from the final Blender source, not a map build.
