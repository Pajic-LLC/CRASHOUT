"""Physical repeat in metres, VICE perceptual roughness factor and tangent normal gain."""

SURFACES = {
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
    "oak": "deck",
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
        key = "fabric" if k.startswith("cloth_") else KEYS.get(k, k)
        if key not in SURFACES:
            continue
        name, w, h, rough, power = SURFACES[key]
        nt = m.node_tree
        b = nt.nodes.get("Principled BSDF")
        m["surface"] = key
        m["tint"] = list(
            {
                "oak": (0.83, 0.586, 0.332),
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

        if k.startswith("cloth_"):
            m["tint"] = [min(1.0, c * 1.31) for c in m.diffuse_color[:3]]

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
