# CRASHOUT showcase quality gate

Updated November 30, 2026

Before CRASHOUT expands toward its full city, systems and narrative scope, it must
first prove that the game can look and feel exceptional in one tiny playable area.

This is a deliberate production strategy, not a reduction of the long-term game
vision in `PRODUCT_SCOPE.md`.

## The gate

Build one small showcase around Tyler and his car before scaling outward.

Judge the original CRASHOUT scene in native gameplay against the level of
visual fidelity visible in Rockstar’s official gallery. Evaluate character
motion and close-up materials independently in the running build.
[Rockstar’s GTA VI screenshot gallery](https://www.rockstargames.com/VI/media/screenshots)

The target experience is:

- Tyler is already seated naturally in his car during a school break or equivalent
  ordinary-life moment.
- The car interior holds up at close range.
- Radio/music plays through convincing cabin audio.
- Exterior ambience is clearly distinct from the enclosed cabin.
- Tyler can look around naturally.
- The car feels convincing to drive, brake, steer and park.
- Wheel and suspension presentation agree with the physics.
- One compact South Florida-inspired block feels authored rather than procedural or
  placeholder.
- One intersection, accessible interiors, vehicles, pedestrians and regionally
  grounded landscaping all belong to the same street.
- The same block holds up in direct sun, overcast, rain, sunset and nighttime.
- The native playable build should be something worth showing without apologizing
  that it is an engine prototype.

The point is to prove the visual, physical and sensory ceiling first.

## Why this comes before expansion

Do not build a large amount of CRASHOUT content and only later discover that VICE
cannot meet the desired rendering, animation, audio, camera or vehicle-quality bar.

One block is enough to expose those risks early.

If this showcase cannot look exceptional, fix the engine, production pipeline or
art integration before building more game around the weakness.

Once the showcase passes, use it as the quality baseline for expansion into the
broader CRASHOUT vision.

## What passing means

The gate passes when the same native game build can convincingly demonstrate:

1. Tyler seated in the authored car with production-quality pose and presentation.
2. Close-range interior materials, glass, lighting and reflections.
3. Radio/music and believable cabin/exterior audio transitions.
4. Stable seated and driving cameras.
5. Convincing steering, braking, suspension and road feedback.
6. A short drive around one coherent authored block.
7. Daytime presentation that feels like contemporary South Florida rather than a
   generic engine demo.
8. Night presentation with believable street/building/vehicle lighting, readable
   dark values, stable exposure and reflections.
9. No obvious placeholder presentation in the hero route.
10. Repeatable native Runtime playback through the normal CRASHOUT + VICE project
    path.

The current First Block is the starting point. Passing functional tests
establishes playability. The visual gate remains open.

## Visual acceptance

Capture the same street-level and elevated views in direct sunlight, overcast,
rain, sunset and nighttime. Include the sidewalk-to-storefront route, a
walkaround of the hero car, the driver’s seat and a character close-up. Use
the running game and keep the camera, resolution and graphics settings
recorded for comparisons. Rain needs plausible wet materials, reflections and
runoff at this scale. Covered spaces and overcast scenes still need convincing
contact shadows.

- The street reads as contemporary South Florida through architecture,
  infrastructure, planting, signs and activity. Businesses need different
  entrances, façades, interiors and ways of occupying the sidewalk.
- Cars, characters, vegetation and buildings share the same illumination.
  Contact shadows ground objects. Glass, paint, rubber, fabric, skin and
  concrete each respond distinctly to moving light and camera angles.
- Lighting, atmosphere, reflections and exposure hold up as the player moves
  in and out of the car and between street and interior. Use optional
  post-processing for effects such as vignette, grain or motion blur.
- Review driving, walking, camera turns and transitions in motion. Record LOD
  stability, streaming, foliage and character motion, reflections, temporal
  artifacts and frame pacing on the target hardware. A still frame can
  establish the look of one view under one set of conditions.

## Current evidence

The daylight build has a matched street-level before and after and an elevated
view. It shows separation between direct sunlight and skylight, with visible
cast shadows from the palms, parked cars and street fixtures. Median native
render time was 39.6 ms at 1280 × 720 on the Apple M2 Pro used for this capture.

Four storefronts have modeled interiors and transmissive glazing. Two captured
daylight reflection probes give street-facing glass and the hatchback local
reflection detail. The hatchback has a separate clearcoat lobe. These probes
capture static surroundings at one time of day.

Luna Floral has a recessed walk-in entrance with a bronze threshold, beveled
glazed tiles, and a striped canvas canopy. The material atlas includes separate
color, normal, and roughness responses for tile, bronze, grout, and canvas.
Matched native daylight frames show the frontage before and after. In native
play, Tyler crossed the threshold and stood on the shop floor. Walking toward
the adjoining display window stopped him outside. The packaged level passed
all 19 gameplay smoke checks.
The same frontage camera was also captured in rain and with the `night-beam`
preset. At 1280 × 720 on the M2 Pro, the two short stationary samples had
median frame times of 40.86 ms and 41.12 ms, respectively, with ray-traced
shadows active.

Luna Floral's interior includes molded counter ribs, tiled flooring, mounted
oak shelves, modeled flowers, smooth glazed ceramic, and emissive fixture
shades. The shared corner mesh increased from 11,016 to 46,042 triangles.
The interior atlas adds color, roughness, normal and emission data for the
new materials. In a matched native daylight view at 1280 × 720 with ray-traced
shadows on the M2 Pro, median frame time rose from 41.03 ms to 44.35 ms.
The same camera measured 46.91 ms with the night-beam preset. A separate
native walk crossed the threshold and stopped inside the dressed shop.

The two pendant fixtures now cast broad downward beams onto the worktop and
display shelves. When the resident scene exceeds eight lights, VICE keeps
directional lighting and prioritizes local fixtures by camera distance relative
to their range. A matched native night comparison used the same authored lights
on both engine revisions. Median frame time was 46.39 ms before and 46.80 ms
after at 1280 × 720 on the M2 Pro, with ray-traced directional shadows active.

The development launcher can start the same playable block in overcast light
with `--lighting overcast`. The preset uses a sky-only HDR panorama for the
background and image-based lighting, weakens the direct sun, and switches the
exterior reflections to the overcast global environment. Street-level and
elevated native captures are available. VICE's camera depth pass now dispatches
ray-traced ambient occlusion independently of the sun. Matched captures show
contact shading under vehicles with the sun removed. Distant contact detail and
real-time frame budget still need work.

The south crossing has matching ramp geometry and sloped collisions, raised
tactile tiles, curb joints, drainage channels and utility repairs. Native walks
from the carriageway reached the west sidewalk and the east café interior.

The `--lighting sunset` preset aligns the HDR panorama to a directional sun
2.2° above the horizon. The visible sky retains the solar disc, while the
cooker removes the disc from the irradiance and global reflection maps.
The two baked daylight street probes are disabled. Native captures cover the
street, the elevated view, and the cockpit. Median 720p render times on the
test Mac were 49.4 ms at street level and 51.6 ms from the elevated camera.
The sunset package passed all 19 gameplay smoke checks.

The `--lighting night` launch preset uses a starry HDR sky, warm street lamps
and café lighting, and a separate cool light inside Tideway Market. Native
captures cover the street, south crossing and skyline, and the night package
passes the gameplay smoke suite. Nighttime reflections use the shared environment.

Four downward cones originate beneath the modeled street lamp lenses and aim
toward the carriageway. In the matched south street view, mean display luma
rose 10% in the sampled asphalt and fell 33% on the upper stone band. Median
frame times before and after were 44.46 and 45.16 ms at street level and
43.69 and 43.96 ms from the sidewalk. Both runs used native Metal at 1280 × 720
on the M2 Pro with ray-traced directional shadows.

Four recessed downlights under the west arcade have stepped housings, bronze
bezels and opal lenses modeled into the corner mesh. Their spotlights run in
both night presets. In the matched planter view, mean display luma on a sample
of recessed paving rose from 19 to 80 on an 8-bit scale. The sampled outer
walk rose from 73 to 75. The lower storefront trim and cast shadows on the
planter are visible. The matched
carriageway median was 40.09 ms before and 39.94 ms after at 1280 × 720
on the M2 Pro. In native play, Tyler walked along the arcade to the Luna
Floral entrance, and the night package passed all 19 gameplay smoke checks. In the matched
interior view, both pendants still light the shelves and counter. When the resident lights exceed the shader budget, VICE now favors
point and spot influence volumes that reach the camera frustum. Matched
captures with the same authored world restored the display light seen through
Luna Floral's window. In the sampled display area, mean 8-bit luma rose from
81.4 to 86.0 while sampled arcade paving stayed at 52.5. Median native frame
time was 42.02 and 41.57 ms from the arcade, and 40.78 and 39.84 ms from the
carriageway at 1280 × 720 on the M2 Pro. All 19 gameplay smoke checks passed.
The eight-light budget and the need for stronger indirect illumination remain.

With a VICE build that supports spotlights, `--lighting night-beam` uses an
aimed cone on the moving lamp assembly. The preset uses the same night sky,
street lighting and layout as `--lighting night`, which works with the pinned
SDK. The beam represents the combined output of the two headlamp housings.
Matched native captures show the beam lighting the lane and barricade. The
night-beam package passed all 19 gameplay smoke checks, including driving,
checkpoint restoration, and lamp failure when the assembly breaks away.

The `--lighting after-rain` preset uses the overcast sky and coats the asphalt,
concrete and markings with material-specific wetness. Water pools in the
gutters, patched road sections and parts of the crossing. The puddles use a
reflection probe baked from the native overcast scene. Matched native captures
compare the wet and dry materials, and the after-rain build passed all 19
gameplay smoke checks and a save and resume through the launcher.
In sequential 1280 × 720 captures from the same street camera, the median
render stage over the last 60 sampled frames was 50.0 ms with dry materials and
52.2 ms with wet materials. The wet view also had a 56.7 ms median frame time.

The `--lighting rain` preset adds 5,600 animated world-space rain ribbons to
the wet street. The ribbons fall at two speeds, drift with the wind, and
depth-test against the scene. Sheltered low regions under the storefront
arcades are masked, and a near-camera fade clears the immediate cabin view.
The presentation phase is stored in the rain entity's World pose. Native
captures cover the street, covered arcade and cockpit. The wet-only and rain
street views took 48.5 ms and 53.1 ms respectively at 720p on the test Mac.
All 19 gameplay smoke checks passed with rain active.

In a matched 1280 × 720 native rain-range test on an Apple M2 Pro, VICE
refitted 11 skinned ray-tracing meshes per frame. Before the change, it rebuilt
all 11 each frame. Median frame time fell from 59.34 ms to 55.83 ms, and the
95th percentile fell from 62.03 ms to 60.04 ms. Each run used 110 frames
after warm-up from the same camera with ray-traced shadows active.

A subsequent matched run at the same resolution and camera measured the
cost of reducing CPU work in skinning and ray-scene planning. VICE fingerprints
the deformed position and normal data as it writes it and validates triangle
indices once per distinct mesh in the ray plan. Across 110 sampled frames per
run, median frame time fell from 56.08 ms to 41.70 ms, with a 95th percentile
of 44.47 ms versus 57.90 ms before. The 11 refits and the ray-traced shadow path
were active in both runs.

The same engine change also improved a matched 1280 × 720 sunset street view
from 59.13 ms to 45.59 ms median frame time on the same Mac. The two runs used
the same camera, 110 sampled frames each, and ray-traced shadows.

The parked sedan and SUV have separate opaque cabin and trim geometry,
clearcoated paint, and transmissive glazing. The sedan's clear lamp lenses show
the original projector geometry. Matched native street-level captures show the
seats and steering wheels through the windshields. The parked colliders stayed
in place, and the packaged build passed all 19 gameplay smoke checks.

The eight sidewalk palms alternate four royal palms with gray trunks and green
crownshafts and four cabbage palms with folded fan leaves. The crowns differ in
height, spread and rotation. Native daylight and overcast captures cover their
silhouettes and leaf shading. Existing trunk colliders were retained and all 19
gameplay smoke checks passed. Palm wind motion and foliage LOD validation are open.

Six concrete planters use individually modeled cocoplum leaves and branching
shoots. Their rounded, leathery blades and occasional bronze tips follow the
local inland cultivar described by [UF/IFAS](https://ask.ifas.ufl.edu/publication/EP553).
Cambered blades have separate back faces, and dedicated color, vein-normal,
and roughness tiles sit in the street atlas. The shared street mesh grew from
313,944 to 340,944 triangles. Parked vehicle meshes and the planter footprints
retain their existing geometry. Matched close-ups on the M2 Pro at 1280 × 720
measured 38.38 and 39.58 ms median frame time in daylight, and 39.21 and
39.20 ms at night. The night package passed all 19 gameplay smoke checks.

The cocoplum blades now share a dedicated thin-foliage material while the
shoots remain on the ordinary street material. The atlas stores optical
thickness in the foliage tile's blue channel, including denser veins. Light
from behind the leaf is attenuated by the pigment and thickness. The
receiving surface still uses the scene's direct-light shadow visibility.
In matched native night captures, mean display luma in the sampled leaf
area rose from 24.92 to 48.62 on the 8-bit scale. The sampled planter rim and
paving measured the same with both materials. Disabling the downlight
removed the backlit response. The night close-up measured 40.56 and 41.63 ms
median frame time at 1280 × 720 on the M2 Pro.

The six cocoplum planters share a presentation rig with 18 trunks and 54
branch joints. Leaves and shoots move from the same joints and the stem
bases are pinned to the planter soil. The daylight and night presets use
the 16-second coastal-breeze loop. Rain selects the stronger gust loop.
Native frame sequences captured each condition, including changing cast
shadows below the arcade downlight. In the matched daylight profile on
the M2 Pro, active wind raised median frame time from 40.70 ms with the
rig paused to 45.12 ms at 1280 × 720. The rainy package passed all 19
gameplay smoke checks. Foliage animation distance and cost remain open.

VICE now shares joint normal transforms across vertices and preserves
unchanged index and motion-history buffers. In the isolated 72,072-vertex
planter benchmark, average median CPU skinning time fell from 1.98 to
1.35 ms with identical vertex positions and normals. At 1280 × 720 on
the M2 Pro, live-wind daylight run medians were 45.21 and 45.70 ms before,
and 45.74 and 49.38 ms after. One matched rain run measured 46.36 ms
before and 44.59 ms after. The native measurements establish no consistent
frame-time gain. In the paused-pose comparison, only 2 of 921,600 pixels
changed by one code value per affected channel. All 19 gameplay smoke
checks passed with the new engine pin.

VICE now culls the opaque casters independently for each point-light or
spotlight shadow face. At 1280 × 720 on the M2 Pro, two alternating live-wind
daylight comparisons measured median frames of 48.20 and 48.41 ms before
the change, and 42.26 and 42.65 ms after it. One live-wind rain comparison
measured 47.39 ms before and 42.69 ms after. In the paused daylight trace,
the median sum of Metal timestamp spans across the 12 local shadow faces
fell from 7.61 to 2.62 ms. The selected planter and storefront areas in
matched daylight and night captures varied by at most one 8-bit value per
channel. The animated character was sampled at different idle phases in
these captures. The nighttime capture retained Tyler's cast shadow under
the downlight. This measurement covers the arcade view.

Tyler's fitted driving pose keeps the thumb pads closer to the steering rim
and reduces the maximum angle between the forearm and the hand from 26.5°
to 20.0° across the interpolated steering range. A body-skin shader uses a
lower dielectric reflectance and a wavelength-dependent diffuse approximation.
The original body mesh, skin weights, idle and walk clips are unchanged.
Native cockpit captures verify both steering directions. A matched capture
with the sun disabled isolates the remaining hard cabin shadow cuts.

Matched native daylight captures show slightly softer distant shadow edges
on the street with the solar disc sampled across frames. The 1280 × 720
street capture measured 49.8 ms median render time over its final 60 frames
versus 48.5 ms with a point sun on the same Mac. The hard forearm transition
remains visible in the cockpit. A separate capture bypassing ray occlusion
with direct sun still on softens the transition, confirming a contribution
from ray visibility. A body-only occlusion control identified Tyler's
mesh as the caster. VICE retries very short back-facing hits so the arm
can transition into shade without the abrupt self-shadow line. Native
captures at both steering locks show the change while preserving the
steering-wheel shadows. The street capture also retains tire contact
shadows. Moving-shadow stability remains open.

The arcade floor uses 2K scanned concrete maps with 1.8 m UV repeats
and anisotropic filtering. The west paving mesh is cut around three
modeled drain grates. Existing walk collision spans the drain locations.
Rain and after-rain use a paver coating that fades across the canopy
edge. Matched native daylight and rain views covered the pavement and
drains. The night view covered the same arcade under its downlights.

The six precast planter shells have rounded corners, recessed feet,
chipped rims, and modeled mulch. Their colliders sit just inside the
rendered shells. The curbside concrete uses scanned exposed aggregate
at a 2 m repeat. The curb mesh is separate from the arcade structure,
with the previous walk and ramp geometry preserved. Native 1920 × 1080
captures cover daylight, rain, and night from the sidewalk.

The block still needs stronger material and character fidelity, more
regionally grounded architecture, and street activity. Impact splashes,
windshield runoff, live weather transitions, dynamic indirect lighting
and temporal stability across the full route are open.

## Production order

1. Develop the rendering foundation for direct light, indirect light, shadows,
   exposure, reflections and atmosphere.
2. Establish consistent geometry, material and texture authoring.
3. Reconstruct the block from South Florida architectural and infrastructure references.
4. Establish close-range character and vehicle quality and animation.
5. Populate the block with believable local traffic, pedestrians and businesses.
6. Profile and tune graphics settings, streaming, culling and detail levels.

Keep the work within the showcase block until it passes. Full-city traffic,
multiplayer, story missions and district expansion follow the showcase.

## Engine boundary

CRASHOUT owns the game-specific target, art direction, Tyler, car setup, block and
content. VICE owns reusable generic capability.

The loop remains:

**CRASHOUT requirement -> generic VICE capability -> CRASHOUT integration -> VICE
regression + consumer validation.**

The VICE-side canonical production-driver document is:

`Pajic-LLC/VICE/docs/crashout-first-believable-minute.md`
