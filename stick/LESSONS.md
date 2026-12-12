# Lessons: motions, experiments, mistakes and fixes (one place)

This file collects what we learned while making the Two Paths shorts.
- Rules and channel data: `stick/WORKFLOW.md`.
- Per-reel notes: `stick/HANDOFF.md`.
- Engine overview: `CLAUDE.md`.

## 1. Motions that WORK (CMU mocap, tested in our reels)
| Motion | CMU clip (time range) | Where it is used / notes |
|---|---|---|
| Run (loop) | 09_01 (`track.RUN_A/RUN_P`) | Everywhere. Stride is **266 units per cycle**: move the body at exactly this rate or the feet slide |
| Walk (loop) | 07_01 (0.3 + loop 1.2) | Stride is **193 units per loop** |
| Forward jump | 16_05 (0.95-1.85) | `growth.jump_pose`: crouch 0.18 s, then the air phase stretched, then land 0.24 s |
| Long running leap | 49_04 (drive 1.12-1.33, air 1.33-1.78, land to 2.05) | `cutrope.leap_pose`, `temple.py` big gap |
| Hop chain | 01_01 (4.6-6.2) | |
| Standing broad jump | 83_42 (2.4-3.3) | |
| Hurdle | 127_25 (0.5-1.15) | |
| Ladder climb | 14_33 (loop 2.1-5.2) | See section 3: needs pinning to the rungs |
| Hang from a ledge | 01_12 (22.3 + dangling) | Anchor the pose on the **higher hand** at the ledge |
| Pull up onto a ledge | 01_12 (4.6 -> 5.15) | Then 140_01 (2.95 -> 4.6) from the knees to standing |
| Get up from the floor | 140_01 (1.7-4.6) | |
| Trip, then fall on the face | 104_13 (0.62-1.18) then 90_16 (3.3-3.95, facing -1) | |
| Banana-peel slip onto the back | 90_17 (2.7-3.85) | `growth._slip` (rotated to the slope) |
| Knocked back | 90_18 (0.7-1.45) | |
| Duck under something | 77_09 (5.45-6.25) | `growth._duck` |
| Balance wobble | 49_18 | Landing on the edge in `temple.py` |
| Stand up from a chair / sit | 111_09 / 13_04 | The couch in `growth.py` (+ `recline` 0.95 rad for lounging) |
| Joy / cheer | 79_69 (0.9 + loop 1.6) | |
| Laugh | 79_70, 14_18, 13_14 | |
| Sad, upset, scared/idle | 79_71, 79_74, 79_73 | |
| Boxing | 13_17 (jabs at 1.95, 3.3, 5.25, 8.9, 14.6; power at 17.4, 21.9, 28.05) | |
| Punch | 111_19 | |
| High kick | 113_13 (7.67-8.87) | |
| Roundhouse | 86_08 (33.4-34.4) | |
| Swim | 125_06 | |
| Dig | 79_04 | |
| Chop | 79_01 | |
| Squat | 13_29 (31.9-34.4) | |
| Point | 18_11 | |
| Mop | 14_13 | |
| Push a heavy box | 81_06 | |
| Jump up to grab | 14_07 | |
| Climb 3 steps | 13_35 | |
| Dance (show-off) | 93_03 | |

Fetch a clip:
```
git -C <cmu-mocap> show HEAD:data/014/14_33.bvh > data/014/14_33.bvh
```

