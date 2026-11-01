# Native character asset revision — 2026-10-31

Status: **reference acceptance remains open**. This revision addresses specific visible failures; it does not achieve the final-frame milestone.

- Replace the radial groom construction with 900 overlapping, swept, curled locks (14,400 fibers), varied directions and warm strand variation. Retain eight World-owned inertial guide bodies. Brows have 1,050 short fibers per side. Opaque coverage remains noisy and the material is not a production hair BSDF.
- Replace the photographed eye-surface patch with independent globe geometry, a corneal bulge, dedicated UVs and deterministic unlit ocular albedo/ORM. Adjust the aperture and depth after native review caught an excessive wide-eyed fit. No corneal transmission/refraction, gaze, blinking or final eye acceptance.
- Conform the tee toward the actual anatomical base; the shape operation's maximum surface offset reduces from 42.7 to 8.65 mm before authored folds. Remove covered skin using the fitted garment volume, while preserving the bare arms beyond the sleeve caps. Native front/back checks after movement no longer show the observed underarm intersections and sleeve gaps. This outfit mask must be regenerated when clothing coverage changes.
- Fit the full necklace rest loop rather than correcting only links already within 1 cm of the body. Derive the chest contact proxy from the fitted tee. Native front/profile checks show the chain remaining visible and closer to the collar. Coarse articulated bodies and aggregate contacts still do not establish fine jewelry/cloth contact realism.

Validation: native front, three-quarter, profile and post-movement back review; successful rig import; 17 gameplay/checkpoint checks; a 30-second 250 ms-step Runtime exercise with all 20 secondary bodies retaining physical bindings and bounded finite positions; authoring surface integrity with weighted runtime meshes, separate ocular UVs and outward ocular normals; existing sock/vamp sampled clearance remains above 5.84 mm.

The engine revision is unchanged at 45cfa43443c2226d3d350c817c939ae3e7e2307a. Its hosted CI passed. Private-game hosted CI was previously prevented from starting by an account billing/spending-limit restriction; local validation is reported independently.

Original Desktop/head.obj and its private source copy retain SHA256 9c0284d80f17bdd226bcd8938a3b9a29de0baaafba968df6595f42a625f8afe6. Original photographs are unchanged and remain outside both repositories. Independent base exports retain the body/head/eyes without clothing, groom or accessory objects.

Remaining visible work includes groom coverage/shading and closer silhouette matching, skin/eye presentation, detailed anatomy/garment materials, convincing motion, and the vehicle/street/lighting pipeline recorded in FINAL_FRAME_AUDIT.md. The v4 native submission stall remains unresolved.
