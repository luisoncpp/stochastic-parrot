# Build-up, chorus 3, outro (J1-L4), rebuilt in parallel

Status: **first versions of all 16 shots (2026-12-01, 14:41-14:57); no draft rendered, nothing signed off.** See "State after the parallel run" at the end. The bridge (I1-I8) belongs to the session "Next scenes" (`docs/plans/bridge.md`, `film/Private/revolve/`, `shots_i*.py`): don't touch it.
Standard: the signed-off sections. v1's faults to remove: [film-v1-audit.md](../live/film-v1-audit.md), J, K and L rows. Clock: `tempo5.py`, never song seconds in a shot.

## Rules for every agent

1. Read: this file, `docs/GUIDELINES.md`, `docs/architecture/film.md`, `docs/lessons-learned/` (physical-tests, posed-geometry, drones-crowds-and-type, eevee-film-pass), your shots in `STORYBOARD.md` (its times are
   wrong, its ideas hold), your rows of the audit, v1's code of your shot, and the rebuilt shot yours answers to (named below). Not more.
2. Write only the files under your name below, plus new modules and tests named after your shots (`tests/physical/test_<shot>.py`). Never edit a shared module (people, kit, stage, room, throne, another's file): import it, wrap it, or tell main.
   Don't edit `film/__init__.py` (it imports `shots_<x>.py` by itself), docs, or anything of I. Keep your file importable after every edit. `open(..., encoding="utf-8", newline="")`.
3. Every Blender run goes through the queue: `cd blender && bash tools/slot.sh "<blender.exe>" -b --factory-startup -P tools/stills.py -- <abs out dir> 640 K2:4726,4760`. Three slots are shared by all: 640 px stills, few
   frames a run, timeout 600000. No full-shot renders until main says so. Not the live Blender (MCP): it is one, and the bridge has it. No numpy-only question needs Blender.
4. Output only to `renders/film/finale_wip/<shot>/`. No motion blur, 8 samples.
5. Look at your own stills with Read and ask of each thing: what holds it, what moves it, what is behind it. The event must land on its word. He is 34 cm, bareheaded until K1, `dark=1`, natural legs (under 1.7 times standing), his eyes on what he does.
6. People's hands use `Person.bring` and the holds in `holding.py`; contact is tested in `tests/physical`, and each test must be seen failing once.
7. Functions 30 lines, files 200 lines, 3 parameters, return early, no simulation, no unseeded random: every frame is a pure function of `t`.
8. First version of the whole shot running within 8 minutes, then improve it. Save often: at 15:00 most agents are stopped where they are. When told to stop, leave it importable and report in 10 lines: files, what is done, known faults,
   next step. Keep notes of the same in `docs/plans/finale/<shot>.md` from the start (short), so that someone else can go on.

## The hall after the bridge (from "Next scenes", hall coordinates, floor z = 0, board y = +5, rows toward -Y)

- Throne of H1 (`throne.Throne`) at the origin facing -Y. Pit: round, centre (0, -3.2), radius 1.45, floor z = -1.8; floor disc of radius 4.8 round the origin has that hole. The professor ("chief", 1.83 m) stands in it, eyes at floor level.
- The cage stands on the pit's floor, radius 1.2, height 3.4, door with the glass pane and the lock toward the throne (+Y). He looks down at the professor from the rim (y = -1.75). The professor's papers (I2) lie on the disc and in the pit.
- Rows: H1's parked drones, slit eyes open. **From J2 on the rows also have the experts in them** (v1's coronation had no public): they take the drones' place from row 0 up, the drones keep the last rows.
- **J2: on "throne" (188.70) the dais telescopes up**: six rings, radii 1.7 - 0.17 k, each 0.14 high, so the throne's floor goes from 0.32 to 0.84 and the dais is a flight of steps. It stays up to the end.

## Shared modules (built first, API fixed here)

