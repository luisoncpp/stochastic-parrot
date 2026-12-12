# cage: notes

- `film/Private/cage/`: `__init__.py` (Cage), `Private/plan.py` (all numbers), `frame.py`, `door.py`, `lock.py`, `glass.py`. Test: `tests/physical/test_cage.py`.
- API as in finale.md, plus `.swing(angle)` (negative opens outward), `.on_pane(across, up, off)`, `.lock_at`, `.hang`, `.mirror()` (planar probe, see faults), `.bars` (29: `bar(0)` is the door's right post seen from outside, then counterclockwise), `cage.RADIUS`, `cage.HEIGHT`.
- The lock is over the door's free stile (x = +0.32, y = -1.17, body z 1.82-1.90, bow 1.95 shut and 2.0 open). Its staple comes from the lintel, the straps from the door's rail. Shackle: 0 swung out toward -Y, 0.7 swung home, 1 pressed down.
- The door swings 0.85 m out: it would hit the pit's wall (radius 1.45), so it opens only elsewhere.

## Round 2 (2026-12-02)

- Door hit the bars when shut: its free stile's bottom corner ball (z 0.095) went into the right post's foot collar (radius 0.049, z 0.06-0.128, 4.8 cm from the stile's axis). `plan.LOW` 0.095 -> 0.15: the bottom rail now hangs over the collars. The pane is 5.5 cm shorter and its middle 2.75 cm higher; `on_pane`/`pane` follow by themselves.
- `test_everything_is_held` errored in the test, not the cage: `left.remove(piece)` compares tuples holding numpy arrays (now removed by identity). Behind that it could never pass: `Build` gives caps and seams their own copies of a rim's points, so `islands()` split every tube into loose discs that only touch edge to edge (BVH overlap misses that). Islands now weld points at the same place (5 decimals). Seen failing with the lock lifted 0.3 m off its straps (scratch probe), passes on the cage.
- test_cage: 11/11 pass; test_bridge_flip (I6-I8, uses the cage): 19/19 pass after the change; `tests.test_film` OK (2026-12-02).
- K2 (meridians from `cage.bar(k)`) was left for later on main's order (quota). Plan for it: 29 meridians at the bars' azimuths (cage yaw pi puts bar place 16 dead on world -90, so the lens's way out must be -84.375 or -95.625), profile from the cage's own bar line, thickness `plan.BAR`; at straight = 1 hide them and show the real `cage_bars`; the three hoops could grow out of the globe's parallels at BELT/LINTEL/SPRING; the door, short bars over it and crown would still appear at NATION's light change. Needs a public `Cage.line(k)` and `cage.BAR`, `cage.HOOPS`.
