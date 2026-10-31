# One daytime frame — integration audit, 2026-10-31

**Status: failed visual acceptance.** One street, one car and the protagonist are the next graphics milestone. Renderer architecture percentages are not validated measurements. No GTA 6 fidelity or reference-match claim is made.

## Findings in the actual game

- All 19 authored materials use the direct v3 shader. The newer GPU PBR shader is not the active game surface path.
- Direct environment IBL double tinted reflected specular and retained diffuse on fully metallic surfaces. Corrected in the pinned engine shader and this game's source copy, for the global environment and both local probes.
- Direct materials did not declare or consume the runtime AO visibility input. They now use t17 with the complete constant-buffer layout and a unity fallback. This enables consumption when the runtime supplies valid visibility; it is not a claim that every shot has active ray AO.
- TAA, bloom and ACES tone mapping were already enabled by the default runtime post plan. The audit did not find evidence for calling these missing.
- Native telemetry reports cascaded directional shadows, RT capability and acceleration structures. Directional ray-query visibility is unavailable. AS presence does not prove visible reflections/GI.
- The original car and towers are primitive prototype geometry. They remain major visible limitations after shader correction.
- The baseline native close view failed the supplied character reference: radial groom silhouette, sparse brows, immature eye presentation, inadequate skin/garment detail and unapproved anatomy. The October 31 asset revision replaces the radial construction, adds independent ocular surfaces and conforms the tee; visual acceptance remains open. More triangles alone will not resolve these issues.

## GPU PBR experiment

Migrating the same content to v4 first exposed the cooker rejecting the engine's own production shader. The validator now admits the optional ray-lighting textures and VT feedback binding already supported by Runtime. The production shader cooks successfully on macOS; a Windows regression now also cooks the actual shipped source and rejects an invalid feedback slot.

The initial all-v4 native experiment stalled waiting for Metal and used approximately 15 GiB. Engine candidate `7fb2d8bc3216be95aa45f91ad58a54cac5f20579` now corrects matrix layout, draw-relative instance indexing, repeated descriptor-table allocation and temporary native resource lifetimes. An intermediate run grew to 65.5 GB; the corrected full-material run reached frame 1252 at 1.3 GB physical footprint (2.0 GB peak), with a latest render time of 91.5 ms. These are local diagnostic measurements, not a frame-rate target.

The experiment also exposed visible facade/vehicle depth rejection. Matching vertex modules and converter invariance alone did not remove it. The engine now preserves early depth for ray-lighting consumers, then rebuilds forward visibility with normal depth testing and writes. Observed coverage gaps disappeared. Forward depth work is repeated; motion/surface-guide agreement still needs further validation.

The all-v4 diagnostic is now responsive, but its character, content, motion and performance remain unaccepted. The game retains v3 materials while taking the corrected engine pin. No diagnostic switches or new review launcher are shipped.

## Evidence and next acceptance work

Local engine suite: 177 tests passed. Existing gameplay/checkpoint suite: 17 checks passed. These establish bounded behavior, not visual quality. Internal native comparisons remain development evidence. The frame remains far below the minimum.

1. Repair production asset import/material preservation with a representative asset, including explicit handling or rejection of unsupported material extensions. The Khronos CarConcept evaluation asset has clearcoat/transmission/iridescence/texture transforms and required BasisU textures; it has not been imported or presented as faithful game content. Its source license and attribution are recorded in the external evaluation cache.
2. Finish v4 material/ray-input agreement and frame-cost work before adopting it. The submission stall and observed facade coverage gaps are corrected; final-frame acceptance remains open.
3. Rebuild the character groom against the front/profile silhouettes and introduce proper eye/cornea and skin material presentation. Existing groom is failed, not a final hairstyle.
4. Replace the primitive vehicle and street foreground with authored detail and preserved PBR materials, then evaluate shadows, indirect lighting, exposure and contacts in the same daytime shot.
5. Review temporal stability and motion only after still-frame asset/material failures are resolved. Character motion, crash response and secondary-contact acceptance remain open.

External evaluation references: [Khronos CarConcept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept), [asset license](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/CarConcept/LICENSE.md). No downloaded evaluation asset has been added to this repository.
