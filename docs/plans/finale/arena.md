# arena: notes

Files: `film/Private/arena/__init__.py` (Arena), `plan.py` (numbers), `Private/` dais, rig, cranes, monitor, litter (crowd.py is the crowd agent's).
- Night: `Private/night.py` repaints the room's `outside*` sky material after `room.hall` (navy gradient by height, black tree tops, a few Voronoi stars). Every shot built on `Arena` gets night windows; shots that build `room.hall("throne")` without `Arena` still show the blue day sky.
- Floor, pit and lift are the bridge's `revolve.Revolve(docked=True)`, sunk. `cage` is imported lazily (`.cage` is None until it exists); a broken crowd leaves the drones in every row.
- Besides the API: `.house.show(share)` scales everything the hall had lit before the rig (0.45 at the start, 1 = H1's), `.drones` (Parked), `.monitor.power(level)`, `.monitor.root`, `.cams.all[k].camera / .tally_at`, `.cams.show` and `.spots.show` take lists.
- Lamps: 0 front centre (the one J4 flies to), counterclockwise seen from above, 8 over the board's side. 0, 1, 3, 13, 15 light the throne, 2 and 14 the pit's edge, 4 and 12 the board, 5-11 the rows. `plan.lens(k)` without Blender.
- Truss: 8 rods to the ceiling, yokes and clamps on it. Dais: down it is H1's two steps (0.16, 0.32); skirts of 0.2 reach the ring below at every share.
- Cranes: foot, fulcrum, tip and weights in `plan.CAMS`. Monitor: `plan.MONITOR`, posts on the disc, outside the pit.
