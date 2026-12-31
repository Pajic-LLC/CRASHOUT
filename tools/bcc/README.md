# Brickell City Centre • v34 integration

This pipeline restores the archived [v34 exterior](../../sources/brickell-exterior-review/README.md). Its SHA-256 is b2ba795ae1ca63d12c3e6b35e3d9f8639f434fe30c321dc834f6b33447210f45. No earlier playable district or geometry bundle enters the model. The build stages a separate project using game code, the fitted actor, NPCs, vehicle and audio. See [data and use restrictions](credits.md). This is a development build.

## West Block and surroundings

Apple occupies one connected space in Unit 221. Enter from the Level 2 gallery. The S Miami Avenue display shares that sales floor. The two lower avenue runs share one lululemon threshold. The October 2026 road panoramas show this tenant in place of the Lucid showroom visible in the supplied phone images. Fixture locations and the interior extent are inferred. The outer buildings include Frame Art and the west section of Mary Brickell Village. Their polygon and height records come from OpenStreetMap. Openings, signs and landscaping are interpretations. See credits.md for references.

Five paired escalator banks share one authored table in escalators.py. Each lane animates one bank of grooved treads while Jolt uses fixed tread supports. Stand still inside a lane to ride. The landing transition, handrail and collision surface are simplified. The private M3 importer separates the four rolling groups from their calipers after checking the glazed donor. The driver view uses the published mesh pose API. Wheel phase follows chassis speed at contact and the interior steering wheel is fixed.

## Rebuild on macOS

Use Blender 4.5.2, Git LFS for project content, Python 3.11 with numpy, Pillow, scipy and shapely, and the Apple Metal VICE toolchain. Use the VICE revision recorded in vice.lock.json. CRASHOUT is unreleased, so the lock tracks published VICE main 1e5efc9f912114908a05e6e2097909ce6eb2c6a7 by exact SHA and is bumped promptly as main moves. The scan step downloads eighteen texture sets and checks the files against the Poly Haven API. Use the macOS Supplemental fonts to regenerate the same sign outlines. Set absolute paths in BLENDER, VICE, VICE_BUILD, VICE_DXC, VICE_METAL_SHADER_CONVERTER, TYLER and M3. TYLER points to the separate fitted Tyler.blend with packed body maps, and M3 points to the private original GLB validated by m3_preview.py.

```sh
cmake -S "$VICE" -B "$VICE_BUILD" -G Ninja -DCMAKE_BUILD_TYPE=Release -DVICE_BUILD_LAB=OFF -DVICE_BUILD_EDITOR=OFF -DVICE_BUILD_TESTS=OFF -DVICE_BUILD_TOOLS=ON -DVICE_BUILD_PLAYER=ON -DVICE_ENABLE_JOLT_RIGID_BODY=ON -DVICE_DXC_EXECUTABLE="$VICE_DXC"
cmake --build "$VICE_BUILD" --target vice_cli vice_player vice_render_reference
tools/bcc/build.sh "$PWD/_build-bcc"
python tools/native_cadence.py "$PWD/_build-bcc/Brickell.app/Contents/MacOS/Launch" "$PWD/_build-bcc/native" --profile standard --samples 48
```

## Plan control

