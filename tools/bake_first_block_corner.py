"""Bake texture maps for the authored First Block storefronts."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SIZE = (1536, 1280)
FINISHES = {
    "cream": ((174, 159, 136), .83),
    "sand": ((151, 124, 100), .84),
    "green": ((39, 62, 48), .68),
    "clay": ((148, 75, 52), .73),
    "maroon": ((91, 38, 34), .65),
    "navy": ((41, 55, 64), .62),
    "frame": ((55, 48, 42), .54),
    "paver": ((128, 118, 104), .9),
    "curb": ((166, 151, 106), .87),
    "iron": ((80, 76, 68), .69),
    "wood": ((107, 79, 51), .83),
    "glass": ((68, 82, 84), .25),
    "celadon": ((106, 130, 111), .34),
    "fern": ((65, 94, 80), .39),
    "grout": ((114, 102, 84), .92),
    "bronze": ((111, 83, 55), .48),
    "canvas": ((177, 164, 127), .89),
}
ROOM_FINISHES = {
    "limestone": ((164, 154, 129), .86),
    "oak": ((156, 118, 77), .63),
    "chalk": ((170, 180, 156), .85),
    "opal": ((216, 199, 164), .42),
    "vase": ((176, 178, 153), .32),
    "leaf": ((61, 94, 57), .67),
    "rose": ((173, 85, 107), .76),
    "pollen": ((201, 145, 72), .73),
    "ivory": ((223, 202, 169), .72),
}


def normal_map(relief, strength):
    dy, dx = np.gradient(relief)
    normals = np.stack((-dx * strength, dy * strength, np.ones_like(dx)), axis=-1)
    length = np.linalg.norm(normals, axis=-1, keepdims=True)
    return Image.fromarray(np.uint8(np.round((normals / length * .5 + .5) * 255)))


def bake(font_path):
    storefronts = json.loads((ROOT / "tools/compact-import/corner.json").read_text())
    color = Image.new("RGB", SIZE, (111, 100, 86))
    normal = Image.new("RGB", SIZE, (128, 128, 255))
    orm = Image.new("RGB", SIZE, (255, 214, 0))
    emission = Image.new("RGB", SIZE)
    rng = np.random.default_rng(41921)
    floral_rng = np.random.default_rng(51017)

    primary = ImageFont.truetype(str(font_path), 53)
    secondary = ImageFont.truetype(str(font_path), 18)
    print_tile = Image.new("RGB", (512, 512), (224, 211, 178))
    print_ink = ImageDraw.Draw(print_tile)
    print_ink.rectangle((21, 25, 490, 486), outline=(67, 83, 66), width=3)
    print_ink.ellipse((229, 80, 285, 136), fill=(175, 110, 69))
    print_ink.line((251, 283, 262, 148), fill=(60, 78, 57), width=13)
    for end in [(118,161),(143,121),(195,94),(294,96),(357,122),(394,164),(362,204)]:
        x, y = end
        print_ink.arc((min(x,262)-36,min(y,152)-28,max(x,262)+37,max(y,152)+43),
                      start=182 if x<262 else 209, end=342 if x<262 else 359,
                      fill=(60,78,57), width=10)
    print_ink.text((256, 352), "CAFÉ PALMA", (60, 78, 57), font=primary, anchor="mm")
    print_ink.text((256, 410), "CAFÉ CUBANO", (114, 84, 57), font=secondary, anchor="mm")
    color.paste(print_tile, (0, 0))
    for shop in storefronts:
        index = shop["shop"]
        x, y = 1024, index * 192
        background, _ = FINISHES[shop["sign"]]
        tile = Image.new("RGB", (512, 192), background)
        draw = ImageDraw.Draw(tile)
        draw.rectangle((12, 12, 499, 179), outline=(172, 140, 92), width=2)
        draw.text((256, 77), shop["name"], (240, 225, 194), font=primary, anchor="mm")
        draw.text((256, 130), shop["sub"], (220, 192, 151), font=secondary, anchor="mm")
        color.paste(tile, (x, y))

    menu = Image.new("RGB", (512, 256), (33, 38, 34))
    draw = ImageDraw.Draw(menu)
    title = ImageFont.truetype(str(font_path), 36)
    draw.rectangle((10, 10, 501, 245), outline=(148, 119, 71), width=2)
    draw.text((256, 53), "CAFÉ PALMA", (233, 211, 158), font=title, anchor="mm")
    for y, item, price in [(103, "CAFECITO", "2.00"), (132, "CORTADITO", "3.20"),
                           (161, "PASTELITO DE GUAYABA", "3.70"), (190, "TOSTADA", "3.50")]:
        draw.text((55, y), item, (215, 204, 174), font=secondary, anchor="lm")
        draw.text((453, y), price, (215, 204, 174), font=secondary, anchor="rm")
    color.paste(menu, (1024, 768))

    for index, (finish, (base, roughness)) in enumerate(FINISHES.items()):
        x, y = (index % 12) * 128, 1024 + (index // 12) * 128
        finish_rng = rng if index < 12 else floral_rng
        coarse = Image.fromarray(finish_rng.integers(0, 255, (12, 12), dtype=np.uint8))
        grit = finish_rng.normal(0, 1.5, (128, 128))
        mottle = (np.asarray(coarse.resize((128, 128), Image.Resampling.BICUBIC)) / 255.0 - .5)
        relief = grit + mottle * (10 if finish in {"cream", "sand", "paver", "curb"} else 4)
        tinted = np.clip(np.asarray(base)[None, None, :] + relief[:, :, None] * 2.3, 0, 255)
        color.paste(Image.fromarray(tinted.astype(np.uint8)), (x, y))
        if finish != "glass":
            normal.paste(normal_map(relief, .06), (x, y))
        metallic = 170 if finish == "bronze" else 100 if finish in {"iron", "glass"} else 0
        orm.paste((245, round(roughness * 255), metallic), (x, y, x + 128, y + 128))

    room_rng = np.random.default_rng(7760)
    for index, (finish, (base, roughness)) in enumerate(ROOM_FINISHES.items()):
        x, y = (index % 8) * 128, 640 + (index // 8) * 128
        shape = (14, 128) if finish == "oak" else (16, 16)
        coarse = Image.fromarray(room_rng.integers(0, 255, shape, dtype=np.uint8))
        mottle = np.asarray(coarse.resize((128, 128), Image.Resampling.BICUBIC)) / 255.0 - .5
        grit = room_rng.normal(0, .32 if finish in {"vase", "opal", "rose", "ivory"} else .9, (128, 128))
        relief = grit + mottle * (8 if finish in {"oak", "limestone", "chalk"} else 4)
        tinted = np.clip(np.asarray(base)[None, None, :] + relief[:, :, None] * 2.7, 0, 255)
        color.paste(Image.fromarray(tinted.astype(np.uint8)), (x, y))
        normal.paste(normal_map(relief, .035), (x, y))
        orm.paste((249, round(roughness * 255), 0), (x, y, x + 128, y + 128))
        if finish == "opal":
            emission.paste((229, 211, 179), (x, y, x + 128, y + 128))

    for key, image in {"color": color, "normal": normal, "orm": orm, "emission": emission}.items():
        image.save(ROOT / f"assets/images/corner-{key}.ppm")
    asphalt = Image.open(ROOT / "assets/images/asphalt.ppm").convert("L")
    asphalt = np.asarray(asphalt.resize((256, 256), Image.Resampling.LANCZOS), dtype=np.float32)
    worn = np.clip((asphalt - 57) / 80, 0.0, 1.0)
    worn = 182 + 62 * worn - np.maximum(rng.normal(0, 18, asphalt.shape), 0)
    Image.fromarray(np.uint8(np.clip(worn, 0, 255))).convert("RGB").save(ROOT / "assets/images/road-paint.ppm")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, default=Path("/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"))
    bake(parser.parse_args().font)