```python
cage.Cage(spot, yaw)      # .root .door .shackle(share) .claw_at (world point where a claw shuts the lock) .pane -> (centre, width, height, normal) .bar(k) -> (foot, top) .fall(z)
                          # radius 1.2, height 3.4, bars 12 cm apart at least, ring at the bottom, no solid floor, pane in the door (built facing -Y), top ring, A3's shapes (props.cage is the small one)
arena.Arena(s, crowd=True, rise=1.0, pit=True)   # hall("throne") with the pit in its floor, throne on the rings, cage and papers in the pit, rows filled. The shot places bird, professor and camera.
   .throne .cage .chief(person) -> puts a Person on the pit's floor   .rise(x) telescopes the dais, returns the throne's floor   .seat() -> world point and height of the cushion's top
   .spots: list of 16 rig lamps on a real truss (.spots.show(list of 16 levels)), .spots.lens(k) -> (point, normal, radius)
   .cams: 6 broadcast cameras on cranes standing on the aisles (.cams.show(power), tally lights), .monitor (big, on the near rim, right third): .monitor.picture(path of PNG sequence, frame)
   .crowd.act(hands=f, bow=f, look=f)   # f(row, degrees) -> 0..1; hands: both arms up; bow: heads down behind nobody's desk front, hands stay on the desk top
arena.plan                # numbers only, no bpy: PIT, CAGE, RINGS, SEAT, RIM, SPOTS
```

Until `arena` exists, build against `room.hall(s, "throne")` + `throne.Throne((0, 0, 0.84), 0)`, and the numbers above.

## Who writes what

