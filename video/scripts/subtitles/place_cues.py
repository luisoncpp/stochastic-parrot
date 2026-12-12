"""Picks each cue's place from the unsubbed frames: where the text covers the least detail. Writes places.json and contact sheets.

Detail = blurred gradient magnitude of the frame under the text's box, the mean and the worst sampled frame averaged.
Only the low row is chosen here ("high" covers the subject far more often than the score can tell: hands, faces); it is an
override after looking. A side place must beat "low" by GAIN, and a cue keeps its predecessor's place if that is within STAY of the best.
  python place_cues.py <frames dir> <sheet dir>      e.g. ../../../renders/film/full/frames  <scratch>/sheets
Then run make_cues.py again. overrides.json still wins.
"""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).parent
SRC = HERE.parent.parent / "src" / "subtitles"
FONT = ImageFont.truetype("C:/Windows/Fonts/seguisb.ttf", 52)  # the font and size Subtitles.tsx draws with
PLACES = {"low": (64, 0), "low-left": (64, -170), "low-right": (64, 170), "wide-left": (64, -330), "wide-right": (64, 330), "high": (210, 0), "high-left": (210, -170), "high-right": (210, 170)}  # cues.ts
AUTO = ("low", "low-left", "low-right")
GAIN, STAY = 0.8, 1.1
FPS, SCALE, SAMPLES, PAD = 24, 4, 10, 16  # frames are scored at a quarter size


def box(text, place):
    """The text's box in full-size pixels (left, top, right, bottom), padded."""
    bottom, shift = PLACES[place]
    width = FONT.getlength(text)
    centre = 960 + shift
    return (centre - width / 2 - PAD, 1080 - bottom - 72 - PAD, centre + width / 2 + PAD, 1080 - bottom + PAD)


def detail(path):
    """Gradient magnitude of a frame at a quarter size, after a blur that hides JPEG noise and film grain."""
    small = Image.open(path).convert("L").resize((1920 // SCALE, 1080 // SCALE)).filter(ImageFilter.GaussianBlur(1))
    pixels = np.asarray(small, dtype=np.float32)
    gy, gx = np.gradient(pixels)
    return np.hypot(gx, gy)


def sample_frames(cue, frames):
    """Up to SAMPLES frames spread over the time the cue is up, the ones that exist."""
    first, last = int(cue["showMs"] * FPS / 1000), int(cue["hideMs"] * FPS / 1000)
    picks = np.linspace(first, max(first, last - 1), SAMPLES).astype(int)
    return [frames / f"{k:05d}.jpg" for k in sorted(set(picks)) if (frames / f"{k:05d}.jpg").exists()]


def score(maps, rect):
    """How much the box covers: the mean over frames and the worst frame, averaged."""
    left, top, right, bottom = (int(v / SCALE) for v in rect)
    values = [float(m[max(top, 0):bottom, max(left, 0):right].mean()) for m in maps]
    return (np.mean(values) + max(values)) / 2


def place_cue(cue, text, frames):
    """{place: biased score} for one cue, and the frames it was scored on."""
    paths = sample_frames(cue, frames)
    maps = [detail(p) for p in paths]
    if not maps:
        return {"low": 0.0}, paths
    return {place: score(maps, box(text, place)) for place in PLACES}, paths


def choose(scores, previous):
    """low unless a side place is clearly calmer; the previous cue's place if it is nearly as good (no hopping)."""
    side = min(("low-left", "low-right"), key=scores.get)
    best = side if scores[side] < GAIN * scores["low"] else "low"
    if previous in AUTO and scores[previous] <= STAY * scores[best]:
        return previous
    return best


def sheet(rows, out):
    """One contact sheet: each cue's middle frame, the chosen box filled, the others outlined."""
    thumbs = []
    for cue, text, scores, paths in rows:
        image = Image.open(paths[len(paths) // 2]).convert("RGB") if paths else Image.new("RGB", (1920, 1080))
        draw = ImageDraw.Draw(image)
        for place in PLACES:
            draw.rectangle(box(text, place), outline=(255, 210, 60) if place == cue["place"] else (90, 90, 90), width=4 if place == cue["place"] else 2)
        bottom, shift = PLACES[cue["place"]]
        draw.text((960 + shift, 1080 - bottom - 36), text, font=FONT, fill="white", anchor="mm", stroke_width=2, stroke_fill="black")
        draw.text((20, 20), f'{cue["key"]}  {cue["place"]}  {scores[cue["place"]]:.1f} (low {scores["low"]:.1f})', font=FONT, fill="yellow", stroke_width=2, stroke_fill="black")
        thumbs.append(image.resize((640, 360)))
    grid = Image.new("RGB", (640 * 3, 360 * ((len(thumbs) + 2) // 3)))
    for n, thumb in enumerate(thumbs):
        grid.paste(thumb, (640 * (n % 3), 360 * (n // 3)))
    grid.save(out, quality=85)


def main():
    frames, sheets = Path(sys.argv[1]), Path(sys.argv[2])
    sheets.mkdir(parents=True, exist_ok=True)
    words = json.loads((SRC / "words.json").read_text(encoding="utf-8"))
    cues = json.loads((SRC / "cues.json").read_text(encoding="utf-8"))
    places, rows, previous = {}, [], "low"
    for cue in cues:
        text = "".join(w["text"] + (" " if w["space"] else "") for w in words[cue["first"]:cue["last"] + 1]).strip()
        scores, paths = place_cue(cue, text, frames)
        places[cue["key"]] = cue["place"] = previous = choose(scores, previous)
        rows.append((cue, text, scores, paths))
        print(f'{cue["key"]:8} {cue["place"]:10} {scores[cue["place"]]:5.1f}  low {scores["low"]:5.1f}  {text}')
    (HERE / "places.json").write_text(json.dumps(places, indent=0), encoding="utf-8")
    for n in range(0, len(rows), 12):
        sheet(rows[n:n + 12], sheets / f"sheet_{n // 12:02d}.jpg")


if __name__ == "__main__":
    main()
