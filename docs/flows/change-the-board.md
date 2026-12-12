# Changing what is on the slate, or printed, or projected

**Trigger:** different text, equations, curves, or timing of A1's drawing.

| Step | What | Where |
|------|------|-------|
| 1 | Text, boxes, smears, network | `video/src/board/marks.tsx` (metres from the slate's top left) |
| 1a | The chart's size and place | `drawing.SCALE`, `drawing.PATCH`; then as 1b |
| 1b | The curves, when they are drawn, the tap | `blender/film/Private/drawing.py`, then `python export_drawing.py` from `blender/` |
| 2 | `npm run lint` | `video/` |
| 3 | `npx remotion still src/index.ts Board ../blender/textures/board/board.png --overwrite` | `video/` |
| 4 | Only for 1b or the axes: `npx remotion render src/index.ts Chart ../blender/textures/board/chart --sequence --image-format=png --image-sequence-pattern="[frame].[ext]" --overwrite` | `video/` |
| 5 | `python -m unittest tests.test_drawing` and the physical tests | `blender/` |
| 6 | Render the shots | `render_film.py` |

Verse 1's line and circle: `film/Private/scribble.py`. Projections: `lights.py` (place, timing) and `video/src/light/`. Papers: `video/src/print/`,
sizes in `holding.py`. After changing the Python, `python export_drawing.py`; then `node render-pictures.mjs <scribble|bars|slider|box|prints>`.

**Reads:** `room/Private/slate.py` lays `board.png` over the whole slate and `chart/NN.png` over `drawing.PATCH`, takes the brighter of the
two, and breaks it up with grain. `Slate.chart(frame)` swaps the chart's picture. `writing.target(t)` puts the claw where `drawing.tip(t)` is.

**Common failures:** `drawing.json` stale (`test_drawing` fails). File numbering: two digits, 00 to 83. Text outside an SVG filter's region
vanishes, so the filter's region is the view itself. A projection is emission: it glows through shadows and a darkened hall unless the shot calls `Slate.projector`. Density: the board is 900 px a metre, the chart 2,400 a chart unit (7,000 a metre).
