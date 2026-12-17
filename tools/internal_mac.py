"""Package the cooked internal build without altering content or renderer defaults."""
import json
import plistlib
import shlex
from pathlib import Path
import subprocess
import sys

def package(build, app):
    profiles=('interleaved','quarter')
    if app.exists() or app.suffix!='.app' or any(app.with_suffix(f'.{name}.command').exists() for name in profiles):
        raise ValueError('Choose a new .app directory')
    source=Path(build['game_executable']).parent
    contents=app/'Contents'
    launcher=contents/'MacOS'/'Launch'
    launcher.parent.mkdir(parents=True)
    subprocess.run(['ditto',source,contents/'Resources'/'runtime'],check=True)
    launcher.write_text("""#!/bin/sh
cd "$(dirname "$0")/../Resources/runtime" || exit 1
export VICE_GAMEPLAY_WINDOW=1080p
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
    package(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
