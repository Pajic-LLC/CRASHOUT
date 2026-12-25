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
