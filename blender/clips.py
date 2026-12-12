"""Clips of the film, cut at shot edges, so each one renders and encodes alone. No Blender needed here.

python clips.py show <film root>          the plan, one clip per line
python clips.py all <film root>           every clip number, in order
python clips.py names <film root> <k>     the shots of clip k, comma-separated (for render_film.py)
python clips.py span <film root> <k>      "first end" frames of clip k

The plan is written once by plan_clips.py (it needs the film's shot registry, which needs Blender).
"""

import json
import os
import sys

DEFAULT_TARGET = 360  # frames (15 s): a clip closes once it reaches this, so the last shot of it may overrun


def emit(line):
    """Writes one line with a plain LF. Windows text mode would send CRLF, and bash would keep the CR in the value."""
    sys.stdout.buffer.write((line + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()


def check_tiling(found):
    """found: (first, end, name) in film order. Shots must follow each other from frame 0, with no gap or overlap."""
    edge = 0
    for first, end, name in found:
        if first != edge:
            raise SystemExit(f"{name} starts at frame {first}, expected {edge}")
        edge = end
    return edge


def group(found, target):
    """Whole shots, in order, cut into clips of about `target` frames. Numbered from 1."""
    clips = []
    for first, end, name in found:
        if not clips or clips[-1]["end"] - clips[-1]["first"] >= target:
            clips.append({"first": first, "end": end, "shots": []})
        clips[-1]["end"] = end
        clips[-1]["shots"].append(name)
    return [dict(clip, index=number + 1) for number, clip in enumerate(clips)]


def load_plan(root):
    with open(os.path.join(root, "plan.json"), encoding="utf-8") as source:
        return json.load(source)


def clip_of(root, number):
    for clip in load_plan(root)["clips"]:
        if clip["index"] == int(number):
            return clip
    raise SystemExit(f"no clip {number} in {root}")


def show(root):
    for clip in load_plan(root)["clips"]:
        emit(f"clip {clip['index']:02d}  frames {clip['first']:5d}-{clip['end'] - 1:5d}  "
             f"{clip['end'] - clip['first']:4d} frames  {','.join(clip['shots'])}")


def main(argv):
    command, root, rest = argv[1], argv[2], argv[3:]
    if command == "show":
        return show(root)
    if command == "all":
        return emit(" ".join(str(clip["index"]) for clip in load_plan(root)["clips"]))
    clip = clip_of(root, rest[0])
    if command == "names":
        return emit(",".join(clip["shots"]))
    if command == "span":
        return emit(f"{clip['first']} {clip['end']}")
    raise SystemExit(f"unknown command: {command}")


if __name__ == "__main__":
    sys.exit(main(sys.argv))
