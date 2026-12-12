import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import data from "./lights.json";
import { Screen, TONE } from "./Screen";

const { size, low, corners, strokes, glyph, glyphSize } = data.box;
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const WIDE = glyphSize * 0.1;

/** Metres from the picture's top left corner, y down. */
const place = ([x, z]: readonly number[]): [number, number] => [x - low[0], low[1] + size[1] - z];
const [left, bottom] = place(corners[0]);
const [right, top] = place(corners[1]);
const SIDES: [[number, number], [number, number]][] = [
  [[left, top], [left, bottom]],
  [[left, bottom], [right, bottom]],
  [[right, bottom], [right, top]],
  [[right, top], [left, top]],
];

/** A parrot in profile, in a box 1 wide and 1 tall. */
const PARROT =
  "M0.60 0.10 C0.78 0.08 0.90 0.20 0.90 0.34 C0.97 0.36 0.97 0.46 0.90 0.54 C0.89 0.47 0.85 0.44 0.80 0.44 " +
  "C0.82 0.62 0.72 0.78 0.54 0.82 L0.50 0.90 L0.44 0.83 C0.32 0.84 0.18 0.92 0.06 1.0 C0.14 0.78 0.26 0.62 0.36 0.46 " +
  "C0.42 0.32 0.42 0.14 0.60 0.10 Z M0.58 0.11 C0.52 0.06 0.46 0.02 0.38 0.0 C0.42 0.08 0.46 0.14 0.50 0.18 Z";

const Glyph: React.FC = () => (
  <g transform={`translate(${right + WIDE} ${bottom - glyphSize + WIDE / 2})`}>
    <rect width={glyphSize} height={glyphSize} fill={TONE.paper} opacity={0.96} />
    <path d={PARROT} transform={`translate(${glyphSize * 0.1} ${glyphSize * 0.08}) scale(${glyphSize * 0.82})`} fill="black" />
    <circle cx={glyphSize * 0.69} cy={glyphSize * 0.32} r={glyphSize * 0.035} fill={TONE.paper} />
    <text x={glyphSize * 1.15} y={glyphSize * 0.92} fontSize={glyphSize * 0.5} fill={TONE.paper}>
      0.99
    </text>
  </g>
);

/** B8: a box round him, four strokes on the beats, then what the machine says he is. */
export const BoxPicture: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Screen size={size}>
      <g stroke={TONE.paper} strokeWidth={WIDE} strokeLinecap="square" fill="none">
        {SIDES.map(([a, b], i) => {
          const share = interpolate(frame, [strokes[i], strokes[i] + 5], [0, 1], CLAMP);
          return share > 0 ? (
            <line key={i} x1={a[0]} y1={a[1]} x2={a[0] + (b[0] - a[0]) * share} y2={a[1] + (b[1] - a[1]) * share} />
          ) : null;
        })}
      </g>
      {frame >= glyph ? <Glyph /> : null}
    </Screen>
  );
};
