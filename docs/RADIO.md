# Brickell radio

Press **T** to cycle through the available stations and off. The car carries
the sound source even when Tyler steps outside. A saved world with only two
emitters keeps the original tuning order. During an unfinished crossfade,
reloading selects the louder playing emitter.

| Station | Instrumental | Tempo | Running time |
| --- | --- | ---: | ---: |
| Drift FM | After the Drawbridge | 96 BPM | 80.00 s |
| Citrus FM | Paper Parasol | 108 BPM | 71.11 s |
| Relay FM | Causeway Relay | 128 BPM | 60.00 s |
| Marea FM | Window Seat | 116 BPM | 66.21 s |

Each station repeats one 32-bar composition. The melodies, chord voicings,
rhythms and synthesis in `tools/radio_scores.py` were created for this
project with Codex. The masters use no third-party recordings, samples,
MIDI, voices or song arrangements. Keep this source with the masters for
studio review. No commercial music catalog was acquired or cleared.

VICE loads all four as mono 48 kHz PCM, about 50.8 MiB decoded before any
runtime copies. Longer schedules will require streaming. Each asset must
stay below the cooker's 4,000,000-frame ceiling.

## Reproduction

Run from the game checkout with VICE pointing to the matching engine source.

```sh
uv run --python 3.12 --with numpy==2.5.5 python tools/author_arcade_audio.py assets/audio
uv run --python 3.12 --with numpy==2.5.5 python tests/radio_assets.py
c++ -std=c++20 -I "$VICE/engine/runtime/include" tests/radio.cpp -o /tmp/crashout-radio-test
/tmp/crashout-radio-test
```

The asset test reconstructs each master, checks PCM levels and verifies
the composed world. The C++ test drives the game tuner through a mock
VICE host. Verify physical playback and distance, crossfades, device
underruns, and the balance against cabin and street noise in the game
before presentation approval.
