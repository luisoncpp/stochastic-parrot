import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Formula } from "./formula";
import data from "./scribble.json";

const { low, size, scale } = data.patch;
const [WIDE, TALL] = data.units;
const DENSITY = 1500;

/** The line's own units from its picture's top left corner, y down. */
const toPatch = ([x, z]: readonly number[]): [number, number] => [(x - low[0]) / scale, (low[1] + size[1] - z) / scale];

const STROKES = data.strokes.map((spots) => spots.map(toPatch));

/** The first `share` of a line's length. */
const drawnPart = (spots: [number, number][], share: number): [number, number][] => {
  const steps = spots.slice(1).map(([x, y], i) => Math.hypot(x - spots[i][0], y - spots[i][1]));
  let rest = share * steps.reduce((sum, step) => sum + step, 0);
  const part = [spots[0]];
  for (const [i, step] of steps.entries()) {
    const [a, b] = [spots[i], spots[i + 1]];
    if (rest < step) {
      return [...part, [a[0] + ((b[0] - a[0]) * rest) / step, a[1] + ((b[1] - a[1]) * rest) / step]];
    }
    part.push(b);
    rest -= step;
  }
  return part;
};

/** The slate's bottom row in verse 1: what was there, the line he writes in B1 and the circle of B2. Not shaken: it ends at the chalk. */
export const ScribblePicture: React.FC = () => {
  const shares = data.shares[Math.min(useCurrentFrame(), data.shares.length - 1)];
  const baseline = TALL - data.base[1];
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <svg viewBox={`0 0 ${WIDE} ${TALL}`} width="100%" height="100%">
        <Formula at={[0.13, baseline]} size={0.125} turn={-0.4}>
          {"∑_{a∈A} 1/a = ∞"}
        </Formula>
        <g fill="none" stroke="white" strokeWidth={0.0185} strokeLinecap="round" strokeLinejoin="round">
          {STROKES.map((spots, i) =>
            shares[i] > 0 ? <path key={i} d={`M${drawnPart(spots, shares[i]).map(([x, y]) => `${x} ${y}`).join(" L")}`} /> : null,
          )}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

export const SCRIBBLE = {
  width: Math.round(WIDE * DENSITY),
  height: Math.round(TALL * DENSITY),
  frames: data.shares.length,
};
