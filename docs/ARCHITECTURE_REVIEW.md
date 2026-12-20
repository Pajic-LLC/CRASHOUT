# Brickell architecture comparison (visual QA only)

Use two static fictional-scene shots. This is a recognizability pass, not a map,
navigation test, layout survey, gameplay test, or showcase trailer. Do not add
route, door, access, security, or operations details. Keep native captures and
camera-plan evidence local/private. No graphics preset or production pin changes.

## Freeze the framing before native capture

| View | Fixed composition | Landmark masks |
| --- | --- | --- |
| `skyline` | Broad three-quarter streetscape. In frame: long canopy crest across a low podium, taller massing above, and a little stationary foreground to check that context was not replaced. Avoid a frontage-level doorway shot. | `canopy_silhouette`: skyline interface along a continuous, asymmetric broken profile; `podium_tower_separation`: stepped podium-to-tower boundary and slab rhythm; `foreground_context`: unchanged context (descriptive, not a required delta). |
| `gallery` | Wide, fictional single atrium image looking up enough to see sky slits between folded canopy blades. One elevated bridge spans its middle depth with foreground and upper-level edges visible. No circulation chain is represented. | `blade_sky_slits`: canopy/sky boundaries; `bridge_soffit`: distinguishable thin crossing and lower shadow; `layered_depth`: overlapping parapet/planter or balcony layers apart from the bridge. |

Start with dry daytime layout renders and a stable 47°–55° vertical FOV. An
art-only shot is ready when all semantic features (not paths or fixtures) have
sightlines in both old and new layout; do not select an angle based on favorable
delta or reuse the old ground-level tower glass close-up. For a revised canopy
outline, place the same mask around both silhouettes with margin, not just inside
the candidate. Use several coarse on-screen polygon vertices per feature. Masks
are normalized x/y from top left. Document why the features are visible and
freeze the exact JSON before running either native treatment; reuse it at night.
Don't alter after seeing the GPU result solely to improve metrics.

Plan shape: version 1 with a `views` object. For each named view supply
`camera` = `{position,rotation,field_of_view,near,far}` in composed VICE Y-up
space (quaternion xyzw, degrees), and `landmarks` = object keyed by the three
exact names above, each value a list of 3–20 distinct [x, y] vertices. The
room-only experiments previously used district-local camera definitions and
composition applied translation; do not apply the placement twice here.
This draft deliberately ships **no unverified numerical eye points or masks**.

## Exact native A/B

1. Check out the exact old/new art refs; use isolated staged builds and verify
   the build's source district each time. Make the **same** room/probe option
   choice for both (prefer them both off for architecture-only isolation), same
   game commit, same VICE exact diagnostic build/cooker and binary, same ambient
   sky pair, same resolution and render preset. Verify source refs against clean
   checkouts; they are recorded labels, not cryptographic checkout attestation.
2. `python tools/architecture_review.py check-plan --plan review.json`
3. Run this for each staged build with the same frozen plan and offscreen binary:
   ```sh
   python tools/architecture_review.py capture \
     --plan review.json --build /private/build.json --district /private/district.json \
     --capture /private/vice_reference_capture --output /private/evidence-old \
     --art-revision <full-art-SHA> --game-revision <full-game-SHA> \
     --engine-revision <full-engine-SHA>
   ```
4. `python tools/architecture_review.py compare --plan review.json --baseline /private/evidence-old --candidate /private/evidence-new --output /private/architecture-report.json`

Archive the four paired frames (two views × day/night), the frozen plan and
both receipts. Blank/tampered/missing frames, sky or pose drift, room/engine
configuration changes, and zero or off-target changes do not count. Day/night
and comparison metrics are pixel fingerprints/difference checks, not art
approval. For each required landmark, at least one sky must show >2 channel-code
difference over at least 0.1% of its mask; this only confirms there's something
to review. Look at both masks **and full frames** for shading errors, repeated
slabs, disconnected canopy fragments, bridge thickness, clipping, lost
silhouette and depth separation. Get visual review before promotion.
Offscreen timings are diagnostic; they aren't a framerate or speedup result.