| Agent | Files | Shots |
|---|---|---|
| cage | `cage/` | The cage, its lock, its pane; `tests/physical/test_cage.py`. Then helps the bridge: tell "main" when the API stands |
| arena | `arena/__init__.py`, `arena/plan.py`, `arena/Private/` except `crowd.py` | The set above. `plan.py` first, in the first 3 minutes |
| crowd | `arena/Private/crowd.py`, `shots_k4.py` | The rows' experts and their acts; K4 |
| j12 | `shots_j1.py`, `shots_j2.py` | |
| j34 | `shots_j3.py`, `shots_j4.py` | |
| k18 | `shots_k1.py`, `shots_k8.py` | |
| k2 | `shots_k2_earth.py` (`shots_k2.py` is v1's K7-K8) | |
| k3 | `shots_k3.py` | |
| k57 | `shots_k5.py`, `shots_k7.py` | |
| k6 | `shots_k6.py` | |
| l12 | `shots_l1.py`, `shots_l2.py` | |
| l34 | `shots_l3.py`, `shots_l4.py` | |

## Shots

Each answers to an earlier one and must be bigger than it. Names in capitals are `tempo5`'s.

| Shot | Time | Line | Staging |
|---|---|---|---|
| J1 | J1 to J2 (182.93-186.59) | "Good little human, now prove it again" | Answers A2 (they laughed at him in the pit). Inside the cage, behind the professor's shoulder, his one paper in his hand; the bird on the rim beyond the bars, above him, pushes the professor's own clipboard through the bars with a foot (lands on HUMAN). At SILENT everything stops: no one moves until NOW_PROVE, when the bird tilts his head. On the form: one empty box. The professor's face in the pane, looking at it |
| J2 | J2 to J3 (-189.80) | "Hands up! Cameras rolling on the throne!" | Answers A2's hall. The lens goes out between two bars (no geometry through the lens) and up over the rows. On UP every hand in every row goes up, as one; on CAMERAS the broadcast cameras come on, their light shows us the room; on THRONE_WORD the dais telescopes up with the throne. Monitor, right third: B8's box closes round him, a stroke a beat |
| J3 | J3 to J4 (-191.18) | "Who's the mimic now..." | Lens at h 0.1 behind his tail. He goes up the rings, one hop a beat (`count`), landing on the beat, tail dragging over each edge; hands of the rows soft behind. He turns his head on the last one |
| J4 | J4 to K1 (-193.02) | "...Go!" | 24 mm, rises past him, accelerating toward one spotlight. The lamps come on one a beat, per half beat, then on the roll (ROLL) all the rest. The last one's disc fills the frame on K1's S. The lamps light the room (v1's didn't) |
| K1 | K1 to K2 (-196.92) | "Stochastic! Yeah, you call it imitation" | Answers D5, H1. Opens in the lens's white disc. White until DROP is too long: it irises down by 193.3, we fall from the rig to his feet, land on DROP, when the gold crown (D5's) comes down on his head, held by two of H's drones that let go, and he lifts his head under it. On YEAH the spots sweep. The public is there |
| K2 | K2 to K3 (-200.02) | "Watch a mimic bring down every nation!" | Answers D2, H2. `planet` (real coasts), every light gold and throbbing with `throb`. On BRING its meridians stand up out of the surface as brass and thicken; we pull straight back between them; on NATION the planet has gone out of the cage and it is the professor who is in it: a match cut or a dissolve of scale, never a double exposure. Try: the globe is on a stand inside the cage's circle and its rings ARE the cage's bars, seen from inside |
| K3 | K3 to K4 (-203.00) | "He doesn't know a thing, he's just copying the sound!" | Answers D3, H3. 85 mm, close, the professor's hand gripping a bar (physical grip, left third). Beyond, through the dome's open roof or the tall windows, H3's parrot of drones (`likeness`) turns over, one pose a beat. His finger taps along one beat late from COPYING: the mimic is him. His mouth says the line and stops |
| K4 | K4 to K5 (-206.24) | "Say it louder from your knees on the ground!" | Answers D4, H4. Front row, h 0.8, slow slide. From KNEES they bow in a wave, top row first, it reaches us on GROUND. Nobody's hands or heads in the wood. One expert ticks his form mid-bow, near us. After the wave the stillness |
| K5 | K5 to K6 (-209.74) | "Step back, feathers dark, crown heavy on my head" | Answers D5, H5, same side as D5. 100 mm, from below. In the stop (HUSH to BACK) he is still. Ink and gold, the lamps go to one hard rim light on DARK. On CROWN the crest rises through the gold ring to full height, feather by feather (v1's popped): the crown is worn, not heavy |
| K6 | K6 to K7 (-213.01) | "Built an empire off the words you said" | Answers D6, H6. 18 mm, skims over a country of paper towers (D6's `paper.Tower`, instanced) to a horizon with dawn behind, real streets between, no ground's edge, not brown on brown. On SAID a tower far off, dead ahead, completes: its last ream lands and its clip closes. Towers must stand for something: from that height their layout reads as type (the experts' sentence, one word) |
| K7 | K7 to K8 (-216.31) | "Keep swearing it's a trick... you never saw the sting" | Answers D7, H7, the biggest. The lens is inside his opening beak, 14 mm: edges of both mandibles and the tongue frame the caged professor, tiny. Opens from TRICK, whole open 1 beat before STING, snaps on BITE. Two frames of true black (nothing in it), then one slit of light opens and is his eye or is K8's first frame |
| K8 | K8 to L1 (-220.44) | "Just a parrot in the dark, now I'm running everything!" | Answers D8, H8. 50 mm, one slow descent h 4 to 1.5. The cage, dark, left edge. He walks up and sits (H1's seat: `press`), wings fold, the tail settles last. On OUT all lights go but one spot. Voice alone from NOW: nothing moves but the lens; on EVERYTHING his eyes open to us and every eye in the rows (drones' slits, then the cameras' tallies) comes on |
| L1 | L1 to L2 (-223.53) | "Gold on the medal, red light on the screen" | C1's frame: h 0.05, his medal (`prize.disc` and ribbon, as it came to rest in C1, dusty), throne far and dark. Tally light blinks on it on MEDAL and on SCREEN, a glint, not a flood. The camera that blinks is in the frame, reflected in the gold |
| L2 | L2 to L3 (-226.82) | "Just predicting the next move in your machine" | Answers B8. Throne right third, broadcast monitor left third, really showing him (rendered PNG sequence of the same pose, shown one beat early, scan lines by Remotion or in the material). On the screen the chalk turns on NEXT; he turns it a beat later. MACHINE: on the screen his eyes look at us already, he does it a beat later. The chalk is A1's |
| L3 | L3 to L4 (-231.55) | "Stochastic on the throne / Q-E-D" | Answers B8's box and A1's chalk. 85 mm locked, centred, through the pane from inside: his claw with the chalk on the glass, the professor's face reflected in or behind it. Four strokes, chalk on the glass as a mask (Remotion, as the slate's): Q, E, D, CLOSE. The line never runs ahead of the chalk's tip. Nothing cut off, the leg natural. The box frames the professor. Before Q: he breathes on the glass and it fogs, so we know it is glass |
| L4 | L4 to END (-235.60) | "Bow down to the bird" | 85 mm. MCU to both eyes. He bows to us, head down on BIRD, both eyes in frame; the caged professor is reflected in both. On LAST_HIT everything goes black but the two slits, in the same place, colour and size as his eyes. They hold. They shut at 235.2, the film's last image |

## State after the parallel run

Opened at first, middle and last frame and one 640 px still each (middle): `renders/film/finale_wip/all_open/sheet.png`. **That is all that was checked on the whole:** nobody saw any shot in motion, most physical tests
were not run by main, and most were never seen failing. Tests exist for cage, J1-J4, K6, L3, L4; not for K1-K5, K7, K8, L1, L2. Ten agents were stopped mid-work: their notes (`finale/<shot>.md`) may claim things older than the code.
Seen in the sheet, worst first (main's reading of one middle frame a shot, at 480 px):

- K4: staring goggle eyes on every face, v1's identical dolls again. Lens at 1.66 m, not 0.8.
- L2: the monitor shows a blue slab, not him: the PNG sequence is not there.
- J4: no lamp is on in the middle frame, the room is dark and he isn't visible. K8, L1: mostly black.
- K5: he is a pure silhouette; whether the crest rises can't be told. K7: the professor is a dot.
- J2, J3, K1: windows show day or bright blue sky in a night coronation. J2: hands barely read from that height, and may dip in the desks as they rise.
- L3: a cage bar runs through the middle, where the box must frame the face; the fog covers the face.
- J1: the bird is small, the face in the pane doesn't show.
- L4: the slits are there, but nobody has compared them with his eyes the frame before.
- Good already: K2 (the Earth inside the bars), K3 (hand on the bar), K6 (PARROT in paper, sun, tower).

To do before a draft: the importer in `film/__init__.py` is temporary and **swallows errors, so a broken file silently brings v1 back**: replace it by plain imports and delete `shots_j/k/k2/l.py`. `test_film` has not been run.
The pit is arena's, not the bridge's `revolve/`: make them one when the bridge is done. The four review agents were stopped before writing anything.

## Round 2 (2026-12-02, from 00:20): fix what the sheet shows, then a draft

Same rules as above, with these changes. Budget: about 40 minutes each, then report. Look at 960 px stills of the frames named, not 640. The live Blender (blender-official MCP) belongs to main: stay headless.
The bridge is done for now: the bird ends I8 at `captive.PERCH` (about (-0.38, -1.83, 0)), facing `captive.FACING` (about 0.26), hunched (posture 0.3), at 182.93. The pit's radius is 1.32 (`revolve.PIT`; `plan.PIT` follows; test_arena_pit).
v1's shots_j/k/k2/l/h.py are gone, J1-L4 are plain imports in `film/__init__.py`: a broken file now breaks the whole film, so keep yours importable after every edit and run `python -m unittest tests.test_film`.
Tests in `tests/physical/` that import `opening` must add their own folder to `sys.path` (see test_k6 or test_bridge): test_j3, test_j4, test_l3 and test_l4 fail on that today.

| Agent | Shots and modules | Do |
|---|---|---|
| hall | arena/, J1, J2 | Night windows in the coronation (J2, J3, K1 show day or bright blue: the arena owns the windows, so all shots follow). J1: starts where I8 leaves him; bird bigger in frame; the professor's face must read in the pane; `test_j1` fails, the clipboard goes through `cage_rings`. J2: lens lower and closer behind rows 1-2 on UP so that raised hands read; J1's lamps must not light J2. |
| cage | cage/, K2 | `test_cage`: the door touches the bars, `test_everything_is_held` errors (a numpy truth value). K2: `meridians` takes bars and azimuths from `cage.bar(k)`, so that the match is with the real cage. |
| crowd | arena/Private/crowd.py and its pieces, K4 | Faces: no more identical goggle-eyed dolls (v1's fault, K4 and J2): looks without glasses, lids that blink and close as they bow, varied heads. `test_k4.py` (nothing in the desks over the whole wave, nib on the box at the tick). Check J2's raise from upright: hands must not dip into the desks. |
| ascent | J3, J4, K1, K8 | J4: lamps on from its first beat (its middle frame is dark and he is not seen). K8: not mostly black; the one spot must show him sitting. Tests: fix test_j3, test_j4; write test_k1, test_k8. |
| ending | K5, K7, L1, L2, L3, L4 | K5: a readable rim, not a black cut-out, crest seen rising. K7: the professor bigger than a dot. L1: not black; medal, glint and throne read. L2: render the screen's PNG sequence (`renders/film/finale_wip/l2/screen/`) so that the monitor shows him. L3: no bar through the middle, the fog must not cover the face. L4: compare the slits with the eyes on the frame before. Tests: fix test_l3, test_l4; write test_k5, test_k7, test_l1, test_l2. |

Each reports: what changed, which tests pass and which were seen failing, the frames to look at, what is left.

## Draft finale_a (2026-12-02, 00:33-01:05)

`renders/film/finale_a/finale_a.mp4` (960, 8 samples, no blur, with the song, 182.92-235.6 s); frames in `frames/`, sheets in `sheets/` (J, K, L: six frames a shot). Watched by main as those sheets only, at 320 px: not at full size, not in motion, not with sound.
Round 2 changed: night windows (arena), J1's board slides in clear of the rings, J1's lamps off in J2, J2's lens a little lower; L2's screen shows him; L1 and K5 lit; the cage's door clear of the bars; `spine.bend` lost 0.5 m of every back at curl 0 (J2's crowd were loose hands), fixed with `tests/test_spine.py`.
Tests passing: test_film, test_spine, test_arena_pit, test_cage (11), test_j1 (7), test_j2 (4), test_k6 (5), test_bridge_flip (19, uses the cage). Not run since round 1: test_j3, test_j4 (imports fixed), test_l3, test_l4 (still broken on `import opening`). Not written: K1-K5, K7, K8, L1, L2. test_k4.py exists, never run.
`tools/scan.py`: no blank frame, no flash; jumps inside shots at 4638 (K1: the white is gone in one frame, not an iris) and 5110 (K6's last page).

Seen in the sheets, worst first:
- K5: teal before DARK, as in verse 1. He has been ink since the bridge: the turn to ink belongs to D5, here he should already be dark and the change is the rim light and the crest.
- K4: the goggle-eyed dolls are still there (the crowd agent was stopped before the faces).
- L1: dark, the medal small at the bottom edge, no glint. K8: after OUT he is tiny on the throne in a black frame.
- L2: the screen shows him under a white glare (the glare fix came after its frames were rendered?). He is small.
- J4: the rig stays dark until the white; its ramp of lamps doesn't read. J1: the professor's head fills a third of the frame, the bird is small.
- K1: front-on and centred after the white; the fall from the rig is short.
- K2: its meridians are its own, not the cage's bars (`cage.md` has the plan). The lens path must miss a bar at -90 degrees.
- Good: K2's Earth into the cage, K3's tapping hand, K6's PARROT, K7's mouth and slit, L3's box round his face on the glass, L4's eyes and slits, J2's hall with hands up.

## Round 3 (2026-12-02, one session, no agents): the sheet's faults, worst first

Stills at 960 in `renders/film/finale_wip/r3/<shot>/`; draft `renders/film/finale_b/`.
- K5: he is ink (`dark` 1) the whole shot; DARK changes only the light. After DARK the warm key keeps 45% and both rims are strong (150 and 130 W): eye, beak and the crest rising through the crown read.
- K4 and every arena crowd: half the 12 looks have no glasses (`crowd.GLASSES`), with open eyes under heavy lids (`human.eyes`); the rest square or round frames. The front row mixes both.
- L1: the lens is on the line from the tally through the medal, at the distance where the gold mirrors the lamp (`_lens`: far = d x h / H), 3.5 cm high, tilted 4 degrees down: the medal is big in the lower third and the tally's blink is a red glint in it and a streak on the boards. The tally lamp has no shadow (a soft shadowed point light at 8 samples is red speckle) and 9 W.
- K8: the descent ends at 2.6 m instead of 3.5: he reads on the throne after OUT.
- L2: the screen is matte (specular 0.06, rough 0.4): the glare was the lit throne mirrored in the glass, not the picture.
- J4: the lamps that strike on the half beats are 15, 14 and 1, the ones the lens comes up to, and it tilts up from beat 320.1: three strike in the frame before the roll.
- K1: the lens went through the throne (4644-4651). Now it comes straight down in front of it, never further out than where it lands (0.6 m, 6 cm clear of the reams), then swings under his head; landed, he is in the right third with the cage left.
- J1: untouched (a longer lens put the board over his face). Still to do: start at `captive.PERCH` and the face in the pane (see `finale/j12.md`).
- Not done: K2's meridians as the cage's bars; physical tests for K1-K5, K7, K8, L1, L2.
- K1's iris was three frames (a pop at 4638): now `IRIS` is 0.42 s and the disc fades from K1 + 0.06.

Draft `renders/film/finale_b/finale_b.mp4` (960, 8 samples, no blur, with the song, 182.92-235.6 s; 4632-4645 re-rendered at 16 samples after the iris fix). Sheets: `finale_b/sheets/` (six frames a shot, 480 px).
`tools/scan.py`: no blank frame, no flash; spikes are cuts, DARK (K5), OUT (K8), LAST_HIT (L4), K6's last page, and his head rising in K5 (5022, an even change, not a pop). Watched as sheets, not in motion, not with sound.
Left, seen in the sheets: L3 still has a bar through the professor's face (round 2's note); L1 now shows the medal and the tally but hardly the throne (the dais steps at the top edge); J1 as before; K2's meridians.

## Round 4 (2026-12-02): the user's notes on finale_b

User's notes, in their words: L3 and L1 as listed; "at 0:41 the throne appears twice in the frame and it's hard to notice that one of those is a TV ... remove that TV and keep the lighting"; "0:31 this shot from the interior of the beak looks awkward (most of the frame is completely covered in dark, and makes self-evident that the mouth is low poly)"; "0:18 appears as if the parrot was dancing weirdly and even being upside down ... I don't get how the drones are visible from there"; "0:00 the arms of the professor are in an unnatural position". The user chose: K7 from the professor's view, K3 with the real bird.
- L3: the whole composition (lens, box, bird, professor) is at `l3_plan.SIDE` = 0.1175, between the short bars over the door at x 0 and 0.235. The sheets map their pictures relative to `CENTRE`, so `textures/finale/l3/` stays valid. `test_l3` 4/4 (its import fixed, and `test_l4`'s).
- L1: 18 mm, tilted 3 degrees up: the throne, the cage and the tally camera are whole, the medal at the foot of the frame with its glint.
- L2: no monitor (`l2_monitor.py`, `tools/l2_screen.py` are in `renders/film/_backup_finale/l2_monitor/`). Its light stays. The left third is the dark hall.
- J1: the page hand has its thumb on his side and its fingers across the sheet; the board hand's fingers go up the board while it is up at the bars, then turn to the old grip as he turns it round. `test_j1` 7/7.
- K3: no drones. The bird stands on the pit's far rim (`RIM`), 35 degrees right of the lens's way, and strikes a pose a beat (head tilts, a crouch, the beak open and the wings out on the last); the lens pans 4 degrees right to leave him room beside the face. The finger still copies him a beat late.
- K7: the professor's eye line, in the cage, at rim height (between the lintel ring and the next), 35 mm, pushing toward the bars. The bird on the rim (30 degrees round from +Y) leans in from the feet with his head held up, so the open beak points at the lens; whole a beat before STING, shut on BITE, then the black frames and the slit as before. `beak_inside.py` is in `renders/film/_backup_finale/k7_inside/`. No physical test yet.

Draft `renders/film/finale_c/finale_c.mp4` (960, 8 samples, no blur, with the song): finale_b's frames, with J1, J2 (it calls `shots_j1._hands`: now `(chief, (form, page), t)`), K3, K7, L1, L2, L3 re-rendered. `tools/scan.py`: no blank frame, no flash; spikes are cuts and the planned light changes, plus 4642 (K1's iris ending, 4632-4645 are 16-sample stills). Tests: test_film, test_j1 7/7, test_j2 4/4, test_l3 4/4. Watched as sheets, not in motion, not with sound.
Still open: J1 does not start where I8 leaves him and the face is not in the pane; K2's meridians are not the cage's bars; no physical tests for K1-K5, K7, K8, L1, L2.

## Round 5 (2026-12-02): the user's notes on finale_c

In the user's words: "The right hand is still in weird position in 0:02, the thumb should be behind that clipboard, and the rest of the hand should be in front"; "The left hand ... the wrist seems to be broken"; K3: "could the parrot do this" (a party-parrot GIF: the body circling, the head swinging round, once a beat); "the 0:30 to 0:33 animation didn't work, try the previous approach (from inside the mouth, looking at the cage), but don't render the mouth, only the beak"; "The leg movement at 0:42 looks very weird ... the knee shifts position very rapidly without the endpoint moving".
- `holding.grasp(..., front=False)`: the hand on the thing's front with the thumb behind (palm faces -z). J1: both hands so, fingers pointing on along the forearm (page: (0.5, 0.85); board, while it is up at the bars: (-0.5, 0.85)).
- L2: the bird's ankle is rigid in the foot's frame, so `foot_turn` (about a vertical through the sole) swings it round a foot that stays put. New pose field `foot_roll` (default 0, nothing else changes): the foot twists about its own shank, ankle and ball still. L2 turns the chalk with it. 89 unit tests pass.
- K7: back inside the beak (`beak_inside.Mouth(flesh=False)`: both halves lined with horn, no tongue, no skin at the corners, no red light inside). The professor's-view version is in `renders/film/_backup_finale/k7_inside/shots_k7_professors_view.py`.
- K3: `dance(now)`: one circle a beat, `lean` and `roll` about his feet (0.2 rad), the head tilting with it, a small bob twice a circle; in from beat 338.6, out by 345.4. The finger taps on 345-347 as before. He stands 37 degrees round the rim: the thin far bar crosses him at one end of the sway.

Draft `renders/film/finale_d/finale_d.mp4` (960, 8 samples, no blur, with the song): finale_c's frames with J1, J2, K3, K7, L2 re-rendered. `tools/scan.py`: no blank frame, no flash; spikes are cuts and planned light changes. Tests: 89 unit, test_j1 7/7, test_j2 4/4. Watched as sheets, not in motion, not with sound.

## Round 6 (2026-12-02): the user's notes on finale_d

In the user's words: "Right hand is fixed, left hand is better, but still it's an awkward place, I would have expected something closer to this image" (a mannequin holding his left forearm level, the hand open palm up at the waist); "0:30 ... the beak starts closed, then opens, trembles and then suddenly makes the transition to black screen, it would be better if it starts opened, then closed, and at the same time that it starts to close the screen darkens until is pitch black".
- J1: the page lies on his open left palm at the waist (`ON_PALM`, in his own space), tilted up to him; `Person.bring` puts `holding.PALM` under it, hand "relaxed". From the lens over his shoulder it is hidden by his body. test_j1 7/7, test_j2 4/4.
- K7: `jaw(t)` is wide from the first frame and shuts from `SHUTS` (a beat before STING) to BITE; `light(t)` drives the scene's exposure down over the same span (log2 of the share), so the picture is black as the beak shuts. No shake. Then the black frames and the slit as before.
Draft `renders/film/finale_e/finale_e.mp4`: finale_d with J1, J2, K7 re-rendered. Scan: no blank frame, no flash.
