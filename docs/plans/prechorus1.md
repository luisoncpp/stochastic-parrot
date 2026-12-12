# Pre-chorus 1 rebuild (C1-C6, frames 1029-1441)

Status: built on 2026-11-30, waiting for sign-off, while verse 1 was still being worked on in another session. Standard: the intro.
Faults to remove: [film-v1-audit.md](../live/film-v1-audit.md), "Pre-chorus 1". Bird: 34 cm, bare-faced, no mask.

| Shot | Staging | Why |
|------|---------|-----|
| C1 | He is still on B8's stand, medal on. His beak cuts the ribbon; the camera, close, falls with the medal. It rings on the downbeat at 44.42 and rolls past the lens. He hops down, lands on 45.28, walks away. The rows behind are full and not looking | v1: the medal fell from the air. The cut needs no hands, and starts from exactly where B8 ends |
| C2 | Dolly zoom on his face; lamps go out on the beats; his shadow climbs the slate | [user] the first version (a held close-up) wasn't interesting to look at |
| C3 | The hall is at the top of the university's tower ("ivory tower"). He walks out through its open side door onto a landing: same oak and planks, real walls and ceiling, overturned chairs with legs, and a tall casement window standing open onto the city. Hops onto the sill | v1's window belonged to no building |
| C4 | Sill and ledge outside the frame, opening 2.4 m, so a 1.33 m span cannot touch it. He looks back, crouches, opens the wings on the drum roll | v1: wings through the posts |
| C5 | He leaps on "dark" (55.19) and stoops down the tower's face through the empty bar, the camera falling with him | [user] shutting the wings and dropping on "Stochastic" was an anticlimax |
| C6 | Cut to the square on the S (57.30). He lands on the drop (57.92), and the tower goes dark floor by floor | [user] he is down there when the chorus starts |

C3-C5 are one camera, one function of time. D1 goes on from C6.

## New pieces

- `film/Private/city/`: deep module. Towers with façades, floors, crowns, streets and signs. Built to be seen from above (C3-C5) and reused by D1-D3, D8.
- `film/Private/landing/`: deep module. Door, walls, ceiling, window, chairs.
- `shots_c.py` (C1, C2), `turning.py` (C2), `flight.py`, `tempo.py`, `shots_c2.py` (C3-C6), `tests/physical/test_prechorus1*.py`.

## Waiting for verse 1

`stochastic/Private/legs.py`: the swinging foot's claws droop 1.5 cm through the floor. Raise STEP_HEIGHT or lower STEP_DROOP, then remove the
`expectedFailure` in `test_prechorus1.py`.

## Staying out of verse 1's way

There is no git here, so two writers on one file lose work.

- Only new files, `shots_c.py`, and one line in `film/__init__.py`. B8's stand is imported, not moved.
- No edits to `stochastic/`, `room/`, `people`, `casting`, `holding`, `kit`, `stage`, `clock`, `sets`, or any shot of A or B. If C needs one, it is listed here and
  done after verse 1 is signed off.
- Renders in `renders/film/prechorus1_*`. Stills and drafts only run while the other session is not rendering.
- Shared docs (`film.md`, `current-status.md`, `STORYBOARD.md`) are edited once, at the end, only the C parts.
