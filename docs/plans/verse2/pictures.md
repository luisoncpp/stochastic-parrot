# Pictures for the tag and verse 2, done (as reported by their agent; `npm run lint` passed)

`span` = ((low a, low b), (width, height), (axis a, axis b)) in metres. `.show(n)` counts from the shot's first frame. Source: `video/src/verse2/`.

| Name | Files in `blender/textures/` | Load with |
|---|---|---|
| crash1-3 | `light/crash1/00..81` (2.9:1.7). Line falls at 0-11, 11-22, 22-33; crash3 rescales 38-54 (over before "yawned", 61) | `pictures.sequence(graph, ("light", name), (span, 81))` |
| tagchart | `light/tagchart/000..121` (2.2:1.3), rescales 92-108 | same, last 121 |
| panel | `light/panel/00..40` (16:9) | same, last 40 |
| webcam | `light/webcam/00..81` (16:10) | same, last 81 |
| tagcurve | `board/tagcurve.png` (3:4), white is chalk | `pictures.laid(graph, pictures.path_of("board", "tagcurve.png"), span)` |
| treaty | `print/treaty.png`; seal's place (0.265w, -0.46w) from the centre, up to 0.3w wide | `pictures.printed("treaty", (w, 1.414 * w))` |
| sealmark | `print/sealmark.png`, white is ink | `pictures.laid(...)` |

- Frame numbers are fixed in `market.ts` and `Tag.tsx`: re-render if tempo2's lengths change (`tagchart` assumes a 122-frame E1, so a 16-beat E1 needs a new one).
- F1 shows crash 0-70, F2 goes on from 71.
- Only 12 sample frames were looked at.
