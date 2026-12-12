# Handoff (Nov 24, 2026) - read this, then WORKFLOW.md (rules 1-17), then IDEAS.md

**Owner writes in Arabic; answer in Arabic.** Channel: "Two Paths" stickman Shorts, Western audience.
Push only to branch `claude/two-paths` of yousefgomaa-ai/fl-reels; never main; no PRs.
Every reel: propose first, build after "نفذ"; send it with idea, title, first comment, and the viewer review
(why swipe / keep watching / watch to the end / rewatch reason, honest scores). Fix before sending (rule 6).

## Where we are
- Best reel so far: "The Only Difference Was One More Try" (gap_split.py): 54.5% stayed. Template = rule 15.
- Channel data and lessons: WORKFLOW.md rules 13-17 (STICK TO IT study: they build with Claude Code too).
- **Owner's decision (Nov 24): the new session keeps the OLD system** - the Python/PIL engine (`stick/hq.py`,
  split-screen reels like `gap_split.py`, `couch.py`, `fishing.py`) with synthesized sound (`stick/music.py`).
  Do not switch to Blender unless the owner asks.
- Experimental, parked: a Blender + FluidSynth engine (`stick/dishes_bl.py`, `stick/dishes.py`, the "WILL IT FALL?"
  dishes reel). Only if the owner asks for it again.
- Next step: propose the next reel from IDEAS.md (Tier A) following rules 11-16 (split screen, one big visible
  goal or one escalating thing, big thick white figures, one counter, answer held to the end, no tail, 15-18 s,
  perfect loop), wait for "نفذ", build, review, send.
- Owner's posting advice given: one reel a day, 6:15 PM Cairo (11:15 AM New York), video language English,
  don't share links with Egyptian friends in the first 24 h.

## Nov 24 (later)
- Built `stick/race.py` -> `who-wins.mp4`: the owner's own idea - three lanes (SPRINTER straight road / CONSISTENT
  winding road / RICH KID with a gift car), 26.8 s (owner asked for 26 s+), night look copied from the perfect_wave
  reference (navy sky, stars, moon halo, light-grey glowing figures, spaced Inter type), one counter on top:
  DISTANCE (M) for all three; the rich kid sits at 0 until the last second. Loop = a fast rewind into frame 0.
  Music strings_am. Waiting for the owner's numbers.
- Owner's notes on v1 (applied, v2): no finish line in frame 0 - each lane has its own camera following its runner,
  the finish only appears at the end; smaller figures in proportion to the road (S=0.62, 1 m = 100 px, real-size
  car); realistic run cycle (knee fold, bent arms, lean, feet grounded, cadence from speed: sprinter 9 m/s, consistent
  3.8 m/s jog); the rich kid starts on a lounger with no car, the car arrives with a chauffeur before the end; the
  sprinter rests (water, leans back, phone) instead of sleeping. 29.6 s; 25/50/75 M signs on the roads.
- v3 (owner): energetic synthesized race track (140 BPM, drums/bass/arps, build into the launch) instead of strings_am; no TIRED/2ND/1ST stamps - the gold 100 on the counter tells the result; 28.8 s.
- v4 (owner): music = an epic hybrid cue on real GM instruments via FluidSynth (race.gm_score; needs `apt-get install -y fluidsynth fluid-soundfont-gm` and `pip install mido`); the gift bow no longer flies off the car at launch.
- v5 (owner): opening close-up on all three (camera starts ~1.85x on each figure, pulls back by ~1.9 s), both runners caught mid-stride at frame 0, counter with one decimal (moves every frame), payoff 1.7 s before the end (DUR 27.95, rewind from 27.15).
- v6 (owner: shorter): 23.85 s - CONSISTENT jogs 4.5 m/s, the sprinter's rest is 6.2 s, the rich kid's beats compressed; car crosses at 22.15, CONSISTENT at 22.52, rewind 23.05.
- v7 (owner): mid-video re-hook 9.5-12.0 s - a progress bar at the top of each panel with the metres left (rich kid: 100.0 M LEFT in red) + a pop sound.
- v8 (owner): 21.6 s (CONSISTENT 5 m/s, rest 5 s); the metres-left bars appear at 8 s and stay to the end.
- v9 (owner): the metres-left bars now appear at 6 s.
- v10 (owner): the metres-left bars sit at the bottom of each panel (slimmer), from 4 s to the end; the lounger moved up onto the road so the bar doesn't hide the rich kid.

## Nov 24 (night) - "When You Compare Yourself" (stick/compare.py -> compare.mp4)
- Owner sent a Simply Animated Short ("When Your Ego Gets Hurt", 16K likes; study/links/vpC4AnQJ4Yo - YouTube blocked
  the download, only the thumbnail + 3 preview frames). Format: a montage of short night scenes, one small serif line
  each. Owner wanted the same professional night look and an energetic cinematic sound (not their track).
