# Briskell capability test

CRASHOUT remains a separate consumer of VICE. The current block is a compact Brickell-inspired parody district with raised sidewalks, shaded arcades, glass/concrete towers, palms, crossings and an elevated transit structure. The same walk/enter/drive/contact/exit/talk route is retained. The block has 184 entities; architectural meshes are grouped by surface rather than split into a separate entity per window.

The governing production requirement is [SHOWCASE_GATE.md](SHOWCASE_GATE.md), with Tyler already seated in the car, premium cabin/audio/camera/driving presentation, first-class gamepad support, and the same small area proven in both daytime and night. This branch remains a partial capability test. It has not passed the showcase and must not expand the city to compensate for presentation weaknesses.

## Current paths and limits

- The reference-inspired protagonist has a real weighted human mesh, separate appearance/outfit parts and three clips. Movement accelerates from measured World velocity, blends idle/walk and turns gradually. Source-level appearance slots and a packed editable Blender file are supplied. The supplied FaceBuilder head retains its original geometry and UVs, with a 4K photo-projected albedo, authored roughness and subtle procedural normal detail. The body is leaner and the arm/gait chains use posed parent origins and reachable foot targets. Hair remains an opaque geometric groom; face delighting, texture seams, facial performance and movement quality remain unfinished. This candidate is not a final likeness or a player-facing appearance editor. The contact NPC is still the old placeholder.
- Each slide sole is a dynamic rubber body attached at the forefoot with a bounded hinge. The gait supplies intent to an invisible kinematic target; ground contact, friction and heel lag are physical outcomes. Per-character exclusion relationships prevent the wearer's coarse capsule from feeding back against its own soles. There is no soft rubber, toe articulation, foot release, terrain-aware leg IK or active full-body balance yet.
- The car's separate front assembly is held by a solver-breakable connection. Its actual linear impulse can release the physical part and cut a dependent light. Failure identity, measured impulse, solver step, causal event and derived light supply persist. The chassis is still rigid, wheels are cosmetic geometry, and there is no plastic deformation, suspension damage or physical occupant response. The legacy scalar damage remains a minimal input to the contact relationship consequence.
- Asphalt and concrete have tiled color, normal and roughness maps; the actor has skin/eye maps and independently bound surfaces. A cooked HDR environment, direct lights and cascaded sun shadows feed the PBR shader. Glass currently uses opaque reflective surfaces. Production foliage, finished vehicles, nearby-building reflection quality and final lighting/art direction remain incomplete. This scene does not establish the target production fidelity.

## World ownership and validation

SessionState stores launch count, route phase, health and the last game fact reference. VehicleCondition retains contact count, prior velocity and a contact latch to prevent duplicate charges after loading. KNOWS/OWNS and ContactState remain game-defined relationships. Engine collision exclusions are separate typed World relations. Checkpoints preserve World clocks, controllers, attachment, blend clocks, rigid bodies, articulation, connection failure, dependencies and causal history.

`tools/smoke.py` builds the real native module and resumes separate Runtime sessions while walking, driving, after the collision/conversation and after completion. It checks the original gameplay loop plus solver structural failure, dependent-light failure, persistent wreck state and physical sole checkpoint data. Native input, appearance, alignment and performance require separate native checks; headless success does not prove them.

The locked engine is a candidate stack, not a merged release. Local Mac validation and hosted Windows CI must be reported separately. The private game repository's hosted jobs may be blocked by the account's billing/spending configuration; do not change visibility or billing to work around that.

## Priority capability gates

The user's minimum requirements take priority over expanding gameplay or polishing UI:

1. Active support, balance, ground adaptation and impact response for a proper controllable character. Blended animation and articulated soles are foundations, not completion of this gate.
2. Material, geometry, lighting, reflection and performance benchmarks that establish a credible path beyond blockout graphics. A textured prototype is insufficient proof of the final fidelity target.
3. Structural crash deformation with material-driven failure, wheel/suspension consequences and occupant response. A detached bumper proves one reusable failure path, not a complete crash model.

After these foundations, add shipping interaction/save feedback and richer game consequences. Keep the reproducible route available throughout. No game-specific phone, police, traffic or social concepts belong in the engine.

## Controller acceptance requirement

Gamepad input is a Phase 0 showcase requirement, not a post-demo enhancement.
VICE must expose a generic gamepad layer instead of CRASHOUT binding directly to a
specific controller API. Physical devices map to normalized buttons, sticks and
triggers; CRASHOUT maps those generic inputs to game actions.

A paired or wired supported controller on macOS or Windows must work without a
special launch path. Hot-plug, disconnect/reconnect and device handoff must be
handled cleanly. Analog steering uses the full signed stick range; throttle and
brake use independent 0..1 trigger values rather than digital on/off emulation.
Dead zones, response curves and filtering must be configurable so small hardware
noise does not move the player or vehicle while useful analog precision is kept.

Keyboard and mouse remain fully supported, but controller is the primary feel
target for the showcase. Character movement, camera response, vehicle steering,
throttle and braking must all be tuned with a controller in hand. A showcase that
looks correct but has coarse or digital-feeling vehicle control does not pass the
First Believable Minute bar.

Current character acceptance is tracked in [CHARACTER_ACCEPTANCE.md](CHARACTER_ACCEPTANCE.md). The complete anatomical base is exported separately from outfit/groom/accessories. Eyebrows are fibers, studs are independent geometry and necklace sections are articulated. Hair uses eight physical guide groups; fine strand contact and a production hair shader remain open. Modeling clearance, slow-frame secondary stability, gameplay regressions and visual acceptance are distinct checks.
