"""Package the cooked internal build without altering content or renderer defaults."""
import json
import plistlib
from pathlib import Path
import subprocess
import sys

def package(build, app):
    if app.exists() or app.suffix!='.app':
        raise ValueError('Choose a new .app directory')
    source=Path(build['game_executable']).parent
    contents=app/'Contents'
    launcher=contents/'MacOS'/'Launch'
    launcher.parent.mkdir(parents=True)
    subprocess.run(['ditto',source,contents/'Resources'/'runtime'],check=True)
    launcher.write_text("""#!/bin/sh
cd "$(dirname "$0")/../Resources/runtime" || exit 1
export VICE_GAMEPLAY_WINDOW=1080p
export VICE_GAMEPLAY_RENDER_PROFILE=standard
export VICE_RUNTIME_HUD="${VICE_RUNTIME_HUD:-1}"
exec "$PWD/crashout" "$@"
""")
    launcher.chmod(0o755)
    (contents/'Info.plist').write_bytes(plistlib.dumps(dict(
        CFBundleName='CRASHOUT Brickell Internal',CFBundleExecutable='Launch',
        CFBundleIdentifier='com.pajic.crashout.brickell.internal',CFBundlePackageType='APPL',
        CFBundleVersion='1',NSHighResolutionCapable=True)))

if __name__=='__main__':
    package(json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]))
