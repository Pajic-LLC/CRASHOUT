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

The all-v4 native experiment did not produce a responsive review window. A process sample found Runtime waiting for Metal submission completion with approximately 15 GiB process footprint. The cause remains unresolved; this is an observed stall, not a diagnosed GPU defect. The playable build retains v3. No unsupported shader bindings were removed to force the migration through.

## Evidence and next acceptance work

Local engine suite: 177 tests passed. Existing gameplay/checkpoint suite: 17 checks passed. These establish bounded behavior, not visual quality. Native baseline and corrected captures are delivered separately. The corrected frame remains far below the minimum.

1. Repair production asset import/material preservation with a representative asset, including explicit handling or rejection of unsupported material extensions. The Khronos CarConcept evaluation asset has clearcoat/transmission/iridescence/texture transforms and required BasisU textures; it has not been imported or presented as faithful game content. Its source license and attribution are recorded in the external evaluation cache.
2. Diagnose the v4 native submission stall before adopting it. Keep equivalent fixed-camera native captures and verify skinned geometry remains visible.
3. Rebuild the character groom against the front/profile silhouettes and introduce proper eye/cornea and skin material presentation. Existing groom is failed, not a final hairstyle.
4. Replace the primitive vehicle and street foreground with authored detail and preserved PBR materials, then evaluate shadows, indirect lighting, exposure and contacts in the same daytime shot.
5. Review temporal stability and motion only after still-frame asset/material failures are resolved. Character motion, crash response and secondary-contact acceptance remain open.

External evaluation references: [Khronos CarConcept](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept), [asset license](https://github.com/KhronosGroup/glTF-Sample-Assets/blob/main/Models/CarConcept/LICENSE.md). No downloaded evaluation asset has been added to this repository.
