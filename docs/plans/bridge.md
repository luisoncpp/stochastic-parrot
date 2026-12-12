# Bridge rebuild (I1-I8)

Status: **plan written on 2026-12-01, approved by the user the same day, built; draft `renders/film/bridge_b/` waiting for sign-off.** Standard: the signed-off sections. Faults to remove: [film-v1-audit.md](../live/film-v1-audit.md), I rows.
160.53-182.93, frames 3853-4389. Cuts on each line's first sound ([song-map.md](../specs/song-map.md)). Every line has 8 beats, so each storyboard shot gets 2.4 to 3.7 s, up to twice what it had.
J1 ("Good little human") starts at 182.93 and belongs to [finale.md](finale.md) (another session, which also builds the cage, `film/Private/cage/`).

## Shots

| Shot | Time | Line | Staging |
|------|------|------|---------|
| I1 | 160.53-164.25 | "Now the chief professor bursts right through my door" | H1's hall, dark, seen from beside the throne: his profile, black, left third; the side door across the hall. A line of light under it, two shadows of feet stop there. On the downbeat (162.20, "bursts") both leaves hit the wall; a wedge of light runs over the floor up to the throne. The Chief, walking, arms full of papers. Stochastic's head doesn't move; his eye does |
| I2 | 164.25-166.61 | "Throws his published papers all across the floor" | Lens on the floor. He throws the whole armful on "Throws"; they spread and come down slowly, each landing once and staying. A paperclip skids into the lens on "floor" (166.11) |
| I3 | 166.61-170.10 | "Screaming, 'Just an echo! Just a random guess!'" | His face from below, close and wide, shouting. We push in until his round lens fills the frame: in both lenses, the throne and a small parrot that doesn't move. One beat after "echo" (167.80 + 0.41) the reflected beak opens and shuts once, his very mouth shape. An echo. He doesn't see it |
| I4 | 170.10-173.20 | "You don't understand a thing, confess!" | Profile two-shot. He takes the little bird by the shoulders in both hands and shakes him, one shake a beat (170.50, .92, 171.33, .75). In the empty bar (172.16) everything stops; nose to beak, "confess" (172.55) alone. Nothing. The head settles; he lets go and pulls his waistcoat straight |
| I5 | 173.20-176.30 | "I tilt my head slow, then I flip the stage" | One locked frame on the turning floor, over the Chief's shoulder: Stochastic sharp, the rows of lit slit eyes behind him. "tilt" (173.37): his head tips slowly, there by "slow" (174.12). One beat after, **every eye in every row tips the same way**. "flip" (175.05): neither he, the Chief nor the lens moves, **the whole hall turns 180 degrees behind him**; the open door's light sweeps his face; it docks on "stage" (175.48) with his own proof on the slate behind him. Then the Chief's shoulder sinks out of the frame |
| I6 | 176.30-177.60 | "Drop the heavy" | Over Stochastic's shoulder, down: the Chief at the bottom of a round pit in front of the rows of eyes, where the bird stood in A2, dusting his sleeve. A shadow of bars opens round him on the boards (177.14, "heavy") |
| I7 | 177.60-179.48 | "bars of a golden cage" | From the pit floor, up past the Chief: the cage comes down from under the ceiling in real free fall (9 m, 1.35 s) and lands on "cage" (178.80), bars past the lens on both sides. Shake, dust, the pages on the floor jump. Above, small against the light, the bird looks over the rim |
| I8 | 179.48-182.93 | "Snap the brass lock shut with a wicked grin" | ECU, at the rim. His claw comes in and presses the shackle: shut on "shut" (180.72). Slide along the bars to his face. The corners of the beak rise on "grin" (182.11). He taps the bar twice (182.52, .93); J1 cuts on the second |

## What differs from the storyboard

- The revolve carries him, the Chief and the lens; the hall turns. One floor, really round: the same thing seen from outside is a stage turning. The lift sinks in the same frame, over the Chief's shoulder.
- New: the light under the door (I1), the echo in the lenses (I3), the eyes that tilt (I5), his proof behind him when the hall has turned.
- I6 and I7 share a line: the fall is heard in "bars of a golden" and lands on "cage". Nothing in it is slowed down.
- The pit is as deep as the Chief is tall to the eyes: he ends level with the floor, so a 48 cm parrot on the rim looks down at him, and the lock is within a claw's reach.
- Bareheaded, plumage fully ink. He does nothing until I5, then only: a tilt, a look, a push, a smile.

## Layout (the interface with J-L)

