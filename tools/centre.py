"""Compose the fitted actor without inheriting node references from the legacy rig."""

from brickell import FIRST_BLOCK, ident


def install(inputs, stage, wear):
    hidden = {ident(8655): "hair", ident(8657): "studs", ident(8658): "shirt"}
    removed = {ident(n) for n in [*range(600, 606), *range(700, 812), 880, 881]}
    rows = []
    for line in inputs[FIRST_BLOCK].decode().splitlines():
        w = line.split()
        if line.startswith(
            ("entity e9000000-", "resource 89000000-")
        ) or line == "resource " + ident(2100):
            continue
        if removed.intersection(w):
            continue
        rows.append(
            line.replace("animation " + ident(2100), "animation " + ident(8600))
        )
    for key in list(inputs):
        if key.startswith("assets/character/protagonist/"):
            del inputs[key]
    for file in stage.iterdir():
        if file.suffix in (".vmesh", ".vrig", ".vmat"):
            inputs["assets/character/centre/" + file.name] = file.read_bytes()
    resources = []
    parts = []
    for line in (stage / "bindings.txt").read_text().splitlines():
        if line.startswith("resource "):
            resources.append(line)
            continue
        if (slot := hidden.get(line.split()[1])) and slot not in wear:
            continue
        parts.append(line)
    # Do not tint the independent shirt or neck materials with the garment/body maps.
    for i, (name, node) in enumerate([("body", 0), ("shorts", 3), ("waistband", 4)]):
        tex = ident(8750 + i)
        mat = ident(8760 + i)
        inputs[f"assets/images/centre-{name}.ppm"] = (
            stage / (name + ".ppm")
        ).read_bytes()
        inputs[f"assets/textures/centre-{name}.vtex"] = (
            f'vice-texture-source 1\nid {tex}\nimage "images/centre-{name}.ppm"\ncolor_space srgb\n'.encode()
        )
        source = (
            (stage / "tyler-skin.vmat")
            .read_text()
            .replace(ident(8680), mat)
            .replace(ident(45000), tex)
        )
        inputs[f"assets/materials/centre-{name}.vmat"] = source.encode()
        resources.append("resource " + mat)
        parts = [
            (
                line.rsplit(" ", 1)[0] + " " + mat
                if line.startswith("entity " + ident(8650 + node) + " ")
                else line
            )
            for line in parts
        ]
    inputs["assets/images/face-albedo.ppm"] = (stage / "face.ppm").read_bytes()
    # Runtime changes use material IDs only. The skinned meshes stay bound.
    inputs["game/centre_wardrobe.hpp"] = (
        f'constexpr bool has_hair = {str("hair" in wear).lower()};\n'
        f'constexpr bool has_studs = {str("studs" in wear).lower()};\n'
    ).encode()
    for name, number, path, base, tint in [
        ("espresso", 8770, "character/centre/tyler-hair", 8682, "0.18 0.13 0.115"),
        ("indigo", 8771, "materials/centre-shorts", 8761, "0.72 0.13 0.62"),
        ("gold", 8772, "character/centre/tyler-studs", 8683, "1 0.58 0.17"),
    ]:
        original = inputs["assets/" + path + ".vmat"].decode()
        variant = original.replace(ident(base), ident(number)).replace(
            "base_color 1 1 1 1", "base_color " + tint + " 1"
        )
        inputs[f"assets/materials/centre-{name}.vmat"] = variant.encode()
        resources.append("resource " + ident(number))
    rows[1:1] = resources
    inputs[FIRST_BLOCK] = ("\n".join(rows + parts) + "\n").encode()
