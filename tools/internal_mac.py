"""Package the cooked internal build without altering content or renderer defaults."""
import argparse
import shutil
import json
import plistlib
import shlex
from pathlib import Path
import subprocess

def package(build, app, *, centre_plan=None, dense_residency=False):
    profiles=('interleaved','quarter')
    if app.exists() or app.suffix!='.app' or any(app.with_suffix(f'.{name}.command').exists() for name in profiles):
        raise ValueError('Choose a new .app directory')
    source=Path(build['game_executable']).parent
    contents=app/'Contents'
    launcher=contents/'MacOS'/'Launch'
    launcher.parent.mkdir(parents=True)
    subprocess.run(['ditto',source,contents/'Resources'/'runtime'],check=True)
    if centre_plan is not None:
        credits = Path(__file__).resolve().parents[1] / 'docs' / 'CENTRE.md'
        shutil.copyfile(credits, contents / 'Resources' / 'SceneCredits.md')
        shutil.copyfile(centre_plan, contents / 'Resources' / 'centre-plan.json')
    residency = 'export VICE_GAMEPLAY_RESIDENCY="${VICE_GAMEPLAY_RESIDENCY:-dense}"\n' if dense_residency else ''
    launcher.write_text("""#!/bin/sh
cd "$(dirname "$0")/../Resources/runtime" || exit 1
""" + residency + """export VICE_GAMEPLAY_WINDOW=1080p
export VICE_GAMEPLAY_RENDER_PROFILE="${VICE_GAMEPLAY_RENDER_PROFILE:-standard}"
export VICE_RUNTIME_HUD="${VICE_RUNTIME_HUD:-1}"
exec "$PWD/crashout" "$@"
""")
    launcher.chmod(0o755)
    # Share the full-resolution runtime between all launchers.
    for name in profiles:
        shortcut=app.with_suffix(f'.{name}.command')
        with shortcut.open('x') as stream:
            stream.write('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\n'
                         f'export VICE_GAMEPLAY_RENDER_PROFILE={name}\n'
                         'exec '+shlex.quote('./'+app.name+'/Contents/MacOS/Launch')+' "$@"\n')
        shortcut.chmod(0o755)
    (contents/'Info.plist').write_bytes(plistlib.dumps(dict(
        CFBundleName='CRASHOUT Brickell Internal',CFBundleExecutable='Launch',
        CFBundleIdentifier='com.pajic.crashout.brickell.internal',CFBundlePackageType='APPL',
        CFBundleVersion='1',NSHighResolutionCapable=True)))

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build', type=Path)
    parser.add_argument('app', type=Path)
    parser.add_argument('--centre-plan', type=Path, help='Include Brickell credits and ODbL map data')
    args = parser.parse_args()
    package(json.loads(args.build.read_text()), args.app, centre_plan=args.centre_plan)