- New engine in compare.py: stage_bg (black stage + spotlight cones + floor pool + vignette), volumetric figures
  (figure(): lit edge / far-side shadow / dark outline from the silhouette mask), wet-floor reflection, depth of field,
  dust in the light, spaced serif captions; music on FluidSynth (piano ostinato, cellos, taiko, strings, brass/choir
  at the flip, hits on every cut). 19.3 s, 5 scenes + flip; the barefoot observer is hidden blurred in scene 1.
- v2 (owner: more motion, clearer situations, the phone idea is unclear): 20.3 s - S0 'the grass is greener' (his lawn dries as he looks over the fence), S1 tracking bike + the car passes and splashes him, S2 the barbell slammed down (shake), S3 payday envelopes (the colleague's bursts with money, a whip pan), S4 he runs through a 5K FINISH arch, the giant screen shows a marathon winner, S5 the reveal; moving cameras, whip-ins on every cut.
- v3 (owner: the grass looked bad, didn't like the ending; chose ending B): lawns are now raised turf patches (lit edge, tufts, flowers, bush), both gardens in view from frame 0, the neighbour's lusher; a dark figure peeks over the left fence at HIS garden (hidden detail). New ending: the camera pulls back over a row of gardens, everyone leaning on a fence staring at the next one, lights come on one by one: EVERYONE IS LOOKING / AT SOMEONE ELSE'S GRASS. 21.5 s.
- v4 (owner chose hook 1): frame 0 = he leans on the fence staring at the lush garden while his own lawn is already yellowing and crackles dry; big serif question WHY IS HIS GRASS / DYING? for 1.5 s, then the small WHEN YOU COMPARE YOURSELF.

## Nov 24 (late) - "Wait For His Last Steps" (stick/steps.py -> steps.mp4, 21.5 s)
- Owner asked for an emotional idea; chose "Wait For His Last Steps". Built on the compare.py night engine (imports it).
- One road of street lamps, AGE counter (1, 6, 16, 25, 40, 45), the father ages (hunch, greyer, a cane); the son
  wears the red scarf. Hook: close-up of a tiny hand around a big finger + HE TAUGHT YOU TO WALK. End mirrors it:
  the old hand holding the son's, HE WAITED FOR YOUR FIRST STEPS. / WAIT FOR HIS LAST ONES.
- Music: emotional piano + strings on FluidSynth, silence when the father's hand is left in the air (AGE 16),
  choir/horn swell when the son comes back.
- steps v2 (owner: no soul, music not dramatic enough): 24.5 s. Colour grade tells the story (warm childhood -> cold blue years -> warm again when he comes back), rain when the son leaves, snow in old age, the rusty little orange bike by the bench (dad touches it), the hand in the air in slow push-in, dad's hand on his heart after the bike, the son stops, drops the briefcase, runs back, kneels, dad's hand on his head; AGE counter rolls through the years. Dramatic score: piano -> strings swells (CC11), heartbeat + low ostinato at 16, silence with one high violin on the hand, timpani/low brass blow, cello lament, sparse piano + clock in the snow, timpani roll on the briefcase, full orchestra + choir at the return.
- steps v3 (owner): two counters YOU / DAD (always 30 apart); DAD's number warms to pale gold after 50 and soft red at 70-75.
- Channel art in the night look (owner): stick/brand_night.py -> stick/avatar/banner-night.png (2560x1440, safe 1546x423 checked) + avatar-night.png (800x800); previews banner-night-phone/desktop.png, avatar-night-circle.png.
- Bolder avatar options (owner keeps the old banner): stick/avatar_pro.py -> avatar-pro-A-fork / B-halo / C-split.png + avatar-pro-compare.png (circle at 400/120/40 px). Recommended B (halo).
- Owner picked option C (split) to develop: avatar-pro-C2-split.png (rain on the cold side, light rays and sparks on the warm side, coloured rim glows, wet-floor reflections, a glowing seam, two-tailed scarf, vignette) + avatar-pro-C2-preview.png.
- Facebook page art: stick/fb_cover.py -> stick/avatar/fb-cover.png (1640x924; desktop band 1640x624 and phone view with the profile circle checked: fb-cover-desktop.png, fb-cover-phone.png); profile = avatar-pro-C2-split.png.

## Nov 25 - "Would You Press It?" (stick/button.py -> button.mp4, 20 s)
- Owner wanted a strong hook. Frame 0: a big red button under a spotlight, a glowing $1,000,000 sign, header
  WOULD YOU PRESS IT?. Split screen (top PRESSES = red-scarf hero, bottom READS FIRST), night-stage engine
  (compare.py) rendered per panel and cropped to a band. Each press: money rains, the pile grows ($1M -> $6M) and he
  ages 10 years (25 -> 85, hunch, grey, cane, colder grade). The reader reads the plate, shakes his head, walks to a
  warm table with two friends. 15.8 s: the camera dives into the plate - EACH PRESS = 10 YEARS OF YOUR LIFE; the old
  man reaches for the button again. YOU CAN EARN MONEY BACK. / NOT TIME. Music: accelerating ostinato + taiko and
  a brass/timpani hit on every press, then a sad piano/cello turn, a low hit on the reveal, a held chord at the end.

## Nov 25 - licensed music + "The Hourglass" (stick/hourglass.py -> hourglass.mp4, 22 s)
- Owner: the FluidSynth music sounds cheap/no soul -> use ready licensed music. GitHub Actions fetch it
  (music-catalog.yml: incompetech catalog JSON with feel/bpm/instruments, 1443 tracks; music-fetch.yml: chosen mp3s
  into study/music/). Tracks: Eternal Hope, Reunited, Bittersweet, Sad Trio, Touching Moments Four, Immersed.
  Licence CC BY 4.0: put the credit line in the description, e.g.
  Music: "Reunited" by Kevin MacLeod (incompetech.com), CC BY 4.0
- The Hourglass: everyone has a glowing hourglass above the head (hook: WHAT IF YOU COULD SEE EVERYONE'S TIME?);
  old man feeding pigeons (almost empty, smiling), man shouting at a waiter (half), home: mom at the table, her hand
  rises and falls as he passes with headphones; at his door he stops, turns; the camera dives into her hourglass
  (music ducked, heartbeat); headphones drop, he runs back and holds her; the last grain hangs. Reunited is cut from
  22 s so its swell lands on the hug. YOU CAN'T SEE IT. / BUT IT'S RUNNING.

## Nov 25 - "The Rope" (stick/rope.py -> rope.mp4, 20 s)
- Owner rejected the hourglass (who is mom/dad unclear, no pull at the start) and asked for strong-hook ideas; chose
  The Rope. Frame 0: close-up of a rope fraying over a rock lip + THE ROPE CAN ONLY HOLD ONE., ROPE % counter
  (62 -> 0). Hero (red scarf) above, stranger (yellow helmet, backpack) below; the stranger points at the hero's
  knife; trembling hesitation; the knife thrown into the dark; he grabs the stranger, they climb (snaps, a slip),
  he hauls him over the edge as the rope snaps. HE COULD HAVE CUT IT. / HE CHOSE NOT TO.
- Music: "Immersed" (tension) then "Eternal Hope" from 228 s so its swell (244 s) lands on the rescue - both Kevin
  MacLeod, CC BY 4.0 (credit both in the description).
- rope v2 (owner: not gripping - add more consequences while they hang): a rock knocked loose hits the stranger's helmet (crack, sparks), the anchor creaks out of the rock (cutaway), lightning + rain, the stranger's other hand slips (he hangs only from the hero's hand), a gust slams them into the wall, the edge crumbles under the hero's hand, the anchor rips free with the last strand; ROPE drops in jumps on each event; 21 s. The two hang side by side (no overlap).
- rope v3 (owner: the music was very bad, wanted energetic music that fits): five licensed action tracks fetched (The Escalation, Undaunted, Crossing the Chasm, Rynos Theme, Hitman); The Rope now uses "Rynos Theme" (Kevin MacLeod, CC BY 4.0) from 36 s - driving from frame 0, its dip at 52 s and big hit at 53 s land on the snap.

## Same Wall (stick/wall.py) — v1
20 s, one night scene: MOTIVATION / DISCIPLINE / OBSESSION building walls; DAY counter; Obsession's wall collapses at 14.6 s; end "ONE BRICK A DAY. / EVERY DAY."
Music: The Escalation, MUSIC_HIT=308 (track's biggest hit lands on DAY 365). Credit line printed by the script.

## Same Wall v2 (stick/wall.py)
23.5 s. Twists: Motivation restarts on "MONDAY!" and kicks it down (8→48→0→36→0); Obsession "+N AHEAD" then collapses (13 s);
Discipline kneels in the rain, lays "+1"; Day 365 he climbs — it was a stair. Fog + moon reveal. "IT WAS NEVER A WALL. / IT WAS A WAY UP."
Music: The Escalation, MUSIC_HIT=308 at T365=18.5.

## Same Wall v4 (stick/wall.py)
27.8 s. Flash cuts with the same 3 (story clock keeps running at 0.3x): "SAME PEOPLE. AT SCHOOL." (7.6 s), "ON THE TRACK." (16.3 s).
Mid re-hook at story 10 s; Obsession collapses late (video 19.1 s). Ending montage (A+ / finish tape) then the stair climb.
Digging scenes exist in code (dig()) but were removed by the owner. Music: The Escalation, hit 308 s lands on the end lines.

## She Chose The Money v2 (stick/money2.py, chars + faces in stick/money_chars.py)
31 s. Hook: ring drops, "SHE SAID HE'D NEVER BE ENOUGH." Bench (faces: laugh/smug/cry). Grind shots with DAY counter
(bike, noodles, 4:00 alarm, sold phone, REJECTED x10, sick) + rich guy cuts (LEASED car, DEBT, PAST DUE at APEX).
Re-hook 3:00 AM "HE ALMOST QUIT." -> OFFER ACCEPTED. Twist 1: "APEX HAS A NEW OWNER." Twist 2: he gives back the ring.
Music: Bittersweet (bench) + Rynos Theme (hit at the door). Old v1: stick/money.py.

## Dec 1 - "Who Reaches The Lighthouse?" (stick/lighthouse.py + lighthouse_bg.py -> lighthouse.mp4, 16.2 s)
- Owner picked idea 3 of 3 (train / dojo / lighthouse). Night swim race, 100 m from a moonlit beach to a dark lighthouse.
- Look kept different from the obstacle race (owner): moon behind the lighthouse, glowing teal sea, beach start, orange
  buoys with blinking lights, a race-map bar on top (one dot per swimmer, X when out) + big METERS LEFT, colour name tags.
- Swimming = 125_06 freestyle, horizontal part 15.5-31.0 (real crawl: entry, pull, exit, high-elbow recovery; the actor
  lies on a bench). Body low in the water (hip depth -20), see-through water, hand-entry splashes, kick foam, bow wave.
  Swim test: stick/lighthouse/swim-test.mp4. Avoid front 3/4 cameras near the island (the wall fills the frame).
- EGO dances, belly-flops (83_42), laughed at, swims back. LUCK rides a current (EASY!) - it turns (NO NO NO!).
  TALENT stops 6 m short (I'M DONE.). DISCIPLINE: a wave knocks him back (counter goes up, red), PUSHED BACK. / KEPT
  SWIMMING., passes TALENT, climbs 3 steps (13_35), the lighthouse lights up. TALENT STARTS. / DISCIPLINE ARRIVES.
- SPEED 1.3 (owner: faster). Music "Crossing the Chasm", HIT 134.0 on the lamp. No flashbacks in v1.

## Dec 1 (v2) - "The Leap Of Faith" (same files -> stick/lighthouse.mp4, 29.4 s)
- Owner: v1 (16 s) had no idea. Needs a meaning, >= 25 s, a flashback per player explaining why he made it or not.
- 200 m; a high rock in the middle (lighthouse_bg.cliff, 12 carved steps, platform at 324): they climb 3 steps (13_35,
  then a cut to the top) and jump (16_05). TALENT jumps first (TOO EASY.), EGO poses and belly-flops (crowd on the rock
  laughs), DISCIPLINE trembles at the edge (79_73, HE WAS SCARED.) then jumps; wave; TALENT stops 15 m short.
- Flashbacks (lighthouse_fb.py), a NEW look for this reel (owner: every reel its own flashback design): a ripple dive
  into an underwater world (light rays, bubbles), the memory object floats up. LUCK newspaper / EGO phone reel (LAPS
  SWUM: 0) / DISCIPLINE 5:00 AM pool (LAPS 10,000, EARLY MORNINGS 900) + the 10 m board DAY 1 / TALENT CRT 25 m race.
- End: EVERYONE SEES THE RACE. / NO ONE SEES THE LAPS. SPEED 1.3, S0 0.6 (opens mid-dive).

## Dec 8 - "They Cut The Rope" (stick/cutrope.py -> stick/cut-rope.mp4, 26.3 s)
- Owner sent a reference ("The Fall Made Him Stronger": a group on a rope bridge, he falls, ANGER/RISE, climbs past
  them). Our own design, not a copy: a snowy night mountain, 4 friends on one rope; the snow bridge breaks, the rope
  catches him, the orange friend says SORRY. and cuts it (knife glint); he falls 300 m; HAHAHA at the edge; sepia
  photo BROTHERS. / DAY 1 cracks between him and them; BROKEN. -> gold kintsugi cracks glow on his limbs (...INTO
  GOLD.); ladder out of the crevasse; THE STORM HIT.; he runs up; they cower at the foot of the ice wall (THEY DID.);
  he climbs past them; sunrise at the peak; pull-out shows his gold trail from the bottom to the top.
  THEY LEFT HIM AT THE BOTTOM. / HE MET THEM AT THE TOP. Counter: BEHIND n m (red) -> AHEAD +n m (gold).
- New proven clip: **ladder climb 14_33 (2.1-5.2)**, looped with a crossfaded seam (cutrope.ladder_pose), hip height
  driven by code (RATE). Reads as real ladder climbing (hands on rungs, knees high).
- 2D world with a follow camera (like track.py), low-poly facet rock, parallax ranges, storm snow, sunrise.
- Music "Rynos Theme" (Kevin MacLeod, CC BY 4.0), its hit at 53 s lands on the sunrise. SPEED 1.08. Render ~13 min (4 cores).
- v2 (owner: a real mountain, no ladders, he should leap like the reference and turn superhuman): jagged ridge with
  rock steps and a snow cap (RIDGE, facets whiten with height), rock shelves on the crevasse walls; after ...INTO GOLD.
  a gold aura (cutrope.gold_aura, cropped = cheap) and wall-to-wall leaps out of the crevasse, then runs + leaps up the
  ridge, a slow-motion leap over the friends (counter 0 m -> AHEAD), three leaps to the peak, shockwave + sunrise.
  Leaps = the running leap **49_04** (drive 1.12-1.33, air 1.33-1.78 stretched to 0.5-0.95 s on a code arc, land
  -2.05); 16_05 looked stiff in the air. The PLAN list in cutrope.py drives runs and leaps. 26.7 s, render ~15 min.

## Dec 9 - "Discipline vs Distraction: 1000 Steps" (stick/thousand.py -> stick/thousand-steps.mp4, 29.4 s)
- Owner sent a reference ("Discipline Doesn't Negotiate": DISCIPLINE climbs stairs, DISTRACTION throws temptations,
  he breaks them, kicks DISTRACTION off the stairs, walks into the light) and asked for the same idea in our design,
  more temptations, first person mixed with a camera behind him, the fight at the end, the look of the mountain reel.
- Full 3D (orbit3d.pose3 + PCam): a stone staircase on a night mountain (navy sky, moon, low-poly snowy ranges, fog
  sea, snowfall), stone lantern posts, a stone gate with gold light on the summit.
- FIRST PERSON: PCam at his head (it bobs with the real capture); his own arms drawn as tapered 3D limbs clipped to
  the near plane (pov_limbs), fist with a red wrap, only around the strikes; the end of his scarf at the frame edge.
- Temptations thrown by DISTRACTION's glowing hand on arcs with a purple spark trail (sprites, THROWS), broken on the
  real strike (shatter): phone (POV punch), couch (hurdle 127_25), NEXT EPISODE (side, kick 113_13), pizza
  (roundhouse 86_08), JACKPOT 777 (POV punch), PARTY door with dancers (93_03), 5 MORE MIN alarm (POV push 81_06),
  FEAR + DOUBT rise from the steps (fall 104_13 + 90_16 laid on the slope, HAHAHA, sepia 5 AM flashback from
  track.py, get up 140_01 seen from his eyes), sprint, fight on the stairs (13_17 jabs, high kick 113_13), DISTRACTION
  flung off the side into the fog (90_18 + an arc), he walks through the gate. STEP n/1000 + REFUSED: n.
- widen(): the CMU actors are side-on, so from behind both legs overlapped ("one leg"). widen() keeps knees, feet,
  elbows and hands a body-width apart sideways; P3() = pose3 + widen. Use it for any 3D reel seen from behind.
- Music "Undaunted" (Kevin MacLeod, CC BY 4.0), HIT 60 s on the kick. Render ~49 min on 4 cores.
- Lesson: an edit script truncated the file once (open(p,'w') before a failing replace). Use the compile-then-replace
  helper pattern and commit work in progress often.

### 1000 Steps v3 (final, `stick/thousand-steps.mp4`, 27.8 s)
- Owner feedback applied: first-person (POV) shots removed, every temptation has a small label
  (SOCIAL MEDIA, LAZINESS, BINGE WATCHING, JUNK FOOD, GAMBLING, OVERSLEEPING), strikes are real power
  punches/kicks (13_17 power, 113_13, 86_08) with slow-mo + hit-stop, flashback cut (`FB_DUR = 0`).
- `pov_cam`/`pov_limbs` still in the file but unused.

### 1000 Steps v4 (`stick/thousand-steps.mp4`, 25.2 s; silent copy `stick/thousand-steps-nosound.mp4`)
- Fixed: the fall / get-up floated ~110 above the stairs; `ground_stairs()` rests the lowest joint on the step edges.
- New finale on the flat summit (gate moved to XT+320): DISTRACTION punches first (lands on the face), the hero
  cracks (`fire_cracks`) and ignites (`flames`, fire ring), DISTRACTION gets scared (79_73), then jab (13_17 1.95),
  power cross (13_17 17.4), high kick (113_13 at 8.2 = the real top of the kick). `_contact_x()` places DISTRACTION
  so each fist / foot really meets his chest. Side-on camera for the combo, low front camera for the power-up.
- Pace: `SPEED_FAST = 1.55` everywhere except while a temptation is in the air (`SPEED = 1.28`, owner's request).
- Owner adds his own YouTube audio: always deliver a silent copy too (`ffmpeg -i in.mp4 -c:v copy -an out.mp4`).

## Dec 9 - "Ego vs Discipline: Who Scores?" (stick/football.py -> stick/football.mp4, 23.8 s; silent stick/football-nosound.mp4)
- Night 1v1 street football, first to 3, one goal. Owner asked: copy the reference crowd look, a fight with people
  separating them, and when they laugh the WHOLE stand laughs.
- Crowd: ~2700 mocap people (idle 79_73 / cheer 79_69 / laugh 79_70, 14_18, 13_14) pre-posed in `_lib()` and
  projected in one numpy pass (`draw_crowd`), staggered mode changes (a wave), phones + flashes, HAHA over the stand.
- Kicks: run-up kick 11_01 (strike 3.4), kick 10_01 (strike 5.0), root motion kept (`P3(..., root_ref)`); the ball
  is put on the kicking foot at the strike (`strike_at`). Dribble = real run 09_01 with the ball pushed on each stride.
- Separation: two-person captures 18_03/19_03 (pull) and 18_05/19_05 (by the elbow) with root motion
  (`pair_pose`), the puller's hand snapped onto the other's arm (`grab_shift`).
- `_chain()` starts every move where the last ended (jumps only on camera cuts). Shot cameras use `eye_cam` (fixed
  eye) so they never drive through a player; figures closer than 200 to the lens are culled.
- Render ~45 min on 4 cores. Credits: Music "Crossing the Chasm" (Kevin MacLeod) + CMU.
- v2 (owner: start with the fight like the original; the match was boring): opens on the face-off - EGO's cross to
  the chest (13_17 at 17.4, the 81_06 "push" is a heavy-box lean and looked wrong), DISCIPLINE shoves back, the
  referee + steward (pair captures) and 6 extras (run + 80_48 "calm down") pull them apart under an orbit camera.
  Faster (SPEED 1.32), camera shake, glowing ball trails, flares + smoke after goals, confetti on DISCIPLINE's goals,
  cartwheel 49_06 (1.2-3.4) for EGO's 2nd goal, bullet time on the last strike (`BT0..BT1`, orbit cam, cold grade),
  fire ball + the net rips. 24.0 s.

## Dec 10 - "THE LAST FLAME" (stick/flame.py -> stick/flame.mp4, LANDSCAPE 1920x1080, 1:59.8; silent stick/flame-nosound.mp4)
- First long-form. Owner: a woven story (not a list of challenges), one consistent world, new designs, dark look,
  landscape, <= 2:30, elimination order LUCK -> TALENT -> EGO. `TP_WIDE=1` (set by the file) flips compare.W/H.
- One desert valley at sunset -> night: village + fire pit, the dunes (LUCK's torch blown out, lightning lights a dead
  tree), the broken bridge over the chasm (running leaps 49_04; LUCK slips, his torch falls; DISCIPLINE pulls him up
  22_01 + 140_01), the boulder in the narrow canyon (push 81_06; TALENT tired 79_71, sits 13_04; EGO waits 80_48),
  the cliff stairs (83_27) to the beacon (EGO poses for the village, the wind takes his flame; DISCIPLINE lights it).
- HUD: SUNSET IN countdown (runs out at the ignite), four chips crossed out, an OUT banner with a one-line reason.
- Render ~30 min on 4 cores. Next ideas: tighten the waits at the chasm/boulder, show the beacon tower better.

## Dec 10 - "Hard Work vs Smart Work: 5 Lessons" (stick/smart.py -> stick/smart-work.mp4, 24.1 s)
- Owner sent a reference (a minimalist "Work smart over hard" lessons reel) and asked for the same rhythm in our design.
  Format: LESSON n/5 chip + progress dots, one picture per lesson, HARD (red) vs SMART (gold), 2D side view + cameras.
- 1 DIG ONE HOLE (79_04 dig, shovel drawn along the forearm; soil cross-section, gold vein under everyone, DEPTH m),
  2 ONE CHOP A DAY (79_01 chop 2.25-3.2, hit at 3.0, axe along the forearm; DAY 1 -> 365 rolls between hits, the
  notch grows, tree rotates about the hinge; HARD chops fast, 79_71, "I QUIT.", walks off),
  3 "LUCKY." (crowd 18_11 2.0-2.85 looped; jump cuts up a ladder 14_33 with ghosts + ▶▶, DAY marks on the wall,
  pull-out reveal), 4 FAIL FAST (trip 104_13 + 90_16, get up 140_01, hurdle 127_25; HARD frozen 79_73, ATTEMPT 0),
  5 TAKE THE LEAP (49_04 air stretched to 1.0 s, gold trail, dawn; pull-out shows HARD still digging).
- Ending WORK HARD. / WORK SMART. Music "Hitman" from 52 s. SPEED 1.12. Render ~5.5 min on 4 cores.

## Dec 11 - "Doer vs Perfectionist: Who Reaches The Moon?" (stick/rocket.py -> stick/rocket.mp4, 25.5 s; silent stick/rocket-nosound.mp4)
- Idea from Simply Animated "Done Is Better Than Perfect" (14M), read from 5 frames (`watch_channel.py --frames`),
  retold in our design: an ice plain at night under the northern lights, 5 launches (boom / veer / loop / drop / moon),
  LAUNCH n counter + PERFECTIONIST: 0, NOT READY stamps, snow piling on his rocket, the button: FROZEN.
- Mocap: chopping 79_01 (2.25-3.25, hit 3.0) as hammering, mopping 14_13 (1.0-3.75) as polishing, 90_18, 140_01,
  18_11, 79_73, 79_71, 79_69. Closest older reel: "He waited a year for the perfect wave" (same theme, new story).
- Render ~4 min on 4 cores. Music "Eternal Hope".

## Dec 10 - "Who Crosses The Frozen Lake?" (stick/icelake.py -> stick/frozen-lake.mp4, 18.5 s)
- EGO / FEAR / LAZINESS / DISCIPLINE race across a frozen lake at night (aurora sky, 3D PCam shots). ICE LEFT n% counts
  down (fraction of ice slabs still whole), roster at the left strikes the ones who are out.
- Ice = a jittered grid of slabs (CELLS) with a break time each: EGO's hole, open channels (GAPS) ahead, a breaking
  front that chases DISCIPLINE (FRONT_V). Cracks grow from points while the ice holds.
- FEAR 79_73 on the shore; EGO dance 93_03 -> drop 90_18 -> swim 125_06; LAZINESS runs then rests 79_71, laughs 79_70
  at the trip, falls in when the front arrives; DISCIPLINE trip 104_13 + 90_16, notebook flashback (obstacle_fb card,
  sepia), get up 140_01, three running leaps 49_04 (the last in slow motion), joy 79_69 at sunrise.
- Music "Crossing the Chasm" from 0 s. SPEED 1.05. Render ~2.5 min on 4 cores.
- Lesson: compare.figure's MaxFilter outline gets very slow for huge figures. Skip figures near the lens (depth < 480)
  or off screen, otherwise a frame can take 50 s (the first render hit the 1-hour limit).

## Tug "Who Outsmarts Discipline?" (`stick/tug.py`, Dec 11)
- Portrait, 17.3 s, Hitman. Dark pull-club room, cutaway spike pit under the rope, riveted spike walls behind DIS/EGO.
- Upright pull = 18_03 sine sway around 2.15 (no loop seam). Bodies drawn at 1.35x thickness.
- Story: Discipline drops Motivation in the pit (streak 100) -> Ego joins, 2 vs 1 vs Obsession -> Obsession lets go,
  both slam into the spike wall (no blood, stars) -> "THEY PULLED HARDER. / OBSESSION THOUGHT FASTER."
- Files: `stick/tug.mp4`, `stick/tug-nosound.mp4`.

## Dec 11 - "Who Lasts Longest?" (stick/plank.py -> stick/plank-ego.mp4, 20.5 s)
- Owner reference: a plank challenge (Motivated, Talented, Disciplined, Ego, Obsessed); EGO drops OUT, turns red, gets back
  up and outlasts Obsessed. "A HURT EGO IS UNBEATABLE." Owner wanted the same idea, plank + push-ups, the same look.
- CMU has no plank/push-up: the hold and the push-ups are built in code (plank_pose, IK arms), shown to the owner as a
  test first (stick/hangon/plank-test.mp4). EGO's push back up is real capture (140_01 1.62-1.95).
- New look: glossy segmented capsule figures (capsule/sphere in plank.py), both legs + feet, two eyes placed in 3D (seen as
  the camera sees them; owner asked for two eyes), grey arena, red only for the rage. No HAHAHA (owner).
- First try was a dead hang over a pool (stick/hangon.py, not used). Careful: stick/hang.py is an older reel - don't
  overwrite it.

## Dec 11 - "Carry It For Him vs Let Him Carry It" (stick/carry.py -> stick/carry-it.mp4, 20.8 s)
- Owner reference: Father and Son split screen (dad carries the son's growing bag vs the son carries his own).
  Owner asked for the payoff and the point in the last 2 s.
- Two big panels (figures S*1.5), night street with parallax, AGE pill on the divider, loads stacked on the back
  (SCHOOL, BOOKS, COLLEGE $, BILLS, RENT, DAD'S) with labels.
- Walk 07_01, heavy walk 91_14 (4.0-7.3 looped, speed-matched to the street), point 18_11, squat 13_29 (31.9-34.4),
  fall on face 90_16, sad 79_71, idle 79_73. AGE 50 at 17.8 s, the two lines at 18.8 s (last 2 s).

## Dig "He Dug for the Dream. She Held the Weight." (`stick/dig.py`, Dec 11)
- Portrait, 30.6 s, Reunited (swell at 37 s lands on the diamond strike). Owner asked for the look of a reference
  ("She Held the World Back for Him") with our own story: flat illustrated 2D side view, `stick/puppet.py` draws outlined,
  clothed characters (skin, top, skirt / pants, shoes, ponytail, helmet, fedora, shades) from the mocap points.
- Owner rejected the first 3D version ("شكله وحش" - the original's design is nicer); the 3D backup is not in the repo.
- Story: BILLS boulder rolls at the shaft, WIFE catches it (push 81_10); HUSBAND digs below (79_04, DAY/DEPTH counter);
  DOUBT / FAILURE / THEY LAUGHED pile on; TEMPTATION on the hilltop (gold car over the hill); slip, "I BELIEVE IN HIM.";
  strike -> blue light, ladder 14_33; both heave, the weight goes back over the hill onto the gold car.
- Files: `stick/dig.mp4`, `stick/dig-nosound.mp4`.

## Dec 11 - "9-5 Job vs Business With Your Bro" (stick/biz.py -> stick/job-vs-business.mp4, 24.8 s)
- Owner reference: a 54 s "job vs business with bro" story; asked for ours, better. v1 (2D scenes) was rejected
  ("the design"): rebuilt all 7 scenes in 3D with one look - plank-style capsule figures (plank.capsule/sphere) with
  eyes, mouth and brows (biz.face_bits), YOU gold tie, BRO blue tie, the 9-5 crowd in grey with briefcases, a warm key
  light pool + floor shadows + vignette in every scene.
- FORK (aerial, 120 walkers) / BENCH (13_04 sit 4.6-7.4 on a 3D bench) / FENCE (laugh + point behind a 3D fence) /
  DOORS (3 doors swing, NO., knocked back 90_18, papers fly) / RAIN (MOM card, fall 90_16, BRO walks in, get up 140_01)
  / RUN (09_01 + 49_04 leaps over labelled walls, DAY counter, dawn) / TOWER (YOU & BRO INC., crowd walks in).
- Ending THEY LAUGHED AT US. / NOW THEY WORK FOR US. in the last 2 s. Music "The Escalation" from 290 s.

## Temple "Who Escapes the Temple?" (`stick/temple.py`, Dec 12)
- Portrait, 28.6 s, Crossing the Chasm. Owner sent a reference and asked for the same idea / characters / beats with our
  own design, smooth real motion. Side-scroller view (PCam yaw 0, long lens), jade palette (`TEMPLE_PAL`, also violet /
  brown), solid neon characters (FEAR green -> COURAGE orange, DISCIPLINE blue, OBSESSION red, MOTIVATION yellow -> grey).
- Owner: no invented beats - only the reference's lines (EASY!, WAIT..., I CAN'T!, AAAH!, NOW!, NO NO NO!, JUMP!,
  I CAN'T., GAVE UP, CLIMB!, DON'T LOOK DOWN!, GO!, 1ST, FEAR -> COURAGE, 2ND, 3RD +1 SAVED, WHICH ONE ARE YOU?).
- Moves: run 09_01, jump 16_05 (+ an arc over the lava), ladder 14_33, scared 79_73, sit 22_03, duck 77_09, point 18_11.
- compare.figure: skips a figure clamped to an off-screen sliver (fixes a crash in big close-ups).
- Files: `stick/temple.mp4`, `stick/temple-nosound.mp4`.
- v2 (owner feedback): the gap is 320 wide with a long, high leap (16_05 air phase stretched); FEAR lands on the edge and
  windmills (49_18). The climb is a wooden ladder leaning at the capture's own slope (0.4735, A_OFF 48.7, rung 38.5),
  hip slid along it, hands / feet pinned to the rungs with a two-bone IK (same method as roofrun), rate 3.4, 3/4 camera.
  Ending: they dive under the stone door and run off into the light; the camera holds on the door as it slams.

## Growth "Growth Hurts. Staying Hurts More." (`stick/growth.py`, Dec 12)
- Portrait, 40.1 s, Undaunted. Same beats as the owner's reference, our design: 3D side view, solid neon figures
  (GROWTH ice-white, COMFORT beige), a cold neon-edged course, a warm room, storm, sunset with a blossom tree + house.
- Course: wall of blocks (smash), gap (16_05 stretched leap -> hang 01_12 -> pull-up -> 140_01 off the knees), ladder
  (14_33 pinned to rungs, rate 4.0), swinging block (duck 77_09), falling rope bridge, slope in the rain (run with
  two-bone IK feet on the slope, banana-peel slip 90_17, get up, jump the boulder), exploding platforms, the cloud ledge.
  COMFORT: 111_09 seated + recline, stands to watch; the storm, the wave, hangs from the edge (01_12) under a waterfall.
- Polish the owner asked for ("professional, smooth"): run stride measured 266 / walk 193 per cycle (no foot sliding),
  2-sample motion blur, a lagged follow camera (never across a cut), 0.28 s blends between moves.
- Files: `stick/growth.mp4`, `stick/growth-nosound.mp4`.

## Growth: pro-look pass (Dec 12)
Added to `growth.py`, no new story events:
- Blocks are lit: the front face darkens downward (AO), there is a bevel strip under the top edge, and the corners are outlined.
  - All of this is drawn opaque. Drawing RGBA straight onto the frame *replaces* pixels, so translucent effects go on
    an overlay and are composited.
- Depth of field: the sky and towers are blurred (`soften`); blurred foreground pillar stubs and motes add parallax.
- Contact shadow under GROWTH's feet (only where a floor exists), dust puffs at landings (`LANDS`), sparks at ledge
  grips (`GRIPS`), and spray off the wave.
- SFX: landing thuds, spark crackles, whooshes from the swinging block.
