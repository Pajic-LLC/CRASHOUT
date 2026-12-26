"""Stage an optional local, crank-synchronous car bank without publishing the recordings."""

import json
import re
import wave

WORLD = "assets/worlds/first_block.vworld"
CAR = "c9000000-0000-4000-8000-000000000002"


def install(inputs, root):
    bank = json.loads((root / "bank.json").read_text())
    if not 2 <= len(bank) <= 24:
        raise ValueError("Expected 2 to 24 motor layers")
    tags = set()
    ids = set()
    rows = inputs[WORLD].decode().splitlines()
    declaration = ["constexpr MotorLayer motor_layers[] = {"]
    previous = [0.0, 0.0, 0.0]
    for layer in bank:
        tag, number, group, turns = (layer[k] for k in ("name", "id", "bank", "turns"))
        if (
            not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", tag)
            or tag in tags
            or not all(type(v) is int for v in (number, group, turns))
            or not (18600 <= number < 18700 and 0 <= group <= 2 and 0 < turns <= 4096)
        ):
            raise ValueError("Invalid motor layer")
        uid = f"c9000000-0000-4000-8000-{number:012x}"
        if uid in ids or uid != layer["uid"] or any(uid in row for row in rows):
            raise ValueError("Motor resource ID conflict")
        tags.add(tag)
        ids.add(uid)
        path = root / "audio" / (tag + ".wav")
        with wave.open(str(path), "rb") as wav:
            if (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) != (1, 2, 48000):
                raise ValueError("Use 48 kHz PCM16 mono")
            rpm = turns * 2880000 / wav.getnframes()
            if not (previous[group] < rpm <= 30000 and abs(layer["rpm"] - rpm) < 0.01):
                raise ValueError("Unsorted or mistuned motor layer")
            previous[group] = rpm
        dest = "assets/audio/motor/" + tag
        inputs[dest + ".wav"] = path.read_bytes()
        inputs[dest + ".vsound"] = f'vice-sound 1\n{uid} "{tag}.wav"\n'.encode()
        declaration.append(f"    {{id({number}), {turns}, {group}, 1.F}},")
    if min(previous[:2]) == 0:
        raise ValueError("Both drive and coast layers are required")
    inputs["game/motor_layers.hpp"] = ("\n".join(declaration) + "\n};\n").encode()
    (index,) = [i for i, line in enumerate(rows) if line.startswith(f"entity {CAR} ")]
    car = rows[index].split(" audio_emitter ")[0] if " audio_emitter " in rows[index] else rows[index]
    # Replace only the emitter fields, preserving resources and any later components.
    tail = rows[index].split(" audio_emitter ")
    suffix = " ".join(tail[1].split()[8:]) if len(tail) == 2 else ""
    idle = next(layer["uid"] for layer in bank if layer["bank"] == 0)
    rows[index] = f"{car} audio_emitter {idle} 0 .36 1 5 65 1 1 {suffix}".rstrip()
    rows[1:1] = ["resource " + uid for uid in sorted(ids)]
    inputs[WORLD] = ("\n".join(rows) + "\n").encode()
