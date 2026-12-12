# Audit of `renders/film/stochastic_v1.mp4` (2026-11-30)

How it was done: every shot at 2 fps, then full-resolution frames and strips around anything suspicious, then a frame-difference scan over
all 5,654 frames, then the scene code for causes. Not done: watching at speed with the song, so lip-sync and beat timing are not judged.
Evidence, with frame numbers: `renders/review_v1/`. **Rebuilt since (2026-11-30):** the intro (A1-A4), verse 1 (B1-B8) and, for every shot, S6-S9 and the hall.
Everything else below still stands. The rebuilt intro is `renders/film/intro_b4/intro_b4.mp4`, signed off as the standard.

**X** = broken (impossible, disconnected, clipping, pops). **R** = the story beat doesn't read. **L** = look. **[user]** = reported by the user.

## Causes that repeat across the film

| # | Cause | Where it shows |
|---|-------|----------------|
| S1 | Nobody can hold or touch anything. An arm is one rigid bent tube that only swings from the shoulder; props are placed separately. No IK | A3, B2-B5, B7, D4, F5, F7, G1, I4, I8, J1, K3, K4, L3 |
| S2 | The bird's legs have no walk and no seated pose. "Walking" is a slide, "sitting" is standing with `crouch` | C1, C3, H1, J3, J4, K8, L1, L2 |
| S3 | Everything drawn or projected is a 3D rod or box in front of the surface, with shading and a drop shadow | A1, A2, B1, B2, B8, E1, F1, J2, L3 |
| S4 | Sets are only the piece the author expected to see: no walls, ceiling, sky, table legs or chairs | C3-C5, D4, E1, F1, F2, F4, H7, I3-I5, K3, L3 |
| S5 | The city is black boxes with window cards: no façades, streets, ground floors or building edges against the sky | C3-D3, D8, G3, H3 |
| S6 | `kit.wood` is a brick texture in 3D space: black slots on panels, and the seating looks like a brick wall | Every hall shot |
| S7 | `Build.tube` flips its cross-section when the path turns vertical: pinched, torn tubes | Locks B5 and I8, billboard rings, paperclips, elbows, cage domes |
| S8 | `Build.ball`/`grid` poles are open: black dots and holes | Spotlight lens J4, dish F3, pawn heads G2 |
| S9 | The humans: tubes for arms that don't join the shoulder, flat open shoulder caps, dark ring at the neck, a grey ball poking out of the belly like a stain, torn black triangles at the elbow, 3 fingers and no thumb, no ears, mouth always an "o", one expression | Every human shot |
| S10 | No state carries between shots: board contents, crown, throne, cage, medal, plumage all reset | See Continuity |
| S11 | The crest never folds, so it passes through the crown | D5, D7, H1, H7, K1, K7, L4 |
| S12 | Pages loop with a modulo, so they teleport in plain sight | B6, I2 |

## Continuity

- X The proof on the board (A1-A2) is gone at 11.0. B1's bars, B2's proof, B8's box also vanish between shots.
- X The crown: on in D5-D8, off in F7, F8, G1, on in H1-H3, off in H5, on again in H7.
- X The throne: on a dais at the centre (I1), on top of a staircase (J3), on the bare floor 0.5 s later with no staircase (J4), same spot in K1 and K8.
- X The cage is 1.5 m in radius at the centre (I7-J2), absent (J4, K1), 1.0 m elsewhere (K7), 0.95 m to the left (K8).
- X The medal is never on him when C1 starts, rolls out of frame, then stands on edge at the centre in L1.
- X The hall has daylight windows with nothing outside; C3's window is in a different, unexplained building 60 m up.
- X The hall loses its windows, board and walls between H8 and I5, and regains them at 173.17.
- L Plumage jumps blue → grey-green → blue → purple between neighbouring shots (D2, D5, D8, F7, H1, K5) because the lamps tint it. The arc doesn't read as darkening.

## Intro

