"""Compose the neutral Hialeah district with CRASHOUT's native gameplay World."""
import hashlib
import json
from math import cos, sin, tan
from pathlib import Path
import subprocess
from uuid import UUID, uuid5

from arcade_population import world_rows

PROJECT_ID = 'c9000000-0000-4000-8000-000000002329'
FIRST_BLOCK = 'assets/worlds/first_block.vworld'


def ident(number):
    return f'c9000000-0000-4000-8000-{number:012x}'


def numbers(values):
    return ' '.join(f'{value:.9g}' for value in values)


def placement(identifier, pose, components):
    return (f'entity {identifier} spatial {numbers(pose["position"])} 1 '
            f'transform {numbers(pose["rotation"] + pose["scale"])} {components}')


def arcade_world(world, data):
    if (data['schema'], data['version']) != ('vice.district', 1):
        raise ValueError('Unsupported Brickell district schema')
    sky = data['sky_profiles']['clear']
    namespace = UUID(data['id'])
    # Start at the public approach, facing along the gallery. The regular game
    # camera reconstructs its yaw, pitch and distance from this World pose.
    position = (-.55, .025, 11.1)
    distance, pitch = 3.15, .11
    active = []
    resources = set(data['resources']) | {sky, data['sky_profiles']['night']} | {ident(n) for n in range(8400,8406)}
    for line in world.splitlines():
        words = line.split()
        if not words:
            continue
        if words[0] == 'resource':
            resources.add(words[1])
        elif words[0] == 'entity':
            identifier = words[1]
            number = int(identifier.rsplit('-', 1)[1], 16) if identifier.startswith('c900') else None
            if number in (6, 7, 10, 11, 12, 13, 14) or (number is not None and number >= 20000):
                continue
            if number == 1:
                words[3:6] = numbers(position).split()
                words[7:7] = 'transform 0 1 0 0 1 1 1'.split()
                words.extend(f'audio_emitter {ident(8400)} 0 .40 1 2.1 16 0 0'.split())
            elif number == 4:
                words[3:6] = numbers((position[0], position[1]+1.2+distance*tan(pitch),
                                      position[2]+distance)).split()
                words[8:12] = numbers((-sin(pitch/2), 0, 0, cos(pitch/2))).split()
                words[17:20] = ['56', '.05', '250']
                words.extend(['resource', 'sky_environment', sky])
            elif number in (2, 620):
                # The district's collidable avenue runs east-west. Keep the
                # front assembly and its joint aligned with the chassis.
                transform = 'transform 0 .707106781 0 .707106781 1 1 1'.split()
                words[3:6] = ['4.3' if number == 2 else '6.18', '.72', '14.5']
                words[7:7] = transform
                if number == 2:
                    words.extend(f'audio_emitter {ident(8405)} 0 .08 1 2 38 1 1'.split())
            elif number == 3:
                words[3:6] = ['-6.1', '0', '-8.1']
            elif words[2] == 'spatial' and number is not None and (
                600 <= number <= 605 or 700 <= number < 800
            ):
                offsets = (position[0] + 5, position[1], position[2])
                words[3:6] = numbers(float(value) + offset for value, offset
                                     in zip(words[3:6], offsets, strict=True)).split()
                if number in (601, 604) and 'resource' in words:
                    words = words[:words.index('resource')]
            active.append(' '.join(words))
        else:
            active.append(line)
    for record in data['entities']:
        components = record['components']
        if 'daytime_material' in record:
            components = components.replace(record['night_material'],record['daytime_material'])
        if is_transit_light(record):
            words = components.split()
            words[5] = f"{record['pose']['intensity']*.18:.9g}"
            components = ' '.join(words)
        active.append(placement(record['id'], record['pose'], components))
    for name, pose in data['colliders'].items():
        identifier = uuid5(namespace, 'collision/' + name)
        active.append(placement(identifier, pose,
                      'rigid_box static .5 .5 .5 0 0 0 0 0 0 1 0 discrete solid'))
    for number, sound, point, gain, span in (
        (8410,8401,(1.2,1.6,-5.8),.36,27),
        (8411,8402,(9.35,1.25,-1.4),.49,17),
    ):
        active.append(f'entity {ident(number)} spatial {numbers(point)} 1 '
                      f'audio_emitter {ident(sound)} 0 {gain} 1 5 {span} 1 1')
    for number,sound in ((8420,8403),(8421,8404),(8422,8408),(8423,8409)):
        resources.add(ident(sound))
        active.append(f'entity {ident(number)} spatial 4.68 .93 14.5 1 '
                      f'transform 0 0 0 1 .012 .012 .012 resource render_mesh {ident(1008)} '
                      f'audio_emitter {ident(sound)} 0 0 1 4 22 0 1')
    east_promenade = "East Promenade main public floor" in data["colliders"]
    if east_promenade:
        resources.add(ident(8407))
        active.append(f"entity {ident(8412)} spatial 29.06 1.08 -3.61 1 "
                      f"audio_emitter {ident(8407)} 0 .60 1 2.4 11 1 1")
    expanded = "Transit block main footway" in data["colliders"]
    for row in world_rows(east_promenade, expanded):
        if row.startswith('resource '):
            resources.add(row.split()[1])
        else:
            active.append(row)
    for node in (5, 6):
        mesh = f"89000000-0000-4000-8000-{node+1:06x}000834"
        part = f"e9000000-0000-4000-8000-{node+1:06x}000001"
        active.append(f"entity {part} spatial 0 0 0 1 rig_part {ident(1)} {node} "
                      f"resource render_mesh {mesh} resource render_material {ident(40005)}")
        resources.add(mesh)
    # Visible roadworks barriers close the two block ends. The opposite footway
    # has a supporting slab under the authored street furniture.
    road_ends = ((8430,-31.5),) if expanded else ((8430,-31.5),(8431,31.5))
    for number,x in road_ends:
        active.append(f'entity {ident(number)} spatial {x} .40 16 1 '
                      f'transform 0 .707106781 0 .707106781 11 .93 .60 '
                      'rigid_box static .5 .5 .5 0 0 0 0 0 0 1 0 discrete solid '
                      f'resource render_mesh {ident(1008)}')
    active.append(f'entity {ident(8432)} spatial 0 -.27 23 1 '
                  'transform 0 0 0 1 65 .54 2 '
                  'rigid_box static .5 .5 .5 0 0 0 0 0 0 1 0 discrete solid')
    resources.add(ident(1008))
    active[1:1] = [f'resource {identifier}' for identifier in sorted(resources)]
    return '\n'.join(active) + '\n'


