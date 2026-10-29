# CRASHOUT showcase quality gate

Date: 2026-10-29

Before CRASHOUT expands toward its full city, systems and narrative scope, it must
first prove that the game can look and feel exceptional in one tiny playable area.

This is a deliberate production strategy, not a reduction of the long-term game
vision in `PRODUCT_SCOPE.md`.

## The gate

Build one small showcase around Tyler and his car before scaling outward.

The target experience is:

- Tyler is already seated naturally in his car during a school break or equivalent
  ordinary-life moment.
- The car interior holds up at close range.
- Radio/music plays through convincing cabin audio.
- Exterior ambience is clearly distinct from the enclosed cabin.
- Tyler can look around naturally.
- The car feels convincing to drive, brake, steer and park.
- Wheel and suspension presentation agree with the physics.
- One compact South Florida-inspired block feels authored rather than procedural or
  placeholder.
- The same block is visually impressive in bright daytime and at night.
- The native playable build should be something worth showing without apologizing
  that it is an engine prototype.

The point is to prove the visual, physical and sensory ceiling first.

## Why this comes before expansion

Do not build a large amount of CRASHOUT content and only later discover that VICE
cannot meet the desired rendering, animation, audio, camera or vehicle-quality bar.

One block is enough to expose those risks early.

If this showcase cannot look exceptional, fix the engine, production pipeline or
art integration before building more game around the weakness.

Once the showcase passes, use it as the quality baseline for expansion into the
broader CRASHOUT vision.

## What passing means

The gate passes when the same native game build can convincingly demonstrate:

1. Tyler seated in the authored car with production-quality pose and presentation.
2. Close-range interior materials, glass, lighting and reflections.
3. Radio/music and believable cabin/exterior audio transitions.
4. Stable seated and driving cameras.
5. Convincing steering, braking, suspension and road feedback.
6. A short drive around one coherent authored block.
7. Daytime presentation that feels like contemporary South Florida rather than a
   generic engine demo.
8. Night presentation with believable street/building/vehicle lighting, readable
   dark values, stable exposure and reflections.
9. No obvious placeholder presentation in the hero route.
10. Repeatable native Runtime playback through the normal CRASHOUT + VICE project
    path.

A functional but visually mediocre build does not pass.

## Scope discipline until the gate passes

Do not let the following delay the showcase:

- full traffic simulation;
- police systems;
- economy;
- phone/social systems;
- complete NPC cognition;
- large-map expansion;
- multiplayer;
- final story opening;
- broad mission content.

Those remain part of the product vision. They come after VICE proves the quality
bar that the rest of the game will inherit.

## After the gate

Once the showcase is genuinely impressive, expand from the proven slice rather than
starting over:

- extend the authored environment;
- add traffic and population;
- add phone/social systems;
- add schedules, memory and relationships;
- add weather and more day/night states;
- add school/work/economy/property systems;
- add authored story and emergent social events;
- scale toward the district/city targets in `PRODUCT_SCOPE.md`.

The goal is that every expansion inherits a known-good rendering, animation, audio,
camera and driving foundation instead of hoping those problems can be solved at the
end.

## Engine boundary

CRASHOUT owns the game-specific target, art direction, Tyler, car setup, block and
content. VICE owns reusable generic capability.

The loop remains:

**CRASHOUT requirement -> generic VICE capability -> CRASHOUT integration -> VICE
regression + consumer validation.**

The VICE-side canonical production-driver document is:

`Pajic-LLC/VICE/docs/crashout-first-believable-minute.md`
