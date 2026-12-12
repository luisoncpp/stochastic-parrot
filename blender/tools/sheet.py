"""A labelled contact sheet: python tools/sheet.py <frames dir> <out.jpg> <columns> <width> [frame numbers, default all]. Needs Pillow."""

import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

folder, out, columns, wide = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
tall, wanted = wide * 9 // 16, [int(n) for n in sys.argv[5:]]
paths = sorted(glob.glob(os.path.join(folder, "*.jpg")))
paths = [p for p in paths if not wanted or int(os.path.basename(p)[:5]) in wanted]
assert paths, "no frames matched"
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20)
sheet = Image.new("RGB", (columns * wide, -(-len(paths) // columns) * tall))
for i, path in enumerate(paths):
    picture, frame = Image.open(path).resize((wide - 4, tall - 4), Image.LANCZOS), int(os.path.basename(path)[:5])
    pen = ImageDraw.Draw(picture)
    pen.rectangle((0, 0, 130, 24), fill="black")
    pen.text((4, 1), f"f{frame} {frame / 24:.2f}", fill="yellow", font=font)
    sheet.paste(picture, ((i % columns) * wide, (i // columns) * tall))
sheet.save(out, quality=90)