GLASS_QA_ENGINE = '2e4c78a61fb61e791f6bd514d299dd9b63a72c34'
GLASS_QA_SHADER_SHA256 = '71ea0694e3a74633f25bb2e48c8e0340d5a0310fb10e3c7c7d58a4f287b874a4'


def glass_qa_shader(source, vice):
    """Resolve a deliberately isolated, exact engine source and shader handoff."""
    source = source.resolve(strict=True)
    head = subprocess.check_output(['git', '-C', source, 'rev-parse', 'HEAD'], text=True).strip()
    if head != GLASS_QA_ENGINE:
        raise ValueError(f'Glass QA requires engine {GLASS_QA_ENGINE}, got {head}')
    if subprocess.run(['git', '-C', source, 'diff', '--quiet', 'HEAD', '--']).returncode:
        raise ValueError('Glass QA requires an unchanged engine checkout')
    for parent in vice.resolve(strict=True).parents:
        cache = parent / 'CMakeCache.txt'
        if cache.is_file():
            lines = cache.read_text(encoding='utf-8').splitlines()
            homes = [row.split('=', 1)[1] for row in lines
                     if row.startswith('CMAKE_HOME_DIRECTORY:INTERNAL=')]
            if len(homes) != 1 or Path(homes[0]).resolve() != source:
                raise ValueError('Glass QA CLI was configured from a different engine source')
            break
    else:
        raise ValueError('Glass QA requires a fresh CMake build of the exact engine checkout')
    candidate = (source/'assets/shaders/vice_surface_v3.hlsl').read_bytes()
    if hashlib.sha256(candidate).hexdigest() != GLASS_QA_SHADER_SHA256:
        raise ValueError('Glass QA shader source does not match the reviewed SHA-256')
    return candidate