The included survey.json is a fixed ODbL extract. To refresh it, download the bounding box in its source field as map.osm and run `python tools/bcc/survey.py map.osm new.json`. Review the result before replacing the snapshot. The local tangent approximation uses 100260 metres per degree longitude and 110790 metres per degree latitude. Seven bounding-box centres register the map by rotation and translation with no rescaling. The surrounding 46 buildings retain the extracted exterior rings and their way IDs. Their facade systems and some elevations are inferred. Mapped level counts and building-use tags inform the curtain walls. Where these are missing the generator estimates spacing by height. The canopy, circular deck pool and garage screens at 500 Brickell reference the [architect's description](https://arquitectonica.com/architecture/project/500-brickell/). The horizontal mullions of Brickell World Plaza follow [exterior photographs](https://www.iesve.com/case_studies/pdf/ies-case-study-600-brickell.pdf).

A pool of eight residential rooms, four office and lounge programs and sixteen shop backgrounds supplies parallax views. Closed display windows and the surrounding towers share backgrounds. Open rooms have physical rear walls. The 115 display segments have a further layer of physical displays, returns, handles and glazing. The game uses the packed-source meshes and its own material bindings. The archive step embeds the 28 panoramas and 18 reflection captures in the Blender Image Editor along with coordinate records and the data checks in the Text Editor. The Blender viewport does not reproduce VICE parallax, reflection probe blending, game characters or lighting. Nine local day probes and nine night probes provide approximate reflections.

In Blender, enable the collection starting with Plan controls to see way outlines. The section test intersects visible shell edges at the heights in Footprints.csv and compares the convex hull of each section with the corresponding mapped convex hull. The overlap column is intersection area divided by union area. The Hausdorff column measures the largest nearest-distance difference between the two hulls. This check ignores recesses and wings inside the envelope. It includes the new avenue display assemblies and selected facade trim, excludes the separately batched landscaping, furniture and roof accessories, and uses the same local registration as the model. It cannot establish survey accuracy.

## Visual references and limitations

The supplied render set, especially 4733532 and 4733533, informs the roof terraces and tower details. The avenue and Seventh Street captures inform trusses, storefronts and planting. The [four floor plans](https://www.simon.com/mall/brickell-city-centre/map/), [tenant list](https://www.simon.com/mall/brickell-city-centre/stores/print) and two September 2019 interior observations on [level one](https://www.google.com/maps/@?api=1&map_action=pano&pano=RKrgAj8uEjv0QnPO1pMGvw) and [level two](https://www.google.com/maps/@?api=1&map_action=pano&pano=RF17EEhN3StmbgnA7vRzig&heading=319&pitch=6) inform the public spaces. Reference dates differ. Tenant bays, levels, gallery spans, canopy folds, signage, furnishings and plants remain interpretive. The game has a bounded street area with simplified collision. Escalator steps are static. Twenty shallow frontages and tower parallax rooms remain inaccessible. Unmodelled portions of the surrounding city remain open.

The arrival, arcade, plaza, promenade, dinner and stairs captures use the player camera. The storefront inspection views use a fixed camera in the gameplay renderer. Input files use 120 Hz simulation ticks. Use the separate native trace for performance.

The audit script reopens the model and compares the actual contextual roof triangles with the map polygons, preserving their concave edges. It also fails if a discarded v34 study object is included. The route validation checks the final camera positions of the player-controlled gallery run and stair climb, output dimensions, profile continuity and the change of sky between the two presets. Testing these routes leaves other passages and transitions unverified.


## Retail controls

The order in retail.py is a working interpretation of the four level maps. The compiler records the visible ends of each display run in tenants.json. Corner returns, anchors spanning several floors and exterior faces count as separate fronts. Open frontages use walk-in volumes. Partial returns remain shallow where the next unit occupies the corner. Two upper windows use interior access. Their designs and proportions are interpreted. No shop depth, individual threshold, fire exit or circulation width is survey verified. The checks in fronts.py validate the geometry for overlaps beyond the jamb, six known anchor assignments and actual inclusion of every room program and scanned surface in the export.

Dates and directories disagree in places. The interactive map takes priority over the printable list for placements like Express and Sandro. The [retailer listing for lululemon](https://shop.lululemon.com/stores/us/miami/miami-worldcenter) supports the west ground floor location at 129A. The printed list assigns Zadig & Voltaire to unit 113. Street View informed soffit slats, flooring, joint lines, rails, cladding and display styles. Quinto, Valentino and the coffee frontage are visual reference choices from different dates. Some small shops, kiosks, upper floor returns, back of house spaces and the garage are absent. The exterior window distribution outside the named runs is an approximation.


## Avenue setback check

The display glazing on both sides of South Miami Avenue follows the two nearest OpenStreetMap podium edges. The legacy sealed display backing is recessed into the podiums at the retail floors, with the upper building line retained. Avenue.csv reports maximum vertex distance from the eight display planes to their respective mapped boundaries. The Blender pass reopens and reads actual vertical glass faces. Recessed entrances, sign letters, metal surrounds, canopy projections and landscaping are outside that specific comparison. This is an internal construction check against the same map used for placement. It cannot validate the true position of a shop entrance.


## Eighth Street and materials

At SLS Lux the north wall of the v34 podium is replaced below 2.45 m. The existing end vertices set the frontage orientation. The [leasing memorandum](https://images1.showcase.com/d2/HGxxJ-flp6Lt8Dkrt9eL527VoXq821oHVW0wBiJ8FZI/document.pdf#page=13) identifies the west lounge, north outdoor dining for 45, central sushi counter and dining room, east entrance, green room and back of house. Text descriptions of the plan and restaurant imagery informed the fit-out. The new 36 m dining frontage, internal proportions, furniture placement and light fixtures are an interpretation. The dining room has a local reflection capture in each lighting preset. The player can pass between the two sides of the glass at the east end. The service wing, sculpture, loading dock, DJ booth and full seating arrangement remain unresolved. This restaurant sits outside the centre's 114 display count.

The scene uses normalized local probe fallback in indexed PBR and the V3 coat and skin options described in [VICE](https://github.com/Pajic-LLC/VICE/blob/0e784ba3bd36a8c23b1b5dab75f37ba8306a2618/docs/brickell-lighting.md). The global HDR and Cycles captures share the day sky and sun direction. A separate 2048 × 1024 pano near the car covers the arrival. The captures are static and the V3 draw path selects them at object level. Reflected images and moving lights remain approximate. Synthetic sky colours are artistic estimates. The sun and sky are separate emitters. The BMW windows still use opaque tint. The build removes the inherited bumper point light in both presets without substituting a headlight beam. The fitted character retains the source body, skeleton and animations. Skin diffusion is analytic, and large stretched faces are culled in the fitted hair.

Asphalt normal-map slopes supply a two-scale curvature estimate. The worn marking material shares its UV scale and recesses with the scan. The road is level with the collision surface to within half a millimetre on the generated strips. The paint rises roughly 2.5 mm above the road. This does not account for every existing kerb and surface seam. A low fixed camera named paving checks the street in game.


## East garden pass

The public court at level two uses the Zara end elevation, timber inset, angled planters, clustered palms and café above the far end visible in the [atrium photograph](https://www.miamiandbeaches.com/getmedia/b3d2dbb4-f417-4fda-a806-6b0708ac8336/Brickell_City_Centre_people_1440x900.jpg). The count, dimensions and placement of the islands are estimated. The shop directory changes over time. See credits.md for reference dates and construction sources.

The garden.py module supplies the physical environment using the shared metre coordinates in concourse.py. The staging step places the collision decks and rotated planter boxes from those coordinates. The reload check casts two rows of rays at the finished walk and tests the sightlines to the Zara and café entrances. The garden, palms and ribbon cameras in check.py are fixed inspection views.

The game includes on-foot follow, gamepad polling, driving dynamics and cockpit mode. The separate local preview adds a radio catalog, HUD, wind flag and a V27 vehicle player. The source build includes the six-pane follower. With that follower the staging step checks the source mesh and each split pane against the local extraction fingerprints and builds the initial pose from the car transform. This path requires the engine's colored-glass shader.

## Eighth Street and gallery checks

The roof triangles of the v34 office set the exposed edges for the 830 screen. Its individual hinged panels are in a static pose. At grade, the office lobby replaces two bands of simulated shop windows. The lobby check traces each of the former window rows through the glass to the back wall. The 830 section measurement includes the new glazing and jambs. The upper garden café has a side counter, four tables and a rear return.

Garden plants and the trees at the front of the Centre use the indexed material path. Other street tree crowns use the thin foliage shader to reduce ray geometry. The two placements are separate batches in export.py.

For a game staged with the on-foot follow controller, the route recorder makes a turn after lateral movement at the west escalator and walks farther east before heading north. Its promenade readbacks are taken every 100 simulation steps. The validator checks elapsed world time and the final camera location for both controller versions.

### Eighth Street and retail cutaways

The bundled survey includes the three Eighth Street retail footprints. The slab vertex test checks all three against their recorded rings.

## Shop access

All 115 frontage segments now have modeled interiors. The last 20 segments include 17 direct openings, two upper display windows reached from inside, and one additional ground-floor window served by the adjacent lululemon entrance. At level two, the avenue side of Apple connects through the West S room and EAST has an interior passage next to Sephora. The location of Quinto is indicated by lift signage. The restaurant on floor five is outside the model. The 6.65 m full-depth leg is a gameplay estimate. The shop count and the frontage count differ. Floor plans, doors and merchandise are approximate. Check the door and fixture coordinates in tenants.json against the geometry when changing a bay. The plates, fixed side lights, sliding leaves, partitions, counters and collision strips use local coordinates from the same frontage. Small furniture and displays do not all have independent collision.

The archive verifier casts nine rays per entrance. For the last 20 it checks from 1.44 m outside to 4.9 m inside. The collider test checks the same threshold against every retail shell. The geometry test covers the opening. It does not prove a continuous playable route to every level. The shop fixtures use real geometry, including folded and hanging garments, service counters, shelving and illuminated cases. Some assets are still shared between stores.

## Character playback

Rebuild the fitted actor through actor.py. A stale rig can share the correct skeleton and still contain older motion. Check that the clips in the shipped role use idle, walk, ride, jog and sprint in order. Their durations are 2.5, 0.94, 2.5, 0.70 and 0.60 seconds. The game uses ground-relative horizontal speed and scales blends to match the authored travel. The private BMW V27 preview player and local radio files are separate development inputs.

### Static collision and route checks

The doors, walls, floor slabs and display counters are batched by level into four collision-only meshes. Site obstructions and escalator supports use another 17 static meshes grouped by horizontal position. These meshes are independent of the visible material groups. Run the following from the project root with the normal BCC Python environment.

```sh
python tools/bcc/test_shop_access.py
python tools/bcc/check_gait.py "$BUILD/tyler/tyler.vrig"
python tools/bcc/check.py "$BUILD/build.json" "$CAPTURE" "$BUILD/check" gait enter luluwalk henrywalk bags tumiinside jacobs
python tools/bcc/tour.py "$BUILD/build.json" "$CAPTURE" "$BUILD/check" "$BUILD/tenants.json"
```

The entry tape uses the on-foot follow controller and starts from the Eighth Street spawn. With that controller and the matching player, run `python tools/bcc/verify_entry.py "$BUILD/check" "$BUILD/tenants.json"`. It checks all 35 input-driven follow-camera samples are present and verifies the street approach and the final location behind the TUMI threshold. Use separate routes when testing legacy controllers with different yaw behavior.

The gait tape records 32 samples ten ticks apart on the 120 Hz simulation clock. Use the packaged runtime trace for wall cadence. A replay shown at twelve samples per second represents simulation time.


The additional luluwalk tape runs from the same spawn between the planters to lululemon on South Miami Avenue. The henrywalk tape turns east into The Henry. Add luluwalk or henrywalk as the third argument of verify_entry.py to check the corresponding turn and doorway. These routes require the matching gameplay controller. The tour uses VICE_REFERENCE_CAMERA_LIST to inspect each of the twenty rooms and seven approaches. Each view uses seven fixed-camera frames with a check against the recorded position on the final frame. No Google image content is used for textures. Installed merchandise, colors, wall treatments and artwork are original interpretations. Rebuild the probes for a lighting comparison. The local preview reuses the previous eighteen captures.

## Retail finish and GPU validation

The shop basis uses metres and reverses handedness. The loft builder in merchandise.py reverses the side winding and marks only the curved strips for normal interpolation. Cut edges and end caps stay flat. Keep display geometry inside its reserved shelf or window. Run the door audit and the input tapes again after moving fixtures. Scan dimensions and tint transfer are in finish.py. Vertical oak and deck faces use the same dominant-axis projection as stone so that their grain has two texture coordinates.

The Cole Haan and REISS displays use the dated [sources](credits.md). Shoe styles, apparel grouping, individual products and the NIKE wall arrangement are interpretations. Shared stock and fixtures remain. No new footprint measurements were taken. The reflection captures predate the new stock.

Use the standard profile at 1920 × 1080 for comparisons. The engine pin enables early depth and stencil tests for the GPU PBR fragment shader. For a control, rebuild the same inputs after restoring only vice_gpu_pbr_surface.hlsl from 0521c3da5 in a disposable VICE checkout. Keep the project, player, day preset, camera sequence, resolution and hold count fixed. Check both completion intervals and GPU timestamps. Image readbacks use a separate run.

```sh
python tools/bcc/tour.py "$BUILD/build.json" "$VICE_BUILD/tools/render_reference/vice_render_reference" "$BUILD/products" "$BUILD/tenants.json" pair cole footwear lasting forms reiss bag jacobs tumi nike
```

The packaged launcher and both gameplay capture scripts request `VICE_GAMEPLAY_RESIDENCY=dense`. This raises the geometry and texture limits to 1 GiB and 3 GiB respectively. The renderer allocates for the active resources. The standard shader, screen size and ray settings stay the same. In the local V27 preview, the older limits silently omitted walls, display bases and signs. Its 358 geometry and 67 texture resources increased to 418 and 104 in the new capture.

Use `python tools/bcc/residency.py "$BUILD/build.json" "$BUILD/products/tour.csv"` to audit a saved trace while the staged source world is available. The check compares each frame with distinct render mesh and material texture references in the staged world. It catches resource count shortfalls. Extra vehicle or character resources can mask individual omissions, so visually inspect the walls, ceiling, counter bases and signs in the beauty view as well.

## Verify the West Block route

Use the player camera with the standard 1080p profile. The route starts on the avenue, releases the controls in the ascending lane, crosses the gallery and enters Apple. The verifier checks the camera trace, including a twenty-second interval without movement input. The tour is a separate inspection using fixed views.

```sh
python tools/bcc/check.py "$BUILD/build.json" "$CAPTURE" "$BUILD/walks" ride
python tools/bcc/verify_ride.py "$BUILD/walks" "$BUILD/tenants.json"
python tools/bcc/tour.py "$BUILD/build.json" "$CAPTURE" "$BUILD/views" "$BUILD/tenants.json" front corner return northwindow approach sidewalk apple hall station gallery forum mary
```


## Avenue camera comparison

Use the three October 2026 panoramas in credits.md for the street facade. The earlier Lucid images are useful for the upper window and corner. They disagree on the lower storefront. The interactive map helps locate the tenant in the West Block but does not specify the facade design. The model splits the upper frontage between the paneled corner and the north picture window at local Y 11.94 m. Its first visible glass vertex is checked in avenue.py. The lightbox, beam profiles, flag folds, cladding pattern and store depth are inferred.

The front, corner, return and northwindow captures in tour.py start at street camera positions transformed to scene metres. Camera heights, FOV and aim are approximate. Signs, image dates and spatial reference links are recorded for manual inspection. Do not treat a footprint test or a reachable threshold as verification of the elevation.
