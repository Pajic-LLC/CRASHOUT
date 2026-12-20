# Brickell renderer investigation

The existing Brickell district is the test scene. The comparison holds the apartment lobby, Tyler, vehicle, foliage, gameplay inputs, camera, skies and output resolution fixed. Both builds use VICE's native Metal standard profile. The release gate remains closed until the benchmark meets the frame-time and visual criteria.

## What changed

| System | Finding and implementation |
| --- | --- |
| PBR and BRDF | Indexed opaque and forward materials used independent Schlick masking approximations. The split-sum environment cooker used another approximation. Direct lighting now evaluates height-correlated Smith GGX, and the environment cooker uses the same visibility function with its importance-sampling weight. Both material shaders evaluate the GGX peak without the old denominator floor that suppressed smooth highlights. [Khronos glTF PBR specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) |
| Indirect lighting | A reprojected ray hit verified opaque depth against the previous frame, then sampled color that could contain a different layer of glass or foliage. The history shader now rejects covered samples from both reflection and GI. GI spatial reconstruction reports resolved support, and temporal accumulation uses that support as evidence. The clipping neighborhood checks depth and previously validated history decays through temporarily missing samples. This is a screen-space reconstruction of sparse rays. A full variance-guided denoiser or a world-space radiance cache remains a larger change. [Schied et al., SVGF](https://research.nvidia.com/labs/rtr/publication/schied2017spatiotemporal/) |
| IBL and reflections | The global and local probes are prefiltered and box-projected. The new glass uses their split-sum specular lobe with a transmission-specific Fresnel term. The forward path still selects probes per mesh bounds and the indexed path binds two local volumes. Large frontage spanning multiple rooms can still pick the wrong reflected environment. Dynamic reflected geometry is unavailable on these panes. |
| Shadows | The standard renderer combines directional ray visibility and raster cascades. Cascades use receiver-plane bias and PCF. The ray shadows rely on temporally varying single-ray samples and final reconstruction. The forward path has two local cube-shadow slots. This change does not add a dedicated shadow denoiser or a new local-shadow atlas. These limits matter as a night scene gains overlapping fixtures. |
| Temporal reconstruction | The existing TAA uses opaque motion and depth and reduces mixed transparency history using coverage. These changes correct the history used by GI and reflections upstream of TAA. Transparent motion and depth-aware reconstruction of mixed layers remain open. |
| Material sampling and color | Opaque specular now retains variation from the length of the filtered tangent normal, which broadens unresolved highlights instead of restoring a perfectly smooth normal after minification. The pipeline retains linear normal and ORM, sRGB color inputs, and HDR exposure and tone mapping. Virtual texture mip blending still uses a separate sampling path. Full texture filtering and color parity across material classes and backends remain unverified. |
| Translucency | The old glass emitted a diffuse haze proportional to tint alpha. The replacement evaluates s- and p-polarized dielectric Fresnel, absorption through the slab and internal interface bounces. It transmits the background and adds reflected radiance through the existing forward blend. The implementation models a flat pane with neutral absorption. RGB transmission, arbitrary refraction, overlapping transmission layers and transparent shadows remain open. [Khronos transmission material model](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_transmission/README.md) |
| Skin, hair and clothes | Tyler still uses weighted skinning with generic materials, mesh-based hair and prototype clothes. There is no skin subsurface model, dedicated hair scattering, cloth sheen workflow or production facial rig in this benchmark. Correct fixture-scale BRDF results cannot qualify those materials. |
| Geometry and authoring | Static staging now measures collapsed normal-map UVs, zero normals, degenerate geometry and divergence between authored tangents and the derivative basis VICE actually renders. The strict mode rejects the offending import before publishing source files. Only one native UV set is staged. The new check can block a loss, while native tangents, layered materials, production vegetation and textured or morph-driven rig intake still need implementation. |

## Asset admission

Use the VICE Blender exporter and static stager with externally modeled meshes and licensed, checksum-pinned texture inputs. Run strict geometry admission before the asset enters the World. Review the baked normal maps, roughness, silhouette and material first in the source renderer and then in VICE on the same lighting rig. Keep authored objects, material assignments, collision and source provenance available for inspection.

The benchmark admission test covers the same Brickell GLB that was built into the game. Use its flagged meshes as concrete regression inputs. Production character and vegetation intake must include independently checked animation and alpha coverage. The reviewed build uses the prior art so that visual differences can be attributed to the renderer changes.


## Matched native result

The standard Metal replay matched ten checkpoints on the same Apple M2 Pro at
1280×720. The complete image and time series use the same input tapes as the
previous benchmark. At the near-stationary night checkpoint the preset wall
patch behind the glass fell from 1.89 to 0.08 display-code levels RMS after a
2-pixel high-pass filter. Normalizing by patch brightness changed the result
from 1.79% to 0.08%. The mean patch luminance fell from 105.51 to 95.21 on a
0–255 display scale. Adjacent-frame luma difference fell from 1.77 to 0.01 in
that patch. These values describe the measured patch and three sampled frames.

In daylight the moving wall patch's high-pass RMS fell from 5.75 to 4.58.
Its adjacent-frame difference stayed around 16.6 levels, which includes
motion. The daylight pane and room still look hazy. The renderer changes also
exceeded the old image drift thresholds at Side A, Verde, Eighth Street
daylight and the Biscayne lobby daylight view. The old baseline was retained.

| Recorded route | Previous median | Revised median | Previous P95 | Revised P95 |
| --- | ---: | ---: | ---: | ---: |
| Transit and Biscayne lobby | 103.64 ms | 105.02 ms | 113.05 ms | 115.47 ms |
| East Promenade | 111.83 ms | 114.15 ms | 125.02 ms | 128.22 ms |
| Caliza approach | 121.53 ms | 122.45 ms | 130.41 ms | 133.63 ms |
| Arcade day | 122.24 ms | 123.51 ms | 134.00 ms | 130.56 ms |
| Arcade night | 111.97 ms | 112.44 ms | 120.60 ms | 125.03 ms |

Frame time remains above 33.33 ms on every route. The Biscayne route still
records a top-level acceleration structure build in the median frame. This
change improves reconstruction and shading while leaving the core ray workload
in place.

Across 738 imported primitives, the geometry report counted 183 degenerate
triangles, 12 collapsed normal-map UV triangles, 225 tangent corners over 15°
from the derivative frame, 336 handedness disagreements and 460 triangles
without verifiable authored tangents. These categories can overlap. Strict
staging rejected this district and left its output path unpublished.

Blender source-to-cook and animation-interchange regressions passed, along with
the reflection shader contract and seven presentation gate tests. This evidence
covers the Mac renderer. D3D12 and production parity for the district, vehicle,
vegetation and Tyler remain open.