| Time | Shot | | Problem |
|------|------|-|---------|
| 0:00-0:03 | A1 | X | [user] Empty board, two curves. No equations, text, axes, earlier work or erasures |
| 0:00 | A1 | X | Chalk moves by itself: no claw, no wing. A claw is the shot's reveal |
| 0:00 | A1 | X | The chalk line is a glossy round pipe floating 17 mm off the board (S3) |
| 0:00 | A1 | L | "Dust" is ~40 identical white balls in a rigid loop, already falling before the chalk touches |
| 0:00.8-1:40 | A1 | R | The tip leaves the frame at about 0.8 s: half a second of a bare line with nothing happening. Same at 2.2-2.8 s |
| 0:02.0 | A1 | X | Line and tip don't meet: the line is drawn past the stick |
| 0:03.2 | A1 | R | The tap that ends the sentence is in the bottom right corner and mostly out of frame |
| 0:03.4 | A1→A2 | X | Hard jump to him standing 0.9 m from the board, wings down, no chalk. He can't have drawn it; the curve's top is 2.96 m up |
| 0:03-0:06 | A2 | X | [user] The drawing slides on the board: up to 28 mm at the curve's top, for a line 16 mm thick, plus a moving shadow. Measured |
| 0:05-0:07 | A2 | X | [user] Six pages hang in the air round him. Nothing says time is frozen, and nobody dropped them |
| 0:06 | A2 | X | A pen floats alone over the floor |
| 0:07-0:08 | A2 | R | "The whole room looks down at him": the visible bowl is empty. A few raised hands at the bottom edge |
| 0:07-0:08 | A2 | X | Those people are frozen with both arms up like a robbery |
| 0:08.6 | A3 | L | "Whip along the row" is a 0.4 s slide with no blur: it looks like the camera slipping |
| 0:09-0:11 | A3 | X | [user] The "floating mask" is his left fist, seen end on through the cage with the arm hidden behind it |
| 0:09.5 | A3 | X | [user] The door swings by itself. His flick is on the other side, about half a metre away |
| 0:09-0:11 | A3 | X | The clipboard is back to front and passes behind the cage as a brown slab. The door hangs out past the desk's edge |
| 0:09-0:11 | A3 | R | Rows behind are empty; everyone's mouth hangs open in the same shape |
| 0:11 | A4 | R | Dead centre, eye level, head-on: the framing the storyboard forbids. No lectern edge in the foreground |
| 0:12.0 | A4 | X | He rises with wings half shut and no wing beat, like a lift |
| 0:12.6 | A4 | X | The feather appears at 12.4 from nowhere, a flat green card growing in size. It never covers the lens |
| 0:11-0:13 | A4 | L | Hard diagonal light edge on the back wall in every hall shot, from no visible source |

## Verse 1

**Rebuilt 2026-11-30** (draft `renders/film/verse1_d1/`, awaiting sign-off). Every row below was answered as follows:

| Shot | Answer |
|------|--------|
| B1 | A judge lowers the ribbon with both hands and the medal faces us; palms meet on the beat; he writes with a chalk that is on the slate; the chart is light in the slate and stays on it |
| B2 | He stands on the floor; the chalk draws the circle; hands hold clipboard and pen; the tick follows the nib |
| B3 | The glasses come off, are wiped with a cloth and go back, always in a hand; the slider is a picture in the nearest lens |
| B4 | His own hand is the beak, his other hand holds the book and stands it on the desk; the rows laugh on the snap |
| B5 | Match cut on the same side; beak clear of the board; a claw turns the wheel, the lock springs and falls; stones on their points; blindfold; stool and tea in the light |
| B6 | People hold every newspaper; no wind; the last page covers the lens |
| B7 | Both hands stay on the page; head whole in the frame; heads behind whole |
| B8 | Two faces seen laughing; no head crosses him; the box is light and fits him; his head is over 150 px and one eye faces us |

What v1 had:

