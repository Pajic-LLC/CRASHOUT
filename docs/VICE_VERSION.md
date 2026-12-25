# Verify the latest approved VICE engine version

The immutable full game lock revision remains the checkout/build identity. On a reviewed versioned release, the game lock includes canonical `engine_version` (X.Y.Z), matching VICE's validated schema-2 channel. Existing unversioned locks remain compatible with development and old builds; they do not validate a newly versioned release.

Before stable adoption, verify the freshly fetched official VICE main contains the approved release:
```sh
python tools/bootstrap.py --directory /path/to/dedicated-dependency --verify-validated
```
This is a read-only publication/pin check (no checkout or engine build). It fetches official VICE main and verifies main ancestry and the exact SHA/version pair in the validated channel; a null/unpublished, malformed, stale or mismatched channel fails. Building still uses the game's exact lock and the ordinary native Mac/Windows test gates.

For a DEV candidate, assert the proposed version and exact publication ancestry with:
```sh
python tools/bootstrap.py --directory /path/to/dedicated-dependency --verify-published --expect-engine-version X.Y.Z
```
The normal game workflows and native compile/cook and save/restart remain required. A manual consumer workflow may require the validated target before a stable promotion. No newer engine version is inferred from a source-only commit or tag.

## Keep stock Brickell shaders synchronized

`tools/brickell_shaders` and `assets/shaders/vice_surface_v3.hlsl` contain compatibility snapshots for the two upstream-owned stock shaders, not a second engine implementation. A versioned pin verifies the exact official Git object at its revision, all three local snapshot bytes and lock hashes, including during bootstrap. The normal game and district builds check the CLI’s configured CMake source checkout and exact stock shader bytes (the separate isolated historical glass QA path is unchanged). This is a source association guard, not proof the supplied executable was rebuilt; the clean normal bootstrap and native checks remain authoritative. Unknown custom district sources remain rejected.

After the next exact official VICE main passes its required hosted CI, prepare a clean review candidate (not live lock changes):

```sh
python tools/engine_shader_sync.py --vice-checkout /fresh/official/VICE --expected-main-sha FULL_SHA --proposed-engine-version X.Y.Z --prepare /new/review/directory
```

Review and stage its lock and three generated shader snapshots together. The preparation retains earlier explicitly approved migration hashes and adds the preceding exact stock snapshot hashes (including the previously verified historical First Block surface); it neither edits the repository nor admits new unreviewed district materials. Run normal native consumer checks and private actual Brickell visual comparisons before promotion. Repeating the process is required for future versioned engine updates. The historical unversioned main remains unchanged pending a validated new release; this proposed source candidate itself requires the newest shared gameplay/radio/lamp SDK. Do not build or publish it against that obsolete lock.
