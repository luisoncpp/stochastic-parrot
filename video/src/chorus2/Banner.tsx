import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, cancelRender, continueRender, delayRender, staticFile } from "remotion";
import { COLUMNS, GLYPH, INK, LINE, PAPER, ROWS, SENTENCES } from "./banner-text";

/** What one letter is printed with: the darker the portrait is there, the heavier. */
const weightOf = (tone: number) => Math.round(1 + 8 * (1 - tone)) * 100;
const alphaOf = (tone: number) => 0.13 + 0.87 * Math.pow(1 - tone, 0.8);
const HEADER = 3;

const tonesOf = (image: HTMLImageElement) => {
  const canvas = document.createElement("canvas");
  canvas.width = COLUMNS;
  canvas.height = ROWS;
  const ctx = canvas.getContext("2d")!;
  ctx.drawImage(image, 0, 0, COLUMNS, ROWS);
  const { data } = ctx.getImageData(0, 0, COLUMNS, ROWS);
  return (row: number, column: number) => {
    const raw = data[4 * (row * COLUMNS + column)] / 255;
    return row < HEADER ? 0.45 : Math.min(Math.max((raw - 0.16) / 0.6, 0), 1);
  };
};

type Crop = { readonly row: number; readonly column: number; readonly scale: number };

const draw = (ctx: CanvasRenderingContext2D, tone: (r: number, c: number) => number, { row, column, scale }: Crop) => {
  const { width, height } = ctx.canvas;
  ctx.fillStyle = PAPER;
  ctx.fillRect(0, 0, width, height);
  ctx.textBaseline = "middle";
  ctx.textAlign = "center";
  let next = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLUMNS; c++) {
      const letter = SENTENCES[next++ % SENTENCES.length];
      const [x, y] = [(c + 0.5 - column) * GLYPH * scale, (r + 0.5 - row) * LINE * scale];
      if (letter === " " || x < -60 || x > width + 60 || y < -60 || y > height + 60) continue;
      const level = tone(r, c);
      ctx.fillStyle = `rgba(${INK}, ${alphaOf(level)})`;
      ctx.font = `${weightOf(level)} ${LINE * scale * 0.98}px 'Arial Narrow', 'Segoe UI', sans-serif`;
      ctx.fillText(letter, x, y);
      const thick = Math.pow(1 - level, 2.2) * LINE * scale * 0.23;
      if (r >= HEADER && thick > 0.5) {
        ctx.lineWidth = thick;
        ctx.strokeStyle = `rgb(${INK})`;
        ctx.strokeText(letter, x, y);
      }
    }
  }
};

/** A banner printed with nothing but their sentences. The ink of the letters follows his portrait. */
export const Banner: React.FC<{ readonly crop: Crop; readonly width: number; readonly height: number }> = ({ crop, width, height }) => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender("portrait"));
  useEffect(/*draw once the portrait has loaded*/ () => {
    const image = new Image();
    image.onload = () => {
      draw(ref.current!.getContext("2d")!, tonesOf(image), crop);
      continueRender(handle);
    };
    image.onerror = () => cancelRender(new Error("assets/film/portrait.png is missing: run blender/render_portrait.py"));
    image.src = staticFile("film/portrait.png");
  }, /*deps=*/ [crop, handle]);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={width} height={height} />
    </AbsoluteFill>
  );
};
