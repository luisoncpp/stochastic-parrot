# Shutter samples erase a fine texture on a fast prop

A blur-free draft cannot show this. G2B was signed off on one, and the full render smeared the dark towers' lit windows into see-through streaks on every slide (note at 2:03). Each single shutter sample was sharp; only their average showed it.

- Measure how far a prop travels while one frame's shutter is open (speed × `SHUTTER` / FPS) against its texture's cell size. Past about 2 cells the pattern is gone.
- Fix it per prop: pull that prop's sample times toward the middle of the frame (`t = middle + k*(t - middle)`, G2B's `CRISP`). That is a shorter shutter for the prop only. Don't slow the move or turn blur off for the shot.
- Look at fast moves at full quality, with shutter samples, before a sign-off is final.
