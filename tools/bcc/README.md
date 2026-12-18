# Brickell City Centre • v34 integration

This pipeline restores the archived [v34 exterior](../../sources/brickell-exterior-review/README.md). Its SHA-256 is b2ba795ae1ca63d12c3e6b35e3d9f8639f434fe30c321dc834f6b33447210f45. No earlier playable district or geometry bundle enters the model. The build stages a separate project using game code, the fitted actor, NPCs, vehicle and audio. See [data and use restrictions](credits.md). This is a development build.

## Rebuild on macOS

Use Blender 4.5.2, Git LFS for project content, Python 3.11 with numpy, Pillow, scipy and shapely, and the Apple Metal VICE toolchain. Use [VICE 7b8294a](https://github.com/Pajic-LLC/VICE/commit/7b8294a9ec5b579e596b79ec00cd19def52df134) for this scene. Other projects retain their production pin. Set absolute paths in BLENDER, VICE, VICE_BUILD, VICE_DXC, VICE_METAL_SHADER_CONVERTER, TYLER and M3. TYLER points to the separate fitted Tyler.blend with packed body maps, and M3 points to the private original GLB validated by m3_preview.py.

```sh
cmake -S "$VICE" -B "$VICE_BUILD" -G Ninja -DCMAKE_BUILD_TYPE=Release -DVICE_BUILD_LAB=OFF -DVICE_BUILD_EDITOR=OFF -DVICE_BUILD_TESTS=OFF -DVICE_BUILD_TOOLS=ON -DVICE_BUILD_PLAYER=ON -DVICE_ENABLE_JOLT_RIGID_BODY=ON -DVICE_DXC_EXECUTABLE="$VICE_DXC"
cmake --build "$VICE_BUILD" --target vice_cli vice_player vice_render_reference
tools/bcc/build.sh "$PWD/_build-bcc"
python tools/native_cadence.py "$PWD/_build-bcc/Brickell.app/Contents/MacOS/Launch" "$PWD/_build-bcc/native" --profile standard --samples 48
```

## Plan control

The included survey.json is a fixed ODbL extract. To refresh it, download the bounding box in its source field as map.osm and run `python tools/bcc/survey.py map.osm new.json`. Review the result before replacing the snapshot. The local tangent approximation uses 100260 metres per degree longitude and 110790 metres per degree latitude. Seven bounding-box centres register the map by rotation and translation with no rescaling. The surrounding 37 buildings retain the extracted exterior rings and their way IDs. Their facade systems and some elevations are inferred. Repeated apartments and shops share four Cycles panoramas. Six local day probes and six night probes provide approximate reflections.

In Blender, enable the collection starting with Plan controls to see way outlines. The section test intersects visible shell edges at the heights in Footprints.csv and compares the convex hull of each section with the corresponding mapped convex hull. The overlap column is intersection area divided by union area. The Hausdorff column measures the largest nearest-distance difference between the two hulls. This check ignores recesses and wings inside the envelope. It includes selected facade trim, excludes the separately batched landscaping, furniture and roof accessories, and uses the same local registration as the model. It cannot establish survey accuracy.

## Visual references and limitations

The supplied render set, especially 4733532 and 4733533, informs the roof terraces and tower details. The avenue and Seventh Street captures inform trusses, storefronts and planting. The [four floor plans](https://www.simon.com/mall/brickell-city-centre/map/), [tenant list](https://www.simon.com/mall/brickell-city-centre/stores/print) and two September 2019 interior observations on [level one](https://www.google.com/maps/@?api=1&map_action=pano&pano=RKrgAj8uEjv0QnPO1pMGvw) and [level two](https://www.google.com/maps/@?api=1&map_action=pano&pano=RF17EEhN3StmbgnA7vRzig&heading=319&pitch=6) inform the public spaces. Reference dates differ. Tenant bays, levels, gallery spans, canopy folds, signage, furnishings and plants remain interpretive. The game has a bounded street area with simplified collision. Escalator steps are static. Shop displays and parallax rooms have no playable interiors. Unmodelled portions of the surrounding city remain open.

The arrival, arcade and stairs captures use the player camera. Other named review views use a fixed camera in the gameplay renderer. Input files use 120 Hz simulation ticks. Use the separate native trace for performance.

The audit script reopens the model and compares the actual contextual roof triangles with the map polygons, preserving their concave edges. It also fails if a discarded v34 study object is included. The route validation checks the final camera positions of the player-controlled gallery run and stair climb, output dimensions, profile continuity and the change of sky between the two presets. Testing these routes leaves other passages and transitions unverified.