| Time | Shot | | Problem |
|------|------|-|---------|
| 0:13.7 | B1 | R | No medal and no ribbon are ever visible. He faces away and already wears it |
| 0:13-0:17 | B1 | X | The judges "clap" with arms spread 40 cm apart, hands never meeting. Open shoulder tubes fill the foreground |
| 0:14-0:16 | B1 | R | A judge's head covers him for over a second |
| 0:13-0:17 | B1 | X | He isn't writing. Bars are solid slabs with shadows, and the last one leaves the top of the board |
| 0:17-0:20 | B2 | X | **He levitates 1.25 m off the floor** and hovers after the circle; the dangling feet are in frame |
| 0:17-0:19 | B2 | X | The circle draws itself behind his head. No chalk, no wing movement |
| 0:17-0:20 | B2 | X | The "proof" is rows of plain bars, and the circle crosses them |
| 0:17-0:20 | B2 | X | The clipboard floats with no hand. The pen floats on it |
| 0:19.8 | B2 | X | The tick pops in as a red 3D check, away from the pen tip, which barely moves. It only touches the edge of its box |
| 0:21.5-22.5 | B3 | X | He doesn't wipe his glasses: an arm rises straight up beside his face and the hand never reaches the glasses |
| 0:22.6 | B3 | X | The "reflected slider" is an orange bar stuck on the lens under the pupil. It pops in |
| 0:24-0:27 | B4 | X | [user] The severed arm: a hand-beak on a loose sleeve, held in the air by his real hand |
| 0:24-0:26 | B4 | X | The book is a blank red box that rises from the desk by itself beside his fist, then sinks through the desk |
| 0:26.6 | B4 | R | The snap has no effect on anything. Row behind: two people laughing with blank faces |
| 0:27.5 | B5 | R | The match cut fails: hand-beak is small and right, the real beak is large and centred |
| 0:27-0:31 | B5 | X | His beak rests on the Go board and covers stones |
| 0:28 | B5 | X | [user] Padlock: body hovers 3 cm over the table, shackle 20 cm above it, shackle tube torn (S7). It locks nothing |
| 0:28.3 | B5 | R | The whip swings past the lock and shows an empty floor at 28.4 |
| 0:28.9 | B5 | X | A stone appears in mid-air and drops by itself |
| 0:27-0:31 | B5 | X | Stones overlap each other and sit off the lines; some share a point |
| 0:29-0:31 | B5 | R | No blindfold (the eyes are in plain view), no empty stool, no tea. The last 1.6 s don't move |
| 0:31-0:34 | B6 | X | Pages appear in mid-air in front of the panel and vanish by the lens (S12) |
| 0:31-0:34 | B6 | X | Half the pages are blank; none looks like a newspaper. A wind that moves nothing else |
| 0:31-0:34 | B6 | R | The seating reads as a brick stadium with six people in it |
| 0:34.0 | B6 | X | The page that should cover the lens leaves gaps on both sides |
| 0:34.3 | B7 | X | The page isn't in his hand; it drops past his fingers and out of frame in half a second |
| 0:34-0:37 | B7 | X | Dark gap round the neck, torn elbow, fist of three stubs. A headless torso behind him (cropped) |
| 0:34-0:37 | B7 | L | Forehead cut by the frame |
| 0:38-0:39 | B8 | X | A featureless grey dome slides across and covers him: it is the back of a head |
| 0:38-0:42 | B8 | R | Nobody is seen laughing. After 40.0 the "panel" is two blurred corners |
| 0:38-0:42 | B8 | X | The box is a solid frame with a shadow on the slate. It doesn't fit him: his feet fall outside, half of it is empty |
| 0:41-0:43 | B8 | R | His eyes find us when his head is about 90 px tall. The look is lost |

## Pre-chorus 1

**Rebuilt 2026-11-30** (draft `renders/film/prechorus1_b1/`, awaiting sign-off). What v1 had:

