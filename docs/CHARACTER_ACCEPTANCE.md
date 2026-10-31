# Character acceptance — October 30 references

The user's h1/h2a/h2b/2/2b/3 views define the minimum likeness, anatomical proportions and surface-detail reference. model.png defines the standard outfit. The body must be authored independently from clothing, hair and accessories. The original reference images remain external; hashes and roles are recorded in sources/character-reference-manifest.json.

This candidate is **not accepted**. Technical checks cannot substitute for visual and motion review. No GTA 6 fidelity claim is made.

| Requirement | Current evidence and remaining gap |
| --- | --- |
| Clean skin without photographed hair, brows or earrings | Explicit object-space exclusions in the photo bake; skin-only visual review and seam/delighting cleanup still required. |
| Face and lean anatomical body match front, both profiles and back | Original FaceBuilder head retained, complete separate body export, leaner torso, an anatomy-conformed tee and higher surface resolution. Detailed likeness sculpt and anatomical surface review remain open. Subdivision is not sculpted detail. |
| Hair silhouette, color, layered strands and physical response | 900 overlapping swept locks, 14,400 fibers, denser strand brows and eight persistent inertial guide bodies. Still lacks a production hair shader, fine strand/contact simulation and a reference-matched groom; not accepted. |
| Eyes are independently authored | Separate globe surfaces, their own unlit albedo/ORM/UVs, a corneal bulge and a narrower fitted aperture. No transmission/refraction, gaze, eyelid animation or final eye acceptance. |
| Eyebrows are hair | Separate short fiber meshes rooted on the brow ridge; no reliance on photographed eyebrows. Density, direction and material need close native review. |
| Earrings are accessories | Independent post, setting and faceted stone assemblies attached to the head. They are not part of the skin atlas. Material and exact fit remain subject to review. |
| Necklace follows anatomy and responds physically | Twelve solver-connected sections, upper suspension points, surface-fitted rest links and a shirt-derived chest contact proxy plus neck proxy and World-owned rig overrides. Native stability/contact review is required; fine cloth contact is not implemented. |
| Fitted black tee, detailed teal shorts and visible patterned band | Independent garments, denser geometry, restrained folds, a 2K UV-baked color map and a separate band. This is still an approximation of model.png and does not meet its surface-detail quality. |
| White crew socks and properly fitted black slides | Wider/longer sole, densely sampled outer vamp and revised sock weights. Authored idle/walk/seated samples have at least 5.84 mm midsurface clearance. This does not validate every runtime contact, soft foam or textile deformation. |
| Motion, contacts and performance | Gameplay/checkpoint regressions and native review must be reported separately. Active balance, terrain-aware legs, convincing full-body impacts and final performance remain open. |

Normal source: sources/protagonist.blend. Independent unclothed base: sources/base-character.blend and sources/base-character.glb. The base export is intended for anatomy/likeness work, not as an accepted final sculpt. V is face inspection, N is footwear inspection, Q/R orbit, C returns to standard framing.

The anchor controller uses `-expm1(-frequency * elapsed) / elapsed` for velocity correction, with bounded angular/linear rates. The former fixed gains could oscillate on 50–250 ms frames. A 30-second 250 ms-step Runtime test separately validates settled secondary geometry; the normal smoke path still runs at 1/120 second.
