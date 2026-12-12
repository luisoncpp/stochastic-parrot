# Chorus 1 rebuild (D1-D8)

Status: built on 2026-12-01, approved as a plan by the user, draft `renders/film/chorus1_a3/` waiting for sign-off. Standard: the intro.

## Timing (measured on the mix, 57-92 s)

Beat k is at `57.945 + 0.42262 k`: kicks from 57.95 to 91.75 s sit on it. The chorus is 64 beats, eight lines of 8 beats. The old grid had every line from the second on about 2.1 s late.
Three holes: 71.2-71.45 (everything stops), 83.35-84.97 (the drums stop, voice alone), about 86.6-87.0 (no low end).

The line map was settled with speech recognition over eight windows and all three choruses: lines count from the drop, and the voice alone at 83.58-84.85 is "now I'm running everything".
Words: `tempo.py`. Lines start on a pickup, so shots cut on beats 8, 16, 23, 32, 39, 47, 55 (`tempo.CUTS`), not on the bar.

## Shots

| Shot | Time | Line | Staging |
|------|------|------|---------|
| D1 | 60.05-61.33 | "(call it) imitation" | Reverse of C6: low behind him on the square, tiny, wings open against the towers. On each beat a billboard's loading ring narrows to a slit eye and opens as his silhouette, in his own pose. The screens imitate him |
| D2 | 61.33-64.71 | "Watch a mimic bring down every nation!" | Camera under his wing. One downstroke, the primaries cross the whole lens, and he is up. The dark goes out along the avenue with the stroke; the camera chases it and climbs until it sees that the blackout is a pair of wings over the city. It completes on "nation" |
| D3 | 64.71-67.67 | "He doesn't know a thing, he's just copying the sound!" | On the square, trucking past six experts. All say it with the same gesture at the same time: they are the ones copying. His shadow sweeps over them from the last lit lamp, and they look up together |
| D4 | 67.67-71.47 | "Say it louder from your knees on the ground!" | Locked, 85 mm, at kneeling eye level. They drop into frame together on "knees" and go on talking. In the silence at 71.2 nothing moves but one hand: the tick |
| D5 | 71.47-74.43 | "Step back, feathers dark, crown heavy on my head" | Rhymes with B1: the same polite hands that hung the medal on him lower a crown, as if it were one more prize. The plumage darkens; on "crown" it lands, his head dips under it, lifts slower than it fell. Crest folded |
| D6 | 74.43-77.81 | "Built an empire off the words you said" | ECU on a paperclip on a printed page that quotes an expert (verse 1's headlines and forms). Pulls back: the page is one brick of a tower of their papers, in a skyline of them. Another tower lifts its blocks out of each other on the beats (nothing falls from the air). He is on the tallest |
| D7 | 77.81-81.19 | "Keep swearing it's a trick, yeah, you never saw the sting" | ECU beak behind a shop window's glass. Held still, jaw opening slowly. The snap on "sting" cracks the pane, and we look through the crack |
| D8 | 81.19-84.97 | "Just a parrot in the dark, now I'm running everything!" | Black city, his small silhouette on the spire. The drums stop; with the voice alone the camera pulls back behind him, and the city's windows come back on floor by floor as two colossal slit eyes looking at us |

E1 (the tag) starts where D8 ends, 84.97. E1 and F1-F8 belong to another session (`shots_v2_*.py`, `tempo2.py`): don't touch them. There is no git here.

## New pieces

- `tempo.py`: the chorus's beats and words.
- `city/`: what decides which windows are lit is a picture over the city (when the dark gets there), so D2's wings and D8's eyes are one mechanism. It also covers street lamps, shops and neon.
- Billboards on legs on real roofs, their pictures from Remotion. Printed pages for D6 from Remotion.
- `paper/`: D6's towers, made of sheets and reams, with clips that hold something.
- The square of `landing/` is reused for D1, D3-D5, so no second street is built.
- `tests/physical/test_chorus1*.py`: hands on the crown, crown on the head, knees on the flags, nib on the tick, posts under every billboard, nothing through a wing, shadow on faces.
