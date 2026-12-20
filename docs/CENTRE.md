# Tyler and Brickell | private M3 preview

This is a local noncommercial evaluation build. The supplied car is [2005 BMW M3 E46 GTR – NFS Most Wanted by Ddiaz Design](https://sketchfab.com/3d-models/2005-bmw-m3-e46-gtr-nfs-most-wanted-2999936a393340c0a389c6bd31961a63). Its GLB declares [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The car adaptation carries those same terms. Changes include scene transform baking, scaling to 4.62 m, atlas packing, opaque tinted windows, roughness adjustments, a separate front assembly and a seated driver. No additional rights to branding or underlying game assets are asserted. Do not ship this car commercially without clearance.

The new map layer uses [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [the complete derived database](https://github.com/leonpajicc/ProjectHialeah/blob/art/brickell-real/brickell/art/centre-plan.json) and [source register and construction notes](https://github.com/leonpajicc/ProjectHialeah/blob/art/brickell-real/brickell/CENTRE.md). County outlines and NOAA return heights are combined with a mapped site plan. The footprint and alignment data have different dates. Detailed architecture, interiors, landscaping, road widths, roof equipment, station details and elevations are approximate. The original playable limits remain.

## Use

WASD moves or drives. Hold right mouse to orbit, C changes distance, V inspects the face, E enters or exits the stationary coupe, Space sprints or brakes. 1 and 2 choose day and night. H changes hair tone, J switches stud finish and K switches shorts color. Material choices apply to this session. Build-time slots independently include hair, studs and a shirt. The fitted shorts remain on. The M3 uses the existing handling and collision proxies. The wheel geometry travels with the chassis. There is no independently spinning or steering wheel rig.

Tyler uses the Review 3 human base and FBHead. Mesh changes cover cheek and jaw contours, nasal projection, upper body, neck, shorts, hair guides and flyaways. The new skeleton cook supplies idle, walk, jog, sprint and coupe poses. Hair is head-bound. The earlier rig's secondary physics and sandals are omitted. The eye region is baked. Gaze, blinking and facial performance remain open. Source renders contain lighting and do not supply measured skin reflectance. Texture transitions at the neck and arms, silhouette aliasing and clothing intersections need further work. The Cycles studio uses a denser groom, microrelief and independent lights.

## Reproduce

Use Python 3.11 with NumPy and Pillow, Blender 4.5, the VICE build pinned in vice.lock.json and the City Centre bundle from ProjectHialeah's art/brickell-real branch. Set SCRATCH to a fresh directory outside the repository. Set REFS to the supplied directory containing 1.png, 2.png, 2b.png, 3.png, h1.png, h2a.png and h2b.png. M3 is the original GLB. HIALEAH points to the ProjectHialeah checkout. The source images and GLB remain external. The import validates the GLB digest before reading its asset-specific layout.

```sh
"$BLENDER" -b --factory-startup sources/Tyler-review3.blend --python-exit-code 1 -P tools/character/centre_tyler.py -- "$REFS" "$SCRATCH/tyler"
"$BLENDER" -b --factory-startup "$SCRATCH/tyler/Tyler.blend" --python-exit-code 1 -P tools/character/centre_studio.py -- "$SCRATCH"
"$BLENDER" -b --factory-startup "$SCRATCH/centre.blend" --python-exit-code 1 -P tools/centre_scene.py -- "$M3" "$SCRATCH"
python tools/test_centre.py "$SCRATCH/tyler" "$SCRATCH/bundle" "$M3"
python tools/build.py --vice "$VICE_CLI" --brickell-bundle "$SCRATCH/bundle" --tyler "$SCRATCH/tyler" --wear hair studs --m3 "$M3" --cache-root "$SCRATCH/cache" > "$SCRATCH/build.json"
python tools/internal_mac.py "$SCRATCH/build.json" "$SCRATCH/Brickell.app" --centre-plan "$HIALEAH/brickell/art/centre-plan.json"
```

Keep Tyler.blend next to Brickell.blend. The latter links the studio actor, allowing wardrobe edits in one place. The Blender street composition positions Tyler near the car to review relative scale. Native gameplay starts on the gallery approach and uses the VICE camera. These are separate review views. The First Block regression remains on its original assets.

## Verification

Run the two input tapes with the same content build using the engine's reference gameplay capture executable. The second route starts a fresh session. Check the native window separately because encoding and reading back frames can change cadence.

```sh
for route in centre-wardrobe drive
do
  python tools/review_live.py --build "$SCRATCH/build.json" --capture "$CAPTURE" --scratch "$SCRATCH/$route" --ffmpeg "$FFMPEG" --output "$SCRATCH/$route.mp4" --route "$route"
done
for profile in standard quarter
do
  python tools/native_cadence.py "$SCRATCH/Brickell.app/Contents/MacOS/Launch" "$SCRATCH/report-$profile" --profile "$profile" --samples 48
done
```
