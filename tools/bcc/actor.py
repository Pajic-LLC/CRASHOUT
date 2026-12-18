"""Re-cook the existing packed fitted Tyler without needing the portrait originals."""

from pathlib import Path
import bpy, sys, numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "character"))
import rig_exact_base as rig

out = Path(sys.argv[-1])
out.mkdir(exist_ok=True)
for part in ("face", "body", "shorts", "waistband"):
    image = bpy.data.images["Tyler | " + part]
    w, h = image.size
    data = np.empty(w * h * 4, np.float32)
    image.pixels.foreach_get(data)
    x = data.reshape(h, w, 4)[::-1, :, :3].clip(0, 1)
    rgb = np.where(x < 0.0031308, 12.92 * x, 1.055 * x ** (1 / 2.4) - 0.055)
    (out / (part + ".ppm")).write_bytes(
        f"P6\n{w} {h}\n255\n".encode() + (rgb * 255 + 0.5).astype("uint8").tobytes()
    )
rig.PARTS = [
    (
        key,
        prefix,
        (
            (1, 1, 1)
            if key in ("face", "body", "shorts", "waistband")
            else (0.375, 0.179, 0.109) if key == "neck" else color
        ),
        mat,
    )
    for key, prefix, color, mat in rig.PARTS
]
rig.cook(out, coupe=True)
