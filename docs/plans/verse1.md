# Verse 1 rebuild (B1-B8, frames 330-1027)

Restaged on 2026-11-30 for the 34 cm, bare-faced bird. Draft: `renders/film/verse1_e3/`.

Standard: the intro. Faults to remove: [film-v1-audit.md](../live/film-v1-audit.md), "Verse 1". Tests: `blender/tests/physical/test_verse1*.py`.

| Shot | Staging | Why it differs from the first storyboard |
|------|---------|------------------------------------------|
| B1 | He writes on the slate's lower part, left of A1's chart, on A1's bench. A judge on its lower step lowers the ribbon with both hands, opening on it against the lens; two more clap. Chart projected where the slate is empty | A standing judge's head landed on top of him; from the step the hands are level with his neck |
| B2 | Same place. His claw circles what he wrote in B1, at 17.4-18.6; sun reaches it; over a judge's shoulder the clipboard, pen and tick | Levitation. The proof's pages lean in the chalk tray |
| B3 | The middle expert takes the glasses off, wipes them with a cloth, puts them back. The slider is a picture in the nearest lens | |
| B4 | Book lowered to the desk by the hand that holds it; the other hand is the beak. The row laughs on the snap | |
| B5 | He stands on the table in the sun patch, turns the last wheel of a lock with a claw, hops to the board, sets a stone down looking away with his eyes shut. Tea still turning, stool pushed back, the grandmaster walking out to the side door (move 37: Lee Sedol was out of the room). An empty stool alone read as a mistake | One stance can't reach both. No blindfold: the user took it for a render error |
| B6 | Newspapers are read by people, two hands each, and go up on the beats as the camera pushes in; it ends on the back of the page the Chief reads | A wind of papers with no cause |
| B7 | He lowers that page, nods, shakes his head. Both hands stay on it | |
| B8 | He stands on a tall stand, the box and glyph are light in the slate. Two of the backs turn to each other, laughing, and the camera flies between them to him | A zoom from the rows would need 240 mm at his size |

Shared pieces: `Pose.medal_lift` (stochastic), hand shapes and glasses that come off (`human`), `holding.py` (pen, clap, page,
book), `scribble.py` (what he writes: Blender and Remotion), `pictures.py` (printed and projected Remotion pictures), `video/src/light`, `video/src/print`.
