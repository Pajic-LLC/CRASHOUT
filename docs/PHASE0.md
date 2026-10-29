# Phase 0 — a production-driving first playable

The development cycle is now: CRASHOUT requirement → generic VICE capability →
CRASHOUT integration → engine regression and consumer validation. Do not merge the
repositories. Stop speculative engine expansion when the playable needs attention.

First Block is deliberately smaller than the original full vertical-slice scope:
195 entities (including architectural detail), a road rectangle, one home shell/interior, store/forecourt, sidewalks,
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

## Visual foundation pass (2026-10-29)

The native scene now uses VICE's lit fallback for meshes without render materials:
authored directional/point lights, hemispheric ambient fill and cascaded sun
shadows. The authored sun now points down into the scene. Original procedural
fronds/trunks, car wheels/glazing/trim, roof tiles, window frames, continuous
sidewalk slabs, curbs and forecourt posts improve shape and scale. Hold right
mouse and drag to orbit; focus changes and ordinary pointer motion no longer
change the view. The mounted driver offset places the seated mannequin below the
roof, while the driving camera tracks the car center independently of seat offset.
On-foot strafing follows the actual camera right vector.

This remains prototype art. These meshes still use vertex colors, without PBR
surface textures, normal maps, reflection materials, production foliage or final
characters. Wheels are part of the car mesh and do not yet spin or articulate.
The renderer change makes basic shapes legible; it does not establish AAA fidelity.

## Next concrete production blockers

1. Legible in-game interaction prompts, vehicle state and save feedback.
2. In-game save/load UI through a generic Runtime checkpoint request contract.
   The current CLI/console development path is not shipping game UX.
3. Character-facing animation, seat/exit alignment, camera feel and collision-safe
   camera behaviour. Current weighted procedural avatar is a placeholder.
4. Vehicle handling/feedback, wheel/suspension presentation, collision audio and
   visible damage. Current scalar damage persists but does not deform the mesh.
5. Replace blockout with a small coherent authored environment, better lighting
   and art direction. Keep a fast reproducible acceptance scene.
6. Only then add a useful schedule/message consequence, navigation and perception.

Game-module operations never expose solver/backend types. No phone, police, school,
traffic or game-specific social concepts go into VICE. Every reusable addition
needs engine regression coverage and this external project's loop must stay green.
