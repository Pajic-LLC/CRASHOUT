# Phase 0 — a production-driving first playable

The development cycle is now: CRASHOUT requirement → generic VICE capability →
CRASHOUT integration → engine regression and consumer validation. Do not merge the
repositories. Stop speculative engine expansion when the playable needs attention.

First Block is deliberately smaller than the original full vertical-slice scope:
46 entities, a road rectangle, one home shell/interior, store/forecourt, sidewalks,
prototype palms, one player, one contact and one compact car. No final protagonist
casting, licensed vehicles or Palma Bay production geography is implied.

## Boundary and persistence

All meaningful gameplay state lives in the authoritative VICE World. Game-owned
SessionState tracks launch count, scenario progress, health and last causal event.
VehicleCondition stores damage, impact count, previous velocity and contact latch.
KNOWS and OWNS are game-defined relation IDs; ContactState holds trust and the
conversation count. FirstBlockFact payload kind values 1/2/3 mean lifecycle,
observed collision and contact conversation. VICE only sees generic schemas/data.

Damage is derived from a solid physics contact and prior relative closing speed.
The barrier is an intentional acceptance target, not a hardcoded damage trigger.
A contact conversation reduces trust according to accumulated damage. This is a
minimal game consequence, not a complete social simulation. A persisted contact
latch prevents loading a touching car from charging the impact again.

Checkpoints include World time, physics state, attachment, animation phase,
components, relationships and causal history. Restart reconstructs physics and
presentation from the World and increments launch count. Schema versions are 1;
there is no automatic game schema migration yet. Failed engine restore is
transactional; multi-operation game actions are checked but not a new game-wide
transaction API. Authoring source never becomes the active Runtime database.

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

## Next concrete production blockers

1. Legible in-game interaction prompts, vehicle state and save feedback.
2. In-game save/load UI through a generic Runtime checkpoint request contract.
   The current CLI/console development path is not shipping game UX.
3. Generic VICE gamepad input with analog sticks/triggers, hot-plug/reconnect,
   configurable dead zones/response curves and CRASHOUT action mappings.
4. Character-facing animation, seat/exit alignment, camera feel and collision-safe
   camera behaviour. Current weighted procedural avatar is a placeholder.
5. Vehicle handling/feedback, wheel/suspension presentation, collision audio and
   visible damage. Current scalar damage persists but does not deform the mesh.
6. Replace blockout with a small coherent authored environment, better lighting
   and art direction. Keep a fast reproducible acceptance scene.
7. Only then add a useful schedule/message consequence, navigation and perception.

Game-module operations never expose solver/backend types. No phone, police, school,
traffic or game-specific social concepts go into VICE. Every reusable addition
needs engine regression coverage and this external project's loop must stay green.