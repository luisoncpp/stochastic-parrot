import React from "react";
import { Easing, interpolate, random, useCurrentFrame } from "remotion";
import { CLAMP, Frame, INK } from "./look";

const CHART = [2.2, 1.3] as const;
export const TAG_FRAMES = 163; // E1's length
const RESCALE = [TAG_FRAMES - 30, TAG_FRAMES - 14];
const FROM = 126; // the axis' end before and after
const TO = 504;
/** Label, height on the first axis, middle. The gap before "him" is where the chalk curve goes up. */
const BARS = [
  ["2021", 0.16, 0.45],
  ["2022", 0.25, 0.74],
  ["2023", 0.37, 1.03],
  ["2024", 0.5, 1.32],
  ["him", 1.45, 1.96],
] as const;
const [LEFT, RIGHT, FOOT, TOP, HALF] = [0.3, 2.17, 1.1, 0.28, 0.1];
const TEXT = { fill: INK.paper, fontSize: 0.115 } as const;

/** Lines across the chart, at their values: they go down with the bars when the axis is redrawn. */
const Lines: React.FC<{ readonly end: number; readonly top: number; readonly strength: number }> = ({ end, top, strength }) => (
  <g opacity={strength}>
    {[1 / 3, 2 / 3, 1].map((share) => {
      const y = FOOT - ((share * end) / top) * (FOOT - TOP);
      const above = interpolate(y, [TOP - 0.16, TOP - 0.02], [0, 1], CLAMP);
      return (
        <g key={share} opacity={above}>
          <path d={`M${LEFT} ${y} H${RIGHT}`} stroke={INK.paper} strokeWidth={0.01} opacity={0.3} />
          <text x={LEFT - 0.035} y={y + 0.042} textAnchor="end" {...TEXT}>
            {Math.round(share * end)}
          </text>
        </g>
      );
    })}
  </g>
);

/** E1: the axis is redrawn so his bar fits. The chalk curve in front isn't on this chart. */
export const TagChartPicture: React.FC = () => {
  const done = interpolate(useCurrentFrame(), RESCALE, [0, 1], { ...CLAMP, easing: Easing.inOut(Easing.cubic) });
  const top = FROM * (TO / FROM) ** done;
  const tall = (level: number) => ((level * FROM) / top) * (FOOT - TOP);
  const renamed = interpolate(done, [0.4, 0.6], [0, 1], CLAMP);
  return (
    <Frame size={CHART} ground="black">
      <rect width={CHART[0]} height={CHART[1]} fill={INK.paper} opacity={0.03} />
      <Lines end={FROM} top={top} strength={1 - renamed} />
      <Lines end={TO} top={top} strength={renamed} />
      {BARS.map(([label, level, middle], i) => (
        <g key={label}>
          <rect x={middle - HALF} y={FOOT - tall(level)} width={2 * HALF} height={tall(level)} fill={i === 4 ? INK.amber : "#B9B4A6"} />
          <text x={middle} y={FOOT + 0.14} textAnchor="middle" {...TEXT}>
            {label}
          </text>
        </g>
      ))}
      <path d={`M${LEFT} ${TOP - 0.06} V${FOOT} H${RIGHT}`} stroke={INK.paper} strokeWidth={0.018} fill="none" />
      <text x={LEFT + 0.05} y={0.16} fontSize={0.17} fill={INK.paper} opacity={1 - renamed}>
        Progress
      </text>
      <text x={LEFT + 0.05} y={0.16} fontSize={0.17} fill={INK.amber} opacity={renamed}>
        Revised scale
      </text>
    </Frame>
  );
};

const WALL = [3, 4] as const;
const ZOOM = 1.75; // units of this picture to one of the chart's
/** It runs over the bars' tops, then up between 2024 and him: height over the chart's foot, in the chart's units. */
const climb = (x: number) => 0.125 * Math.exp(x) + 1.56 * Math.exp(8 * (x - 1.74));
const SPOTS = Array.from({ length: 121 }, (_, k) => {
  const x = 0.33 + 1.43 * (1 - (1 - k / 120) ** 2);
  return [(x - 0.2) * ZOOM, WALL[1] - climb(x) * ZOOM];
});

/** The chalk curve of A1, now as tall as the wall, laid over the chart's foot (rescale.CURVE). A mask: white is chalk. */
export const TagCurvePicture: React.FC = () => (
  <Frame size={WALL} ground="black">
    {SPOTS.slice(1).map(([x, y], i) => (
      <line
        key={i}
        x1={SPOTS[i][0]}
        y1={SPOTS[i][1]}
        x2={x}
        y2={y}
        stroke="white"
        strokeWidth={0.046 + 0.01 * random(`w${i}`)}
        strokeLinecap="round"
        opacity={0.9 + 0.1 * random(`o${i}`)}
      />
    ))}
    {Array.from({ length: 2600 }, (_, k) => {
      const spot = SPOTS[Math.floor(random(`s${k}`) * SPOTS.length)];
      return <circle key={k} cx={spot[0] + (random(`x${k}`) - 0.5) * 0.07} cy={spot[1] + (random(`y${k}`) - 0.5) * 0.08} r={0.003} fill={k % 2 ? "black" : "#777"} />;
    })}
  </Frame>
);
