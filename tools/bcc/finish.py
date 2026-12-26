"""Physical repeat in metres, VICE perceptual roughness factor and tangent normal gain."""

SURFACES = {
    "jersey": ("cotton_jersey", 0.495, 0.495, 0.94, 0.43),
    "twill": ("denim_fabric", 0.538, 0.538, 0.92, 0.41),
    "suiting": ("poly_wool_herringbone", 0.578, 0.59, 0.91, 0.44),
    "leather": ("leather_white", 0.412, 0.412, 0.77, 0.37),
    "oak": ("white_oak_veneer", 1.34, 1.34, 0.83, 0.49),
    "terrazzo": ("terrazzo_tiles", 2.48, 2.48, 1.0, 0.26),
    "deck": ("fine_grained_wood", 1.82, 1.82, 0.76, 0.46),
    "stucco": ("white_stucco_02", 2.74, 2.74, 0.91, 0.51),
    "bark": ("bark_platanus", 1.6, 1.6, 0.94, 0.71),
    "soil": ("wood_chips", 1.25, 1.25, 0.96, 0.82),
    "fabric": ("rough_linen", 0.84, 0.84, 0.89, 0.34),
    "paving": ("concrete_pavement_02", 3.2, 3.2, 0.88, 0.48),
    "gallery": ("grey_tiles", 2.65, 2.65, 0.63, 0.33),
    "basalt": ("granite_tile", 3.2, 3.2, 0.53, 0.28),
    "stone": ("granite_tile_04", 2.9, 2.9, 0.72, 0.36),
    "walnut": ("rosewood_veneer_02", 2.12, 1.26, 0.72, 0.42),
    "vein": ("marble_01", 3.2, 3.2, 0.51, 0.21),
    "cement": ("brushed_concrete_03", 3, 3, 0.92, 0.48),
}
KEYS = {
    "oxide": "cement",
    "oxide light": "cement",
    "oxide shade": "cement",
    "sand": "paving",
    "pearl": "stone",
    "teak": "walnut",
    "ipe": "deck",
    "merbau": "deck",
    "awning": "fabric",
    "cotton": "fabric",
    "oyster": "fabric",
    "blush": "stucco",
    "denim": "stucco",
    "marine": "stucco",
    "burgundy": "stucco",
    "saffron": "stucco",
    "ceramic": "stucco",
    "oxblood": "fabric",
    "celadon": "fabric",
    "chalk": "cement",
    "shell": "cement",
}


def install(folder, palette, material):
    import bpy

    # The packed source retains the same material inputs as the game.
    for k in SURFACES:
        if k not in palette:
            material(k, (0.79, 0.78, 0.77))
    for k, m in palette.items():
        key = KEYS.get(k, k)
        if k.startswith("hide_"):
            key = "leather"
        if k.startswith("cloth_"):
            shade = k[6:]
            key = (
                "twill"
                if shade == "denim"
                else (
                    "suiting"
                    if shade in ("camel", "mocha", "carbon", "iron")
                    else (
                        "jersey"
                        if shade
                        in ("cotton", "olive", "oyster", "chalk", "celadon", "burgundy")
                        else "fabric"
                    )
                )
            )
        if key not in SURFACES:
            continue
        name, w, h, rough, power = SURFACES[key]
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        m["surface"] = key
        m["tint"] = list(
            {
                "oak": (1.0, 0.949, 0.829),
                "oxide": (0.72, 0.321, 0.254),
                "oxide light": (0.76, 0.348, 0.29),
                "oxide shade": (0.645, 0.28, 0.238),
                "sand": (0.99, 0.891, 0.78),
                "pearl": (0.97, 0.941, 0.89),
                "bark": (0.51, 0.46, 0.37),
                "soil": (0.37, 0.32, 0.29),
                "deck": (0.105, 0.042, 0.024),
                "ipe": (0.128, 0.051, 0.03),
                "merbau": (0.161, 0.072, 0.039),
                "awning": (1, 0.79, 0.58),
                "cotton": (0.98, 0.94, 0.89),
                "oyster": (0.76, 0.76, 0.71),
                "oxblood": (0.39, 0.033, 0.021),
                "celadon": (0.045, 0.19, 0.13),
                "ceramic": (0.88, 0.92, 0.99),
                "denim": (0.035, 0.058, 0.12),
                "blush": (0.98, 0.71, 0.64),
                "marine": (0.056, 0.25, 0.39),
                "saffron": (1, 0.65, 0.083),
                "burgundy": (0.46, 0.045, 0.06),
                "chalk": (1, 1, 1),
                "shell": (0.813, 0.832, 0.86),
            }.get(k, (0.96, 0.95, 0.94))
        )

        if k.startswith(("cloth_", "hide_")):
            m["tint"] = [
                min(1.0, c * (2.32 if key in ("suiting", "leather") else 1.48))
                for c in m.diffuse_color[:3]
            ]
            if key == "twill":
                m["tint"] = [0.52, 0.595, 0.705]

        def node(kind, x, y):
            n = nt.nodes.new("ShaderNode" + kind)
            n.location = (x, y)
            return n

        geo = node("NewGeometry", -1320, 260)
        scale = node("VectorMath", -1120, 240)
        scale.operation = "MULTIPLY"
        scale.inputs[1].default_value = (1 / w, 1 / w, 1 / h)
        nt.links.new(geo.outputs["Position"], scale.inputs[0])
        for j, channel in enumerate(["Diffuse", "Rough", "nor_gl"]):
            im = bpy.data.images.load(
                str(folder / (name + "-" + channel + ".jpg")), check_existing=True
            )
            if channel != "Diffuse":
                im.colorspace_settings.name = "Non-Color"
            if not im.packed_file:
                im.pack()
            tex = node("TexImage", -850, 400 - 330 * j)
            tex.image = im
            tex.projection = "BOX"
            nt.links.new(scale.outputs[0], tex.inputs["Vector"])
            if j == 0:
                mix = node("MixRGB", -445, 425)
                mix.blend_type = "MULTIPLY"
                mix.inputs[0].default_value = 1
                mix.inputs[2].default_value = (*m["tint"], 1)
                nt.links.new(tex.outputs[0], mix.inputs[1])
                nt.links.new(mix.outputs[0], b.inputs[0])
            if j == 1:
                fac = node("Math", -385, 82)
                fac.operation = "MULTIPLY"
                fac.inputs[1].default_value = rough
                nt.links.new(tex.outputs[0], fac.inputs[0])
                nt.links.new(fac.outputs[0], b.inputs["Roughness"])
                bump = node("Bump", -374, -192)
                bump.inputs["Strength"].default_value = power
                bump.inputs["Distance"].default_value = 0.008
                nt.links.new(tex.outputs[0], bump.inputs["Height"])
                nt.links.new(bump.outputs[0], b.inputs["Normal"])