| Time | Shot | | Problem |
|------|------|-|---------|
| 0:43 | C1 | X | He doesn't take the medal off: it falls from the air in front of his face |
| 0:43-0:45 | C1 | X | The medal bounces, then rolls upright on its edge with a stiff ribbon stub turning like a clock hand |
| 0:43.8 | C1 | X | He turns on the spot like a turntable, then slides away (S2) |
| 0:43-0:46 | C1 | R | The medal is a blank disc. The whole audience of the scene is missing |
| 0:46-0:49 | C2 | X | The mask takes itself off: no wing touches it. The beak shows through the eye hole on the way |
| 0:47-0:49 | C2 | X | The strap is a short stub attached to nothing, floating at his cheek, then at his neck |
| 0:46-0:49 | C2 | R | Half the mask and the beak are cut by the left edge while two thirds of the frame are empty |
| 0:49-0:60 | C3-C5 | X | [user] No walls, no ceiling: four posts, a sill and a floor. The city shows past both sides |
| 0:49-0:60 | C3-C5 | X | The overturned chairs are pairs of planks with no legs |
| 0:49-0:52 | C3 | X | He glides across the floor |
| 0:52 | C3 | X | He rises onto the sill like a lift, stretching, not stepping |
| 0:49-0:60 | C3-C5 | L | Flat navy sky, pure black towers. Windows are cut by building edges and float with nothing round them |
| 0:53.2 | C3→C4 | X | Same view jumps: it is a cut inside what should be one move |
| 0:54.8-57 | C4, C5 | X | [user] Both wings pass through the window posts, and again as they fold |
| 0:54-0:56 | C4 | R | The big reveal is dark blue on dark blue. The face is unreadable |
| 0:56.2 | C5 | X | The wings close like a jackknife in 0.7 s |
| 0:57-0:59 | C5 | R | Not a silhouette: it is lit the same as the buildings behind it and merges with the black tower |
| 0:59.5 | C5 | X | He sinks straight down behind the sill in 4 frames instead of tipping and falling |

## Chorus 1 and tag

**D1-D8 rebuilt 2026-12-01** (draft `renders/film/chorus1_a3/`, awaiting sign-off). What v1 had:

