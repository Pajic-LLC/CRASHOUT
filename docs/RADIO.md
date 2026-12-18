# Vehicle radio

This feature targets CRASHOUT's native VICE game module. It does not replace level art, geometry, the camera rig, or existing authored audio. Live broadcasting requires the corresponding VICE AudioProgram engine support; the standalone tuner still runs on older engines.

## Tune in the car

* **Xbox-style gamepad:** hold D-pad Left. Aim the right stick toward a populated station. Release the D-pad to tune. While holding, **X** selects Radio Off; **B** cancels without changing the sound. A stick returning to neutral preserves the selection. Releasing over a blank slot does not tune that slot. Controller disconnect, lost window focus, and leaving the car dismiss the wheel without changing stations.
* **Keyboard and mouse:** hold **T**, move the mouse from center or use arrow keys to move between populated stations, release **T** to tune. **0** selects Off, **Esc** cancels. An old build's single-key station cycle is superseded by the wheel.
* Logos for untuned stations stay grayscale; the actual tuned station has its full-color original mark. The cyan hover outline is separate from tuning. A cyan power symbol previews Off without changing the current track. The translucent wheel leaves the road visible. With a VICE build that supports offline HUD focus, holding the wheel briefly slows the local game and gently blurs only the world, not the interface or music. It ends as soon as the wheel closes. Older VICE builds and hosts without explicit offline capability keep normal gameplay timing and no blur. The title and artist shown belong to the track actually playing, not the cursor. Four of the eight wedges are deliberately empty. Audio is carried by the car; stepping outside attenuates it.
* Options for this prototype: Drift FM (After the Drawbridge), Citrus FM (Paper Parasol), Relay FM (Causeway Relay), Marea FM (Window Seat). Each currently has one original instrumental, not two different songs. Their score credit is **CRASHOUT Original Score**. No commercial recordings or station branding are included.

## Drop in your own stations, songs and logos

1. Open **`radio/stations.json`** in the game checkout. Exactly eight entries, clockwise from the top; `null` means empty/unselectable. Keep occupied slot order stable for consistent controls.
2. Put the station's **square transparent PNG** (up to 256×256 pixels and 128 KiB; RGBA recommended) in **`radio/stations/<station-id>/logo.png`**. Optional editable SVGs are source art only. The build embeds the PNG in the game module; nothing is downloaded during play.
3. Put cleared music in **`radio/stations/<station-id>/<filename>.wav`** and add a track entry. The existing four masters remain in **`assets/audio/radio-*.wav`** to preserve their VICE asset IDs and old saves. For new music, use uncompressed **48 kHz mono 16-bit PCM WAV**. Long songs are split automatically into sequential VICE-sized assets (up to 4,000,000 frames each) and keep the same title/artist across segments. The songs are preloaded, not streamed. The catalog accepts up to 16 entries per station and up to 15 minutes of input overall, but the VICE cook has a tighter **64 MiB aggregate decoded PCM** budget across all audio. Mono 48 kHz float PCM uses 192,000 bytes per second, or about 5 minutes 49 seconds total before subtracting any effects, dialogue, or other music. Keep room for those sounds and verify the actual cook.
4. The build extracts **RIFF LIST/INFO INAM (title) and IART (artist)**. Optional `title`/`artist` in JSON override the tags; missing tags fall back to the filename stem and “Unknown artist.” MP3, AAC, ID3-only metadata and SVG-as-runtime-logo are not loaded directly. For a rights-cleared source, for example:

   ```sh
   ffmpeg -i input.m4a -ar 48000 -ac 1 -c:a pcm_s16le -metadata title="Your Track" -metadata artist="Your Artist" radio/stations/drift/your-track.wav
   ```

5. Example populated slot (this example file is not shipped):

   ```json
   {"id":"drift","name":"Drift FM","logo":"radio/stations/drift/logo.png",
    "tracks":[
      {"file":"assets/audio/radio-drift.wav","title":"After the Drawbridge","artist":"CRASHOUT Original Score"},
      {"file":"radio/stations/drift/your-track.wav"}
    ]}
   ```

6. Run your **normal game build** (`python3 tools/build.py --vice /path/to/vice` or the same command with your existing district arguments). The build compiles catalog, logos, metadata, and audio and stages the radio-only emitter records. No map regeneration or hand-copying into an installed app is needed. Use the paired VICE build for live broadcasts. Build scripts that bypass `tools/build.py` must **also run its radio staging step**; replacing only a header cannot cook a new song. The tracked `game/radio_catalog.generated.hpp` is a direct compilation/testing fallback; `python3 tools/vehicle_radio.py --emit-header game/radio_catalog.generated.hpp` refreshes it when editing the checked-in catalog.
7. With the paired VICE build, each populated station is an independent looping broadcast. A fresh world starts each at a distinct deterministic phase. Switching, turning the radio off, or muting a station does not stop its broadcast. The mixer crosses song and split-file boundaries without waiting for a game tick; the wheel reads the current cue for title/artist. The save stores the tuned slot separately from each station's mixer phase. On older VICE hosts, the game retains the original fade and tick-driven playlist, so untuned tracks pause rather than broadcast. The station list exposes only tracks that exist in the loaded world. Old world checkpoints cannot gain absent emitters without rebuilding their world. The original four sound/entity identities remain stable.

The original instrumental score and synthesized masters are reproducible with `tools/radio_scores.py` and `tools/author_arcade_audio.py`; no third-party recordings, MIDI or samples were used. Use only audio and logos you own or have permission to ship.
