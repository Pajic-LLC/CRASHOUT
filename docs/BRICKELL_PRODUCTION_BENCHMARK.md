# Brickell production benchmark

**Playable development benchmark. Production approval is open.**

The benchmark is the existing Brickell arcade, East Promenade and Eighth Street in CRASHOUT. It loads through the normal game project with Tyler, the third-person camera, shop entrances, escalators, pedestrians, drivable car, collision, and day/night controls. Build from the [pinned Brickell district art](https://github.com/leonpajicc/ProjectHialeah/commit/0dc0bc85226316885ccd7a1f3613f9d948ae7589) using the VICE commit in `vice.lock.json`. Use the native controls and the recorded gameplay routes in `tools/review_live.py`. The street and lobby use original layouts and signage.

## Technical findings

| Area | Evidence and production implication |
| --- | --- |
| Procedural geometry | VICE cooks dense indexed meshes and the Brickell GLB handoff verifies evaluated triangle counts and placements. The cook can carry imported detail. The visible limit is using generated slabs, repeated windows and proxy furniture as finished content. Keep procedural tools for surveyed massing, reusable assemblies, layout and repetition. Use authored geometry or licensed assets for player-height frontage, fittings, vegetation and vehicles. |
| External assets | Blender's glTF importer preserves the library geometry and normal-mapped materials. The district exporter previously rejected the exact channel split produced by Blender when importing a packed glTF metallic-roughness texture. VICE now recognizes direct scalar images and an RGB split, including Blender's constant multiply for a texture factor. Biscayne uses two checksum-locked CC0 models instanced nine times. The district receipt identifies the original model and triangle count for each placement. |
| Import limits | The static cook uses one UV set per primitive, reconstructs the tangent basis in the pixel shader, and rejects sparse or compressed buffers as well as morphing meshes. Material graphs must translate to explicit channels or bakes. Treat normal-mapped seams, mirrored UVs, multiple UV sets, alpha coverage and texture addresses as import test cases. An authored tangent stream and independent UVs are higher-value next engine changes than another procedural mesh generator. |
| PBR | The indexed opaque path uses linear lighting, sRGB base-color and emissive maps, linear ORM/normal maps, GGX direct specular, split-sum environment specular, then HDR metering and tone mapping. Stage and frame evidence supports those specific paths. The renderer still uses a derivative tangent frame, heuristic ambient specular occlusion and an architectural glass approximation. It lacks a material and lighting parity result across opaque, glass, skin, hair and the Metal and D3D12 backends. |
| Lighting, reflections, shadows and AA | Standard enables the current ray-assisted indirect path, sky-specific local probes, directional and local shadows, and jittered temporal antialiasing with depth and motion rejection. Probes and balanced are useful diagnostics. Earlier frozen gameplay captures on the same Mac measured 46.41 ms median in probes and 85.13 ms in standard at 960×540. Clear and night already showed different artifacts. Night indirect speckle and foliage/transparent edges need moving-camera validation. A postprocessed still can miss all of those issues. |
| Characters | VICE imports weighted vertex skinning and animated TRS clips and can preserve locomotion contact phase through blends. The cgltf rig path rejects morph targets and textured or translucent rig materials and the game binds character materials separately. Tyler's face and wardrobe and the fitted Blender Human Base NPCs are development assets. Projected skin, eye and groom shading, foot contacts, facial animation and differentiated crowd motion remain visible limitations. Use a production rig and captured or hand-authored movement, then validate retargeting, plants, pivots, stairs, seats and facial deformation in the normal controller. |
| World building and build inputs | Keep editable Blender sources, licensed inputs, game-neutral district data and the game-owned World distinct. Approve a cell and its materials from gameplay, then reuse it with stable IDs, shared geometry, repeatable cook and appropriate collision. The current route is concentrated in one region. It cannot validate open-world streaming, pedestrian and traffic flow, or the asset-residency budget across adjacent cells. |

The existing Blender and cgltf tools, VICE cook and runtime remain the production path. A library model enters as glTF, is inspected against the complete source in Blender, and is staged via the same materials and World placements used by the game. In this benchmark the lobby uses six chairs and three tables from two unique meshes. Both reflection volumes for the lobby were renewed in Cycles after the layout changed. For further imports, qualify established components such as MikkTSpace for tangent generation and meshoptimizer for asset conditioning with a representative world cell before selecting changes to VICE's formats. [glTF material and geometry specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) · [Poly Haven license](https://polyhaven.com/license) · [Blender Human Base Meshes provenance](https://projects.blender.org/blender/blender/commit/4c4293010c2e21122b54681cd22556b727efbb11)

## Acceptance in play

| Reference | Review in the native route |
| --- | --- |
| Daylight Brickell City Centre street photograph | From sidewalk height, façade bays have distinct depth and joints. Curbs, drains, paving transitions and signs retain readable scale across the walk. Planting and sightlines leave credible space for pedestrians. [Brickell City Centre daylight photography](https://www.modernluxury.com/brickell-city-centre-new-restaurants/) |
| Brickell City Centre after dark | Fixtures account for visible pools of light. Glass shows depth into the lobby while reflecting the active sky and street. Review the light and geometry distribution with the long-exposure photograph as context. [Miami in Focus night photography](https://www.miamiinfocus.com/miami/brickell-city-ctr.html) |
| Forza Horizon 6 Tokyo City gameplay | On the approach in motion, road markings, curb silhouettes, street furniture, repeated façades, overhead structures and near-to-far detail remain legible at vehicle speed. [Playground Games Tokyo City gameplay showcase](https://www.youtube.com/watch?v=kbrWV-q-QAA) |
| Cyberpunk 2077 Phantom Liberty Dogtown tour | Frontages communicate what the occupied spaces do. People, merchandise and fittings create distinct tenant silhouettes. Emission ties to individual signs, windows and fixtures. [CD Projekt Red's Dogtown market tour](https://press.cdprojektred.com/en/news/1306/watch-keanu-reeves-talk-cyberpunk-2077-phantom-liberty-and-take-a-tour-of-dogtown-s-black-market) |
| The Last of Us Part II Remastered gameplay | Tyler's hands, feet, gait transitions, gaze and clothing read under a following camera and a close inspection. Check planted feet, neck transitions and changing silhouettes under the same scene lighting as NPCs. [PlayStation gameplay and feature footage](https://blog.playstation.com/?p=388189) |

Review stills and continuous movement, day and night. The replay gate ties approval to the exact cooked build and comparison baseline. On the development Mac the proposed minimum is a 720p standard-profile capture-render P95 of 33.33 ms per route. Capture-render time is a diagnostic budget. Record end-to-end presentation time and GPU passes in the windowed build when approving a target platform. Repeat motion tests on both Metal and D3D12 before carrying production approval across platforms.

The current blockers are standard renderer cost, night stability, character deformation and animation, street population, near-to-far world density, and a named visual approval with evidence. Extend the route and adjacent cells after the same bar works through regular gameplay.

## Native benchmark result

The cooked CRASHOUT build ran on an Apple M2 Pro under Metal at 1280×720 using
the standard renderer. The replay reached ten fixed-tick checkpoints with
active diffuse GI, including the furnished Biscayne lobby in daylight and
after dark. The game cooked 1,513 entities, 801 mesh resources and 135 materials.
The district contains 725,374 unique and 1,242,348 placed triangles. The two
library models contribute 10,652 unique and 50,400 placed triangles. The
staged roughness and metallic texture channels matched the imported image
channels byte for byte. The wooden table retained its zero metallic factor.
The First Block mechanics suite passed all 17 checks, including the save
and restart sequence. A separate replay in the Brickell district entered the
coupe, drove down the avenue and selected both radio stations. The packaged
Apple-silicon app presented a frame using the windowed Metal player.

| Recorded route | Samples | Median render | P95 render |
| --- | ---: | ---: | ---: |
| Transit and Biscayne lobby | 470 | 103.64 ms | 113.05 ms |
| East Promenade | 398 | 111.83 ms | 125.02 ms |
| Caliza approach | 131 | 121.53 ms | 130.41 ms |
| Arcade day | 36 | 122.24 ms | 134.00 ms |
| Arcade night | 36 | 111.97 ms | 120.60 ms |

Median GPU time ranged from 73.15 to 91.36 ms, while median game update time
ranged from 6.10 to 6.33 ms. The Biscayne replay recorded 18 bottom-level
acceleration structure refits and one top-level build in every sample.
The executor compares the full mesh key, including its source fingerprint,
before permitting a top-level refit. Skinned mesh generation changes therefore
need an explicit static/dynamic ray-scene strategy. These counters identify
work to profile. The current timing data does not isolate how much GPU time
goes into acceleration structures versus ray traversal or the other passes.

Every route exceeded the 33.33 ms development budget. Comparing the capture
against itself confirmed that identical image evidence still fails admission
when performance misses the budget. There is no approved visual baseline.
The lobby renders recognisable furniture and space behind the glass in both
looks. Sparse street activity, repeating windows, the placeholder vehicle,
unconvincing gait and unstable indirect light show the gap to the gameplay
references.
The measurements and visual review here cover the Mac build. Windows and D3D12
performance and presentation remain unverified.
