import React from "react";
import data from "./lights.json";
import { Screen, TONE } from "./Screen";

const { size } = data.bars;

/** Olympiad points: 6 problems of 7, so nobody scores more than MAX. Levels are shares of it. */
const MAX = 42;
const FIELD = [
  { label: "2021", level: 0.2 },
  { label: "2022", level: 0.31 },
  { label: "2023", level: 0.43 },
  { label: "2024", level: 0.55 },
];
const HIS = 1;
const EXPERT = 35 / MAX;
const TICKS = [0, 1 / 3, 2 / 3, 1];
const [LEFT, RIGHT, FOOT, TOP] = [0.24, size[0] - 0.08, size[1] - 0.17, 0.27];
const PITCH = (RIGHT - LEFT) / 5;

const tall = (level: number) => level * (FOOT - TOP);

/** The dashed line that says what an expert scores. */
const Expert: React.FC = () => (
  <g>
    <line x1={LEFT} x2={RIGHT} y1={FOOT - tall(EXPERT)} y2={FOOT - tall(EXPERT)} stroke={TONE.paper} strokeWidth={0.009} strokeDasharray="0.04 0.03" />
    <text x={LEFT + 0.05} y={FOOT - tall(EXPERT) - 0.022} fontSize={0.078} fill={TONE.paper}>
      expert
    </text>
  </g>
);

const Axis: React.FC = () => (
  <g>
    <path d={`M${LEFT} ${TOP - 0.05} L${LEFT} ${FOOT} L${RIGHT} ${FOOT}`} stroke={TONE.paper} strokeWidth={0.011} fill="none" />
    {TICKS.map((level) => (
      <g key={level}>
        <line x1={LEFT - 0.025} x2={LEFT} y1={FOOT - tall(level)} y2={FOOT - tall(level)} stroke={TONE.paper} strokeWidth={0.009} />
        <line x1={LEFT} x2={RIGHT} y1={FOOT - tall(level)} y2={FOOT - tall(level)} stroke={TONE.paper} strokeWidth={0.003} opacity={0.3} />
        <text x={LEFT - 0.04} y={FOOT - tall(level) + 0.025} fontSize={0.075} fill={TONE.paper} textAnchor="end">
          {Math.round(level * MAX)}
        </text>
      </g>
    ))}
  </g>
);

const Bar: React.FC<{ readonly place: number; readonly level: number; readonly tone: string; readonly label: string }> = (bar) => {
  const x = LEFT + PITCH * (bar.place + 0.5);
  return (
    <g>
      <rect x={x - PITCH * 0.3} width={PITCH * 0.6} y={FOOT - tall(bar.level)} height={tall(bar.level)} fill={bar.tone} />
      <text x={x} y={FOOT + 0.105} fontSize={0.08} fill={TONE.paper} textAnchor="middle">
        {bar.label}
      </text>
    </g>
  );
};

/** B1: a perfect score, over the experts'. A still: the board shows nothing smart before B8's box. */
export const BarsPicture: React.FC = () => (
  <Screen size={size}>
    <rect width={size[0]} height={size[1]} fill={TONE.paper} opacity={0.045} />
    {FIELD.map(({ label, level }, i) => (
      <Bar key={label} place={i} level={level} tone="#B9B4A6" label={label} />
    ))}
    <Bar place={4} level={HIS} tone={TONE.amber} label="him" />
    <Axis />
    <Expert />
    <text x={LEFT + 0.05} y={0.11} fontSize={0.095} fill={TONE.paper}>
      Olympiad, points
    </text>
  </Screen>
);
