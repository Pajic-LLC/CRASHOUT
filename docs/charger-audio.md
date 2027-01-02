# Private Charger drive in Brickell City Centre

This optional stage uses the local VICE motor audio candidate
`2844dd3fd9915ccf6656d207d8f6751e9bc333e8` built on
`a245bd7b9d045abe390b09881c5469d3fa9ebb32`. The normal game and release lock
are unchanged. The model and recording stay in the local vehicle library.

1. Prepare the Brickell City Centre source stage following tools/bcc/README.md.
   Set BCC_STAGE to its stage directory containing game, assets and crashout.viceproj.
   Build the candidate with VICE tools and player enabled. Set VICE to the
   engine source path and VICE_BUILD to its build directory.
2. Set CRASHOUT_HELLCAT_LIBRARY to the existing Vehicles directory. The
   Incoming/dodge-charger-srt-2018/<sha256> directory must contain the original
   GLB and intake.json. The matching Audio/dodge-charger-srt-2018/<sha256>/Hellcat
   directory contains vehicle.json, bank.json and audio/*.wav. The converter
   checks the model digest and intake identity.
3. Use Python with NumPy and Pillow. Choose a fresh CHARGER_STAGE directory
   outside BCC_STAGE. Reuse it only for changes to the same car conversion.
   Start fresh after a map or engine update.

```sh
export CRASHOUT_HELLCAT_LIBRARY="$HOME/Developer/PajicAssets/Vehicles"
python3 tools/stage_charger.py "$BCC_STAGE" "$CHARGER_STAGE" "$VICE"
"$VICE_BUILD/tools/vice_cli/vice" project build "$CHARGER_STAGE/crashout.viceproj"
export VICE_GAMEPLAY_RESIDENCY=dense VICE_GAMEPLAY_RENDER_PROFILE=balanced
"$CHARGER_STAGE/.vice/build/development/crashout/crashout"
```

Check E to enter, Space plus W at rest to rev, W to launch and release to coast.
S brakes before reverse. L toggles lamps, 1 and 2 change time of day, and three
C presses select the cockpit. Verify glass from outside and inside. Check the
third brake light illuminates only while braking and the white pair on reverse.

The GLB material and node assignments are specific to the checked revision.
Imported glass uses approximate tint and transmission. The stock game controller
still drives the rigid body. The audio-only automatic estimates RPM independently
of the speed-dependent torque cap. Preserve the rights flags in vehicle.json.
