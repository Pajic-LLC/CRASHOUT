# Production radio module wiring

The game exports `WithRadio<Crashout>` instead of `Crashout`. It composes the existing game rather than replacing its simulation: start, unrelated input, fixed update, frame and shutdown still go to the base game. The wheel owns only the radio controls while active. Each staging build registers the station catalog, emits audio descriptors and attaches a tiny dedicated nonphysical marker resource to the audio emitters. It needs no authored level change or map-specific mesh.

In a seat, hold the left D-pad, point the right stick and release; use the west face button for Off or east face button to cancel. With a keyboard hold T, choose with mouse or arrows, release to tune, 0 for Off, Esc to cancel. Exiting the seat silences the source. The host must opt in to the optional local-only focus API before the frame can request slowdown or blur; the pinned upstream main does not have this optional extension.

## Reproducible neutral runtime acceptance

Build the exact locked VICE with player, CLI, and Jolt enabled. Run:

    python3 tests/radio_catalog.py
    python3 tests/radio_engine_pin.py --vice /path/to/vice
    python3 tests/radio_module_integration.py --vice /path/to/vice

The last command cooks the actual music descriptors, wraps a minimal neutral base game in the same production adapter, loads an abstract 8-entity world, attaches a character to a vehicle, sends T/right/release events through the game lifecycle, reads back the playing emitter and its position, turns it off through the same controls, verifies unrelated input and updates reached the underlying game, and checkpoints. Native Apple Silicon runs passed on the exact engine lock and separately on engine candidate abfff78. These are not physical-controller, live-output, Windows, production-scene or real-world-render tests.

The radio-only module exchange and build hooks are active in this candidate; the complete level branch has not been brought into main. Do not describe the synthetic test as a playtest of the full game.