| Time | Shot | | Problem |
|------|------|-|---------|
| 1:00-1:01 | D1 | R | No readable dive: no tower face rushing past, no street coming up. Coloured cards on black |
| 1:01.4-61.6 | D1 | X | He leaves the frame for several frames, then reappears overhead already upright |
| 1:01.8 | D1 | R | The slam has no crouch, no dust and no reaction |
| 1:01-1:03 | D1 | X | Billboards float with no supports, cut through and hidden by towers |
| 1:01-1:03 | D1 | X | The loading rings are broken in two places (S7). "Slit eye" and "his silhouette" are tiny and half covered |
| 1:03.5 | D2 | R | No wing sweeps past the lens. He flaps once and drops out of the bottom of the frame |
| 1:05-1:07 | D2 | R | The blackout has no feathered edge; it is a circle. The shot ends on a black frame |
| 1:05 | D2 | L | One tower takes the right half of the frame |
| 1:07-1:10 | D3 | X | No street: no kerb, road, doors or ground floor. Windows touch the ground on a black mirror |
| 1:07-1:10 | D3 | X | All six stand in a line with arms out in the same shape |
| 1:08.7 | D3 | X | Looking up lifts the glasses above the head; lit from above, faces become black skulls |
| 1:08-1:10 | D3 | R | The winged shadow isn't seen: two people on the right just go dark |
| 1:10-1:14 | D4 | R | They don't read as kneeling. "The film's most important gag" |
| 1:10-1:14 | D4 | X | The clipboard is edge on and touches a forearm, not the hand. The tick can't be seen |
| 1:12.4 | D4 | X | The "writing" hand points at us at chest height, nowhere near the clipboard |
| 1:10-1:14 | D4 | X | A second face grows out of the hero's head: the person behind lines up exactly |
| 1:10 | D4 | L | Foreground face cut above the eyes, black void behind |
| 1:14-1:17 | D5 | X | The crown falls out of the sky. The crest goes through its band |
| 1:14-1:17 | D5 | L | "Bokeh" is a dozen coloured cards hung in a void. Same in D7 and H5 |
| 1:17 | D6 | X | Starts inside several clips at once: the small clip floats in front of a giant one that is torn at the bends |
| 1:17-1:20 | D6 | X | Clips hover in front of the towers and clip nothing. On the tower tops they stick up into the air |
| 1:17-1:20 | D6 | L | The paper reads as concrete blocks: solid slabs, no sheets, no edges |
| 1:20 | D6 | R | "Another tower completes itself" is hidden among the others |
| 1:21-1:22.7 | D7 | X | The beak doesn't open: from in front the lower beak stays hidden behind the upper |
| 1:22.8 | D7 | X | One-frame pop: the head jumps to fill the frame in a single frame, off centre, then eases back (frames 1986→1987) |
| 1:24-1:27 | D8 | X | The city is invisible black. At 1:26.5 a black tower covers half the frame |
| 1:26 | D8 | R | The last billboard is behind a tower, so the payoff (it's his eye) can't be seen |
| 1:27-1:32 | E1 | X | **The table has no legs**: a slab floating in front of people |
| 1:27-1:32 | E1 | X | No chairs. The six stand sunk 35 cm into the floor, legs cut at the shin |
| 1:27-1:32 | E1 | X | The chart leaves the board over the frame and up the wall. Curve and bars overlap |
| 1:27-1:31 | E1 | X | The swivel chair spins alone, with nobody having left it |

## Verse 2 and pre-chorus 2

**G1-G4 rebuilt 2026-12-01** (draft `renders/film/prechorus2_f/`, signed off). What v1 had, with verse 2's:

| Time | Shot | | Problem |
|------|------|-|---------|
| 1:32.5-35 | F1 | X | The first screen is invisible: a pink line and a white line hang in the dark |
| 1:33-1:36 | F1 | X | Lamps reflect on the screens as big glows, so screens look lit by accident |
| 1:34.6 | F1 | X | The crash line pops to a flat one, instead of rescaling. That is the joke |
| 1:33-1:36 | F1 | X | Desk with no legs; the trader is sunk in the floor, with no seat |
| 1:35.4 | F1 | X | The yawn is one arm going straight up. The "cup" is a white ball on a disc, and doesn't rattle visibly |
| 1:36-1:39 | F2 | X | The desk is a plank stuck to the wall behind his legs. No room |
| 1:36-1:39 | F2 | X | The coin isn't tossed or held. It comes out between his shoes, upright, and grows to half the frame, blank |
| 1:37 | F2 | X | The shrug parks a hand over one lens |
| 1:39-1:43 | F3 | X | Earth's night lights are big polka dots all over the land. They dim, they don't go off |
| 1:39-1:43 | F3 | X | The dish's solar panels don't touch its body. Saw-tooth shadow edge, hole at the centre (S8) |
| 1:43-1:46 | F4 | X | No window, no room: a man in the dark and rows of three dots |
| 1:45 | F4 | R | The drone that winks is one dot that grows for 6 frames. Nothing says drone |
| 1:43-1:46 | F4 | L | Candle light gives him angry eyebrows (hair shadow): the tone is wrong |
| 1:46-1:49 | F5 | X | The general slams beside the button; the hand stays in the air. The button goes down by itself |
| 1:46-1:49 | F5 | R | No command room, no window depth: three berets behind a box |
| 1:50-1:53 | F6 | X | Heads cut off and blurred. They wave both fists: panic, which the storyboard forbids |
| 1:51-1:53 | F6 | R | The cut cable is two dark bars on the bottom edge. Teal feathers nearly invisible |
| 1:53-1:56 | F7 | X | The seal lifts itself, leaves the frame, comes back. No claw |
| 1:55 | F7 | X | The stamp leaves no mark and the sheet is blank |
| 1:53-1:56 | F7 | X | No ceiling or back wall above the columns: flat purple. Empty parliament |
| 1:56-1:58 | F8 | X | The monitor floats in mid-air. The "picture" is three half-size people standing in front of it |
| 1:56-1:58 | F8 | R | They aren't debating in a small box; he barely moves. Empty bowl again |
| 1:58-2:01 | G1 | X | Pieces hop by themselves, in pairs. No claw, only a headless chest |
| 1:58-2:01 | G1 | X | Not a chess set: pawns on the back rank, three bishops a side, no queen, no knights |
| 2:01.5 | G1-G2 | X | The king falls through a bishop |
| 2:02 | G2 | X | Every pawn's head has an open black hole (S8) |
| 2:02-2:05 | G2 | R | Board-to-city isn't read: a board in a field of black blocks and dots. The rook-car is too dark to see |
| 2:05-2:08 | G3 | X | Drone in close-up is slabs with two white squares. Its "eye" is a flat white oval hung between two walls, with visible corners |
| 2:05-2:08 | G3 | X | A dark bar (the drone's arm and rotor) cuts the professor across the mouth and waist |
| 2:08-2:09 | G3 | X | The panel stands against a bare lit box: no furniture, no visible floor |
| 2:10-2:12 | G3 | X | One stray drone sits still in the middle of the moon |
| 2:11-2:13 | G3 | X | The slit has saw-tooth edges; the swarm is an even dot grid, like a lampshade |
| 2:12-2:13 | G3 | X | Loose drones hang in tidy ranks of three on both sides |
| 2:10-2:13 | G3 | L | The moon is a flat white disc |

## Chorus 2

**H1-H8 rebuilt 2026-12-01** (draft `renders/film/chorus2_f/`, awaiting sign-off). What v1 had:

| Time | Shot | | Problem |
|------|------|-|---------|
| 2:14 | H1 | R | The match (shut eye → his eye opening) isn't there: the cut lands on an open eye and half a beak |
| 2:14-2:17 | H1 | X | He stands on the throne. Nothing takes his weight |
| 2:14-2:17 | H1 | R | The hanging swarm is a field of dots, like stars |
| 2:17-2:18.5 | H2 | R | Half the frame is black, and the lights are big white spots |
| 2:19-2:20 | H2 | R | The wing shape is a bat logo, square head, spiky hem; its tail and the planet's poles are cut by the frame |
| 2:20-2:24 | H3 | X | The sky parrot is a smudge of dots with the head missing. It collides with his crown |
| 2:20-2:24 | H3 | R | "Copies him a beat late" can't be read |
| 2:24-2:27 | H4 | X | **Nobody in the crowd has arms, pupils or a mouth.** Glasses sit on the forehead like visors |
| 2:24-2:27 | H4 | X | They stand: kneeling legs look like stumps hovering over their own shadows |
| 2:24-2:27 | H4 | X | Pairs of people intersect |
| 2:24-2:27 | H4 | X | The balloon has no child. Its lower half goes black, so the string looks detached |
| 2:26 | H4 | R | The wave of ticks isn't visible: red marks floating at waist height with no clipboards |
| 2:27.5-31 | H5 | X | Drones fly through his crest. No crown shape: a belt of debris |
| 2:31-2:34 | H6 | X | The last four banners hang in the air past the last tower |
| 2:31-2:34 | H6 | X | A banner covers half a clip; clips float over the tower tops |
| 2:31-2:34 | H6 | L | Banners are stiff boards that scale in; the street ends in an empty blue plain |
| 2:34-2:36 | H7 | X | Same as D7: the beak doesn't open |
| 2:36.0 | H7 | X | Jump: the camera travels 1.2 m in one frame from a standstill (3745→3746), with no blur |
| 2:36-2:37 | H7 | X | A pink oval glare on the floor outshines him: a lamp's reflection. Swarm below the floor's horizon |
| 2:38-2:40 | H8 | X | No sky, no city: a flat blue card and a billboard |
| 2:38.6-40 | H8 | R | **He never turns to look at us.** The head moves slightly and we see its back to the end. The shot's whole point |

## Bridge and build-up

| Time | Shot | | Problem |
|------|------|-|---------|
| 2:40.3 | I1 | X | The door covers half the doorway, so the professor is already visible beside it before he bursts in |
| 2:40-2:42 | I1 | X | He glides in with still legs and no contact shadow, so he looks airborne. A white void behind him |
| 2:40-2:42 | I1 | R | The "dark shoulder" is a sliver of the throne on the right edge |
| 2:42.7 | I2 | X | Papers are already in the air before he throws, and his hands are empty |
| 2:43-2:45 | I2 | X | He holds both arms straight up: surrender, not a throw. Pages loop from the floor back to the top (S12) |
| 2:43-2:45 | I2 | R | The paperclip is a few pixels |
| 2:45-2:47 | I3 | X | No room: a blue wash. Stump hand, shoulder and head not joined |
| 2:47-2:48 | I4 | X | He doesn't hold him: hands at the forehead and crown, forearm over the beak, elbows bent upward |
| 2:48 | I4 | R | The shake doesn't move Stochastic enough to be seen |
| 2:49.6-50.3 | I5 | X | Background is flat blue, then the seats and the professor slide in from the right together |
| 2:50-2:51 | I5 | X | The professor skates round, feet off the floor. No pit: he doesn't sink |
| 2:51.5-53 | I5 | R | The shadow of the bars never appears. The near-silent bar has no event |
| 2:53.2 | I7 | X | The dust is hard-edged see-through bubbles |
| 2:53-2:55 | I7 | X | The glass pane doesn't fill its door: a floating rectangle with a lower edge at his knees. It fogs him |
| 2:53-2:55 | I7 | R | The door post cuts him in half. The whole hall is empty |
| 2:55.5 | I8 | X | Two padlock bodies overlap. The shackle floats above, torn, through nothing. No one turns it |
| 2:56.5 | I8 | R | No grin: two thin lines at the jaw. The two taps touch nothing; the bars are out of frame |
| 2:57-3:01 | J1 | X | The clipboard hovers outside, passes through the glass and stops in mid-air. No one passes it, no one takes it |
| 2:57-3:01 | J1 | X | Professor: open shoulder tube beside the body; arm out, short of the clipboard |
| 2:57-3:01 | J1 | R | He is cut by the right edge and fogged by the glass. No reflection, no surviving page visible |
| 3:01.6 | J2 | X | The camera goes through the door's rail, which fills most of the frame for about three frames |
| 3:03-3:05 | J2 | X | Monitor: a flattened professor standing in front of it, a frame with a grey blurred shadow, cropped by the edge |
| 3:03-3:05 | J2 | X | "Broadcast cameras" are blank boxes on sticks. One comes between us and the cage |
| 3:03-3:05 | J2 | R | Camera lights coming on can't be told apart. Empty rows |
| 3:05-3:08 | J3 | X | He slides up the stairs, feet not on the treads (S2) |
| 3:05-3:08 | J3 | R | He covers the throne; the steps are black on black. Head cut |
| 3:08.5-10 | J4 | X | He spins like a turntable |
| 3:09-3:13 | J4 | X | Spotlights hang from nothing, and the rig's bars end in mid-air |
| 3:09-3:13 | J4 | R | The lamps don't light the room: white discs coming on over the same dark wall. No build |
| 3:13.5 | J4 | X | The last light is a polygon with a black dot in the middle (S8), and doesn't fill the frame |

## Chorus 3

| Time | Shot | | Problem |
|------|------|-|---------|
| 3:13.8 | K1 | X | White → 3 almost black frames of ceiling → pan across the rig → floor, in 5 frames. The match cut is broken |
| 3:14.3 | K1 | X | His tail goes into the throne |
| 3:14-3:17 | K1 | R | Coronation with no public: an empty black room |
| 3:17-3:19 | K2 | X | The meridians are angular tubes in sections |
| 3:19 | K2 | X | The professor shows through the Earth as a double exposure |
| 3:19.5 | K2 | X | The cage is loose sticks: no rings, dome, door or floor, and he stands on nothing |
| 3:20.6-24 | K3 | X | The hand doesn't grip the bar. Stubs point sideways, the index finger is separate and shaded differently |
| 3:20-3:24 | K3 | R | The formation is a cut-off cloud of blurred dots, and has no shape to follow |
| 3:26-3:27 | K4 | X | **Bowing puts everyone's hands through the desk fronts**: rows of loose hands coming out of the wood |
| 3:26 | K4 | X | Heads sink into the desks |
| 3:24-3:27 | K4 | R | The tick mid-bow isn't visible |
| 3:24-3:26 | K4 | L | Six identical dolls repeated, all staring at the lens with open mouths |
| 3:27-3:31 | K5 | L | Blank dark backdrop, half the frame empty. The crest pops through the crown (S11) |
| 3:31-3:34 | K6 | X | The sun is cut flat by the ground disc's edge, with a dark oval shadow in front of it |
| 3:31 | K6 | X | The city ends; bare brown ground shows to the curved edge of the world |
| 3:31-3:34 | K6 | L | One brown for sky, paper and ground. Clips float over the tops |
| 3:34 | K6 | R | The tower that completes pops up next to the camera, not far off |
| 3:34-3:36 | K7 | X | The beak doesn't open round us: it is the closed upper beak coming close. No edges, no professor between them |
| 3:36.5 | K7 | X | The "black" first frame shows geometry, and the second has a sliver. Then he is metres away |
| 3:38-3:39.5 | K8 | X | He slides to the throne, then turns in place like a turntable |
| 3:39.8-41 | K8 | X | He floats up onto the seat with his shadow below his feet, and stays standing |
| 3:38-3:41 | K8 | X | The professor has his back to us and sleeve tubes open |

## Outro

| Time | Shot | | Problem |
|------|------|-|---------|
| 3:43-3:46 | L1 | X | The medal balances on its edge with the ribbon sticking up like a flag. A blank disc |
| 3:44, 3:45.5 | L1 | L | The tally light turns the whole medal and the floor red |
| 3:46-3:49 | L2 | X | **The monitor's picture is a small flat bird standing in front of a dark, switched-off screen**, hanging off its bottom edge over the stand |
| 3:46-3:49 | L2 | X | He stands on one leg on the throne with a foot coming out of his belly: a hole in the feathers, black inside |
| 3:46-3:49 | L2 | R | The chalk doesn't turn. "One beat early" isn't readable |
| 3:49-3:53 | L3 | X | **The drawing arm is a loose brown pipe with three sausages**; the cut end is in frame at 3:51 and 3:52.5 |
| 3:49-3:53 | L3 | X | No bird, no cage, no glass visible: a man in front of a grey wall |
| 3:49-3:51 | L3 | X | The arm waits across his face for a second and a half |
| 3:51-3:53 | L3 | X | The proof box is round white rods with shadows, not chalk. The line runs ahead of the chalk's tip |
| 3:49-3:53 | L3 | R | Whose arm it is can't be told: its brown is the professor's jacket |
| 3:54.1 | L4 | X | The bow ends on the forehead: both eyes leave the bottom of the frame |
| 3:54.2 | L4 | X | The slits that "remain" in the dark pop in at another place, size and colour from his eyes. Flat ovals with corners |
| 3:53-3:54 | L4 | R | No professor in the eyes |
| 3:55 | L4 | L | One second of two static ovals as the film's last image |

## Look, whole film

- L No motion blur anywhere, with whips, dives and snaps.
- L Night shots are 50-90% pure black pixels (F4 87%, H2 and H7 82%, K5 81%). The storyboard asks for dim with haze, never a void.
- L No textures: plastic skin, plastic cloth, plastic paper. Only the bird has surface detail, so it looks pasted in from another film.
- L Low-poly edges on heads, hair (a saw-tooth line where hair meets face), glasses, dishes and rings.
- L Humans' lenses are painted white cards; with a dot for a pupil they all stare.
- L The chorus shots (D5/H5/K5, D7/H7/K7) repeat the same framing without escalation.
- R Camera often centred and head-on, which the storyboard bans: A4, B5, B8, C5, D7, F2, F5, H7, K7, L1, L3.

## Why none of this was caught

- The only visual review on record is stills, three per shot at 640 px plus targeted re-tests (`eevee-film-pass.md`). The only checks on the render looked for blank frames and one-frame spikes, and
  `test_film.py` only checks that shots cover the song. No test can see a floating object, a clip or a missing wall.
- Nothing records anyone watching the full-resolution render. `current-status.md` called it "not reviewed by the user", without saying whether it had been reviewed at all.
- Blocking was skipped: all 68 shots went straight to final, though the storyboard orders grey blocking and sign-off first.
- The Remotion screen pipeline was dropped for meshes. It is listed as a deviation in `film.md`; nothing records the user agreeing.

## Resolved

The storyboard's ban on letters and digits was lifted on 2026-11-30, at the user's request.