def district_shader(name, source, *, qa_shader=None):
    """Upgrade known legacy VICE shaders. Never silently replace custom artwork."""
    pins = json.loads((Path(__file__).resolve().parents[1]/'vice.lock.json').read_text())['district_shaders']
    if name == 'vice_surface_v3.hlsl' and qa_shader is not None:
        if (hashlib.sha256(qa_shader).hexdigest() != GLASS_QA_SHADER_SHA256 or source != qa_shader):
            raise ValueError('Unreviewed glass QA surface shader in district bundle')
        return qa_shader
    pin = pins.get(name)
    if not pin:
        return source
    approved = (Path(__file__).parent/'brickell_shaders'/name).read_bytes()
    if hashlib.sha256(approved).hexdigest() != pin['sha256']:
        raise ValueError(f"Modified pinned shader {name}")
    if source != approved and hashlib.sha256(source).hexdigest() not in pin['migrate_from']:
        raise ValueError(f"Unreviewed district shader {name}. Review it against vice.lock.json before cooking.")
    return approved


def add_district(inputs, bundle, *, qa_shader=None):
    manifest = bundle / 'district.json'
    assets = bundle / 'runtime-assets'
    district = json.loads(manifest.read_text())
    materials = district['named_materials']
    if not materials or len(set(materials.values())) != len(materials):
        raise ValueError("Brickell's material names must have distinct VICE resource IDs")
    shader_path = assets/'shaders/vice_surface_v3.hlsl'
    if qa_shader is not None and (not shader_path.is_file() or shader_path.is_symlink()):
        raise ValueError('Glass QA bundle lacks its regular surface shader source')
    for file in sorted(assets.rglob('*')):
        if file.is_file() and not file.is_symlink():
            relative = file.relative_to(assets).as_posix()
            source = file.read_bytes()
            if file.parent == assets/'shaders':
                source = district_shader(file.name, source, qa_shader=qa_shader)
            inputs['assets/' + relative] = source
    inputs['game/brickell_lighting_bindings.hpp'] = lighting_bindings(district).encode()
    inputs[FIRST_BLOCK] = arcade_world(inputs[FIRST_BLOCK].decode(), district).encode()
    manifest = inputs['crashout.viceproj'].decode().splitlines()
    manifest[1:3] = [f'id {PROJECT_ID}', 'name "CRASHOUT Brickell Arcade"']
    manifest[3] = 'game_name "CRASHOUT | Brickell Arcade | WASD move | RMB orbit | C camera | 1 Day | 2 Night"'
    inputs['crashout.viceproj'] = ('\n'.join(manifest) + '\n').encode()


def is_transit_light(record):
    return record.get('profile') == 'after_dark'


def lighting_bindings(data):
    def cpp_id(value):
        return 'EntityId{{' + ', '.join(str(part) for part in UUID(value).bytes) + '}}'

    def vector(values):
        return '{' + ', '.join(f'{part:.8e}F' for part in values) + '}'

    def light(row):
        pose = row['pose']
        return '{' + ', '.join((
            cpp_id(row['id']), vector(pose['rotation']), vector(pose['color']),
            f"{pose['intensity']:.8e}F",
        )) + '}'

    sun, = (row for row in data['entities'] if row['kind'] == 'SUN')
    night_lights = [light(row) for row in data['entities'] if is_transit_light(row)]
    windows = ['{' + ', '.join(cpp_id(row[key]) for key in ('id','daytime_material','night_material')) + '}'
               for row in data['entities'] if 'daytime_material' in row]
    return '\n'.join((
        'namespace brickell_lighting {',
        'struct Light { EntityId entity; float rotation[4]; Vector3 color; float intensity; };',
        'struct Window { EntityId entity, daytime, after_dark; };',
        f"constexpr bool transit = {str('Transit block main footway' in data['colliders']).lower()};",
        f"constexpr auto day = {cpp_id(data['sky_profiles']['clear'])};",
        f"constexpr auto night = {cpp_id(data['sky_profiles']['night'])};",
        f'constexpr Light sun = {light(sun)};',
        f'constexpr std::array<Light, {len(night_lights)}> lamps{{{{' + ', '.join(night_lights) + '}};',
        f'constexpr std::array<Window, {len(windows)}> windows{{{{' + ', '.join(windows) + '}};',
        '}',
    )) + '\n'