Bridge shots before the flip: H1's coordinates (throne at the origin, yaw pi, facing the board at y = +5). From I6 on: the hall un-rotated, the throne at the origin facing the rows (yaw 0),
floor disc of radius 4.8; pit centre (0, -3.2), radius 1.45, its floor at z = -1.8; the cage stands on it, radius 1.2, its door toward the throne. The Chief's papers lie on the disc and in the pit.
I5 shows both by turning the room by pi about the origin and never the disc.

## Pieces

- `tempo_bridge.py`: beats (the map's knots to 300) and words. `shots_i1.py` to `shots_i8.py`; `shots_i.py` keeps only what J still imports, until J is rebuilt.
- `revolve/`: deep module. The disc with its brass rings, the lift, the pit's wall, `Room` (everything that turns). `Revolve.show(turn, sink)`.
- `entrance.py`: the side door that opens, its light and the corridor. `armful.py`: the papers he throws, each with one flight, pure in `t`. `echo.py`: the lenses' reflection, a picture rendered by Blender (as H6's portrait).
- `cage/` comes from the other session. If it is late: I1-I6 first.
- Tests (`test_bridge*.py`): nobody visible before the door opens; hands on the armful until the throw, every page rests on something; both hands on him during the shakes and through nothing; he,
  the Chief and the lens don't move while the hall turns; his feet on the lift all the way down; eyes tilt one beat late; bars clear the Chief, landing on 178.80; claw on the shackle on "shut", leg under 1.7.

## Risks, worst first

1. I5 must read as the hall turning, not as a camera orbit. The lamp sweep, the Chief's hair and coat reacting, a low rumble of the rows passing near. Try at 480 px before anything else.
2. I4's two hands on a 40 cm bird seated between the throne's arms. Fit live in Blender.
3. I3's reflection must read at the end of the push. Try the lens alone first.
4. I8's reach from the rim.

## Order

1. Revolve and I5 (480 px). 2. I4, I3. 3. I1, I2. 4. I6-I8 with the cage. 5. Tests, draft at `renders/film/bridge_a/` (960, no blur), strips and 1920 stills, fixes, docs. Then stop for sign-off.

## Words

Read off the centre channel's spectrogram and `ffmpeg`'s whisper, on top of the song map's. High (a burst or hiss shows): bursts 162.20 · door 163.02 · Throws 164.25 · published, its SH 164.93 · floor, its F 166.11 · Screaming 166.61 · Just 167.20 ·
echo, its K 167.80 · Just 168.40 · guess 169.27, its S 169.98 · confess 172.28, its F 172.55 · tilt 173.37 · head 173.82 · slow 174.12 · stage, its S 175.25, vowel 175.48 · cage 178.74 · Snap 179.48 · lock 180.46 · shut 180.72 · grin 182.10.
Low (0.1 s): flip 175.05 · heavy 177.0 · bars 177.6 · golden 177.97 · wicked 181.65. Nobody has heard it.

## State (2026-12-02)

Draft `renders/film/bridge_b/bridge_b.mp4` (960, 8 samples, no blur, with the song, 160.53-182.93). Watched as strips every third frame; `tools/scan.py`: spikes only at the cuts, the door and the click.
Physical tests: `test_bridge` (I1-I4) and `test_bridge_flip` (I5-I8), 38 tests. Each was run against the built shots; none was seen failing on purpose.
The live Blender (MCP) hung once for 2.6 h on one call (2026-12-01); short calls worked the next day.

Built differently from the plan above:
- I5 is two shots: I5, the tilt, close; I5B, the turn, a locked wide with him, the Chief and the hall. The Chief sinks on "Drop" (176.30) in I5B, and the bird flies from the throne to the rim.
- I4: he lifts the bird to his face to shake him. I1's eye can't move (slit eyes have no pupil): it narrows.
- I6 starts at 177.14 over the bird on the rim, I7 at 177.97 inside the cage. The bird can't be seen from the pit: the door hides him.
- The pit is 1.32 m in radius, not 1.45 (`revolve.PIT`): at 1.45 the bird's leg had to be 2.3 times its length to reach the lock. The other session's `arena/plan.py` reads it.
- In I8 he stands hunched (posture 0.3) on the rim's edge: leg at most 1.55 times standing, toes on the floor.

Known: I6's shadow of bars (`captive.Shade`) doesn't show; the cage's pane looks dark blue and opaque from inside (the cage is the other session's); I4's tail sticks out straight behind him while he is held; I8's taps are below the frame; I1's walk rolls a toe along the floor for a frame when it starts.