## 2. Motions that FAILED or are missing (avoid, or get them from Mixamo / Cascadeur)
- **Rope climbing:** not in CMU. Looked fake.
- **Push-ups:** not usable in CMU.
- **Precise grabbing / hand-object work:** always looks fake (owner rejected).
- **Keyframed (guessed) poses:** owner: "the movements are not accurate". Never again.
- **The "angry" waving clip** read as dancing. Pick clips that read clearly at a glance.
- **Needed for the reference level** (not in CMU; get from Mixamo, https://www.mixamo.com):
  - Ledge climb, vault over obstacle, wall run, slide under, sprint start.
  - Hard landing / roll, being swept away by water, hanging-and-shimmying, crawling.

## 3. Techniques we built (and why)
- **Ladder** (`growth.climb_pose`, `temple.py`):
  - 14_33 climbs a leaning plane: `SLOPE=0.4735`, `A_OFF=48.7`, `RUNG=38.5`, `RISE=77.04` per loop.
  - Each hand and foot is snapped to the nearest rung with a two-bone IK (`ik2`), but only while it is slow (a
    planted contact).
  - Show it in a pure **side view** with the ladder drawn flat. The owner was confused when the ladder looked "behind
    the wall".
- **Feet on a slope:** `on_slope` puts the hip over the slope height and lifts each foot onto the slope with IK.
- **No foot sliding:** drive the run/walk phase from the distance travelled (`dist / RUN_STRIDE`), not from time.
- **Smooth chaining:** a plan of timed segments; each new segment crossfades from the end pose of the previous one
  over 0.28 s (`blend3`).
- **Camera:**
  - A lagged average of the raw camera over 8 samples × 0.045 s, never across a cut.
  - Shake on impacts.
  - Slow motion (`rate()`) on the key beats.
- **Motion blur:** average two subframes (t ± 1/120 s).
- **Pro-look pass** (Dec 12, `growth.py`):
  - Blocks lit with AO plus a bevel strip.
  - Background blurred (depth of field), with blurred foreground stubs and motes.
  - A contact shadow under the feet, dust at landings, sparks at grips, spray off the wave.
  - SFX per event.

## 4. Experiments
- **Blender via Python** (`stick/blender_test.py`, Dec 12):
  - Setup: `pip install bpy` (Blender 5.3) plus Mesa EGL (`apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri`).
  - All 3 engines run on CPU: Eevee (software, very slow), Cycles (~30 s per 1080x1920 frame at 14 samples +
    denoise), Workbench (fast, flat).
  - Result: a real 3D look (soft light, shadows, bevels, DOF) with the same mocap and camera.
  - Cost: ~10 h for a 40 s video on this CPU-only server. Needs a GPU machine to be practical.
  - Fixes in the test:
    - Debris cubes must not share the same depth (they intersected).
    - Bevelled boxes need flat shading + `harden_normals`; smooth shading gave dark patches.
    - A body emission that is too strong becomes a white blob. Use ~1.1 with AgX High Contrast.
- **The reference channel** (@SimplyAnimatedVisuals):
  - No public source names their tools.
  - From the frames, most likely: Blender Eevee + an animation library (Mixamo-like) + rigid body + particles +
    outlines.
  - Full analysis: https://claude.ai/artifact/4cfv9DqqmVxn69ws3Rmksb

## 5. Mistakes and their fixes
| Problem | Cause | Fix |
|---|---|---|
| Translucent effects turned solid black/opaque | PIL `ImageDraw` on an RGBA image **replaces** pixels (alpha included); later glows then bled through | Draw opaque colours on the frame; put translucent things on a transparent overlay and `alpha_composite` it |
| Render crash `ZeroDivisionError` (temple) | A shot lambda divided by `PRE=0` | Removed that shot |
| Broadcast error in `compare._shift` | The figure's box was clamped to a sliver at the screen edge | Skip when `min(w2, h2) <= 2*9*s*K+4`, and clamp the work area to the screen ± margin |
| Dust colour crash | `PAL + (int(...))` is not a tuple | `(int(...),)` |
| Negative RNG seed (dig intro) | Negative time | `abs()` |
| `on_slope` returned nothing | A missing `return q` | Fixed |
| COMFORT floating in the course | Drawn in every shot | Drawn only in room shots |
| Boulder overlapped GROWTH before his jump | Started too early | Started at `GETUP_T + 0.5` |
| Clouds hid the hang | Too high | Lowered to `Y4 + 110` |
| Feet sliding | Body speed did not match the stride | Measured strides (266 run / 193 walk) |
| Ladder looked wrong / too slow (owner, many times) | Hands floated, the ladder was in depth | Pinned contacts + IK, `CLIMB_RATE=4.0`, pure side view |
| Jump over the gap looked easy | Gap too small | 320-unit gap + long leap 49_04 + balance wobble on landing |
| Invented story beats (owner: "exactly like the original") | Added events | Follow the reference's beats; change only the design |
| Colours too close to the reference (brown) / transparent-looking pink | Palette | Our own palettes (jade temple, ice/steel growth), solid figures |
| Comfort/Fear overlapping at the ladder base | Same x | Separated positions |
| Silent copy re-rendered from scratch (slow) | | `ffmpeg -i video.mp4 -an -c:v copy video-nosound.mp4` |
