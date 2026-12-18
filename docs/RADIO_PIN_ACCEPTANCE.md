# Upstream radio pin: candidate acceptance

This stacked candidate advances the proposed dependency from d238264712a999ecba573872b24ef45b62284865 to upstream VICE main da1abf294e375d3ed9c2b15a5be2b5cbb7ed172d. It is not a promotion of a complete game build. Do not merge on the strength of this small test alone.

## Run the headless game-owned test

Build VICE's CLI and player from the exact lock. Run `python3 tests/radio_engine_pin.py --vice /path/to/vice`. The fixture generates its own two entities in a temporary directory. There are no production scene dependencies. It cooks the original Drift station's audio, builds the native consumer module, simulates four fixed steps, and writes a checkpoint. In the real engine host, selecting the 12 o'clock station through the actual radial selection state exposes the correct track metadata. The fixture checks that the audio emitter moves with the supplied pose, starts at the requested gain, stops on Off, and rejects an invalid entity. The module must explicitly report successful readback.

## Exact local evidence (Apple Silicon)

- Upstream main da1abf294e375d3ed9c2b15a5be2b5cbb7ed172d: built isolated release CLI and player, native fixture passed.
- Separate VICE candidate abfff788b77772423d2026f77e68000609979d22: native fixture passed with the same consumer source. This is evidence for that candidate, not approval to change the engine lock again.
- Original d2382647 lacks the render-mesh pose API the spatial radio needs. The pin update above recompiles the consumer against the proper API. The two tested engine revisions have identical runtime module SDK header bytes.
- No live audio device, controller hardware, production level, HUD blur, runtime world slowdown or Windows acceptance is implied. This is a consumer compatibility candidate, not the game entrypoint and not a replacement level. Keep the stable lock on main until its wider acceptance passes.
