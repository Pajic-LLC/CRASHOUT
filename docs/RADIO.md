# Radio components for main

This candidate contains the station catalog, four original audio masters, artwork, eight-slot wheel state, and native HUD and controller bridges. It **does not activate the radio in the main game**. No district, scene, combat code, or engine pin changes belong to this PR.

Main currently pins VICE at `d2382647`. This revision lacks `RenderMeshPose` and `Context::set_render_mesh_pose`, which keep radio emitters at the moving car. Integrate the game hooks after qualifying a newer pin. Offline blur and slowdown also require an explicitly offline-capable engine. Avoid importing unrelated development history.

## Adding tracks and stations

Edit `radio/stations.json`. Slots run clockwise from 12 o'clock; future slots stay `null`. Each populated slot has an ID, name, logo and non-empty ordered list of tracks. New tracks go in `radio/stations/<id>/<track>.wav` (48 kHz mono 16-bit PCM). The four originals stay in `assets/audio/radio-*.wav`. Put each station's square transparent `logo.png` in its folder (maximum 256×256 and 128 KiB).

The compiler reads WAV RIFF INFO tags INAM (title) and IART (artist); explicit manifest title/artist override them. Missing values use the filename and “Unknown artist.” The current preload limit is 15 minutes across the catalog, up to 16 tracks per station. Long tracks are split into engine-sized clips with the same metadata.

Run `python3 tests/radio_catalog.py` and compile and run `tests/radio_wheel_standalone.cpp` with C++20. Regenerate `game/radio_catalog.generated.hpp` with `python3 tools/vehicle_radio.py --emit-header game/radio_catalog.generated.hpp`. The supplied Apple and Windows HUD/controller tests do not constitute an in-game or physical controller test.
