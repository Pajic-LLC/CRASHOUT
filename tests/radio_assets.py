"""Validate the production world and PCM masters against VICE cooker limits."""
import hashlib
import json
from pathlib import Path
import sys
import wave

import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/"tools"))
from brickell import arcade_world, ident, FIRST_BLOCK
from radio_scores import station

files = json.loads((root/"build-inputs.json").read_text())["files"]
world = arcade_world((root/FIRST_BLOCK).read_text(), {
    "schema":"vice.district", "version":1, "id":ident(5000),
    "sky_profiles":{"clear":ident(5001), "night":ident(5002)},
    "resources":[], "entities":[], "colliders":{}
}).splitlines()
hashes = set()
decoded = 0
for i, (name, asset) in enumerate((("drift",8403),("citrus",8404),("relay",8408),("marea",8409))):
    path = f"assets/audio/radio-{name}"
    assert path+".vsound" in files and path+".wav" in files
    assert (root/(path+".vsound")).read_text().splitlines() == [
        "vice-sound 1", f'{ident(asset)} "radio-{name}.wav"']
    assert world.count(f"resource {ident(asset)}")==1
    row, = [line for line in world if line.startswith(f"entity {ident(8420+i)} ")]
    assert row.endswith(f"audio_emitter {ident(asset)} 0 0 1 4 22 0 1")
    with wave.open(str(root/(path+".wav"))) as audio:
        assert audio.getparams()[:3] == (1,2,48000)
        n = audio.getnframes()
        assert 15*48000 <= n <= 4000000
        decoded += 4*n
        raw = audio.readframes(n)
        hashes.add(hashlib.sha256(raw).hexdigest())
        pcm = np.frombuffer(raw,dtype="<i2").astype(float)
        assert pcm[0]==pcm[-1]==0
        assert np.abs(pcm).max()<32767
        assert np.max(np.abs(pcm-station(name)*32767))<2
        rms = 20*np.log10(np.sqrt(np.mean(pcm**2))/32767)
        assert -20 < rms < -15
        print(f"{name}: {n/48000:.2f} s, {rms:.2f} dBFS RMS")
assert len(hashes)==4
assert decoded <= 12.8 * 1024**2
print(f"Decoded radio payload: {decoded/1024**2:.3f} MiB")
