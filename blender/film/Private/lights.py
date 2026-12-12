"""What the projector throws on the slate, and when: the chart of B1, the slider of B3, the box of B8. No Blender.

Remotion draws it from video/src/light/lights.json, which export_drawing.py writes from here. Times are song seconds.
"""

from .clock import BEAT, FIRST, FPS, to_frame

BARS = {"low": (-2.36, 1.4), "size": (2.06, 1.12), "scale": 0.3, "span": (13.74, 17.17)}  # a still: the board is not smart before B8
SLIDER = {"size": (0.112, 0.097), "span": (20.59, 24.02), "drag": (23.3, 23.9)}
BOX = ((1.955, 1.185), (2.4, 1.91))               # low and high corner of the box he is put in, world x and z
GLYPH = 0.11                                     # size of the parrot's outline, beside its low corner where the slate is empty
BOX_AT = FIRST + 89 * BEAT                       # the first stroke: one beat after the shot begins
BOX_LIGHT = {"low": (1.8, 1.08), "size": (1.2, 0.9), "span": (37.74, 42.88), "strokes": [round(BOX_AT + i * BEAT, 4) for i in range(4)],
             "glyph": round(BOX_AT + 4 * BEAT, 4)}


def spans():
    """name: (folder of its pictures, first frame, last frame)."""
    made = {}
    for name, what in (("bars", BARS), ("slider", SLIDER), ("box", BOX_LIGHT)):
        first, end = (to_frame(t) for t in what["span"])
        made[name] = (first, end - 1)
    return made


def export():
    """Plain data for Remotion: times become frames from the start of each picture."""
    def frames(what, *names):
        start = to_frame(what["span"][0])
        return {name: [round(t * FPS - start, 2) for t in what[name]] for name in names}
    count = {name: last - first + 1 for name, (first, last) in spans().items()}
    start = to_frame(BOX_LIGHT["span"][0])
    return {"bars": {"size": BARS["size"], "count": count["bars"]},
            "slider": {"size": SLIDER["size"], "count": count["slider"], **frames(SLIDER, "drag")},
            "box": {"size": BOX_LIGHT["size"], "count": count["box"], "low": BOX_LIGHT["low"], "corners": BOX, "glyphSize": GLYPH,
                    **frames(BOX_LIGHT, "strokes"), "glyph": round(BOX_LIGHT["glyph"] * FPS - start, 2)}}
