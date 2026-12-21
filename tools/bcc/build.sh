#!/bin/bash
# Rebuild from the private, unchanged v34 archive. Keep each cook in its own directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
game=$(cd "$here/../.." && pwd)
: "${BLENDER:?Blender 4.5 binary}" "${VICE:?VICE source}" "${VICE_BUILD:?VICE release build}" "${TYLER:?Packed fitted actor .blend}" "${M3:?Original GLB}"
mkdir "${1:?New build directory}"
w=$(cd "$1" && pwd)
mkdir "$w/maps"
python "$here/scans.py" "$w/maps"
cp "$here/survey.json" "$w/"
python "$game/sources/brickell-exterior-review/restore.py" v34 --output "$w/source"
files=("$w"/source/v34/*.blend)
blender_run() {
    "$BLENDER" -b --factory-startup "$1" --python-exit-code 1 -P "$here/$2.py" -- "${@:3}"
}
"$BLENDER" -b --factory-startup --python-exit-code 1 -P "$here/check_merchandise.py"
blender_run "${files[0]}" model "$w/Brickell.blend"
blender_run "$w/Brickell.blend" footprints "$w"
python "$here/footprints.py" "$w"
blender_run "$w/Brickell.blend" audit "$w"
python "$here/audit.py" "$w"
blender_run "$w/Brickell.blend" avenue "$w"
python "$here/avenue.py" "$w"
blender_run "$TYLER" actor "$w/tyler"
"$BLENDER" -b --factory-startup --python-exit-code 1 -P "$here/rooms.py" -- "$w/maps"
python "$here/sky.py" "$w"
for mode in day night; do
    blender_run "$w/Brickell.blend" probes "--$mode" "$w/maps"
done
blender_run "$w/Brickell.blend" export "$w/mesh"
python "$here/fronts.py" "$w"
blender_run "$w/Brickell.blend" archive "$w"
blender_run "$w/Brickell.blend" verify_archive "$w"
python "$here/stage.py" "$w" "$VICE" "$M3"
python "$here/check_materials.py" "$w"
python "$here/check_crossings.py" "$w"
"$VICE_BUILD/tools/vice_cli/vice" project build "$w/stage/crashout.viceproj" > "$w/build.json"
python "$here/package.py" "$w" "$w/Brickell.app"
python "$here/check.py" "$w/build.json" "$VICE_BUILD/tools/render_reference/vice_render_reference" "$w/check" plazawalk courtfront king drive wings lobster ice cosmetics bags kit king-night lobster-night garden palms ribbon paint driver paving reflect paint-night terracedining sushi dinner arrival arrival-night crossing west seventh atrium north room gallery westinside hotel turn court oculus tailor stairs arcade promenade
python "$here/validate.py" "$w/check"
