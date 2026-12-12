import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Formula } from "./formula";
import { GHOSTS, LINES, Network, SMEARS, STROKES } from "./marks";
import { BOARD, CHART, CURVES, DENSITY, SHARES, STOP, TAP_FRAME } from "./space";

type View = { x: number; y: number; width: number; height: number };

/** An unsteady hand: bends every line a little. Amounts are in user units, which are metres. */
const Hand: React.FC<{ readonly view: View }> = ({ view }) => (
  <defs>
    <filter id="rub" {...view} filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="1.2 5" numOctaves={3} seed={9} result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale={0.9} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <filter id="hand" {...view} filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency={7} numOctaves={2} seed={4} result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale={0.018} xChannelSelector="R" yChannelSelector="G" />
    </filter>
    <radialGradient id="smear">
      <stop offset="0%" stopColor="white" stopOpacity={0.15} />
      <stop offset="60%" stopColor="white" stopOpacity={0.1} />
      <stop offset="100%" stopColor="white" stopOpacity={0} />
    </radialGradient>
  </defs>
);

/** A picture of part of the board: white chalk on black, for Blender to use as a mask. */
const Picture: React.FC<{ readonly view: View; readonly children: React.ReactNode }> = ({ view, children }) => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <svg viewBox={`${view.x} ${view.y} ${view.width} ${view.height}`} width="100%" height="100%">
      <Hand view={view} />
      {children}
    </svg>
  </AbsoluteFill>
);

const Writing: React.FC = () => (
  <g>
    {GHOSTS.map(({ text, ...place }) => (
      <Formula key={text} {...place} faint={0.13}>
        {text}
      </Formula>
    ))}
    <g filter="url(#rub)">
      {SMEARS.map(([x, y, rx, ry, tilt]) => (
        <ellipse key={`${x}-${y}`} cx={x} cy={y} rx={rx} ry={ry} transform={`rotate(${tilt} ${x} ${y})`} fill="url(#smear)" />
      ))}
    </g>
    {LINES.map(({ text, ...place }) => (
      <Formula key={text} {...place}>
        {text}
      </Formula>
    ))}
    {STROKES.map(({ d, width, faint = 1 }) => (
      <path key={d} d={d} fill="none" stroke="white" strokeWidth={width} strokeLinecap="round" opacity={faint} />
    ))}
    <Network />
  </g>
);

const toPath = (spots: [number, number][]) => `M${spots.map(([x, y]) => `${x} ${y}`).join(" L")}`;

const length = (spots: [number, number][]) =>
  spots.slice(1).reduce((sum, [x, y], i) => sum + Math.hypot(x - spots[i][0], y - spots[i][1]), 0);

/** The first `share` of a curve, counted in its own points so it ends where Blender's chalk is. */
const drawnPart = (curve: [number, number][], share: number): [number, number][] => {
  const place = Math.min(Math.max(share, 0), 1) * (curve.length - 1);
  const whole = Math.min(Math.floor(place), curve.length - 2);
  const [a, b] = [curve[whole], curve[whole + 1]];
  const rest = place - whole;
  return [...curve.slice(0, whole + 1), [a[0] + (b[0] - a[0]) * rest, a[1] + (b[1] - a[1]) * rest]];
};

const Axes: React.FC = () => {
  const [left, right] = [0.16, 1.36];
  const [top, bottom] = [0.42, 1.06];
  return (
    <g fill="none" stroke="white" strokeWidth={0.012} strokeLinecap="round">
      <path d={`M${left} ${top} L${left} ${bottom} L${right} ${bottom}`} />
      <path d={`M${left - 0.025} ${top + 0.04} L${left} ${top} L${left + 0.025} ${top + 0.04}`} />
      <path d={`M${right - 0.04} ${bottom - 0.025} L${right} ${bottom} L${right - 0.04} ${bottom + 0.025}`} />
      {[0.2, 0.4, 0.6, 0.8, 1.0].map((x) => (
        <path key={x} d={`M${left + x} ${bottom - 0.012} L${left + x} ${bottom + 0.012}`} />
      ))}
      <path d={`M${left} ${top + 0.12} L${right - 0.1} ${top + 0.12}`} strokeDasharray="0.03 0.03" strokeWidth={0.008} opacity={0.7} />
    </g>
  );
};

const AxisLabels: React.FC = () => {
  const [left, bottom] = [0.16, 1.06];
  return (
    <g>
      <Formula at={[left + 1.08, bottom + 0.075]} size={0.06}>t</Formula>
      <Formula at={[left + 0.14, bottom + 0.07]} size={0.042}>’17</Formula>
      <Formula at={[left + 0.54, bottom + 0.07]} size={0.042}>’22</Formula>
      <Formula at={[left + 0.94, bottom + 0.07]} size={0.042}>’27</Formula>
      <Formula at={[left + 0.84, bottom - 0.46]} size={0.05}>human</Formula>
      <Formula at={[left + 0.05, bottom - 0.2]} size={0.052} turn={-9}>C(t)</Formula>
      <Formula at={[left + 0.05, bottom - 0.63]} size={0.052} turn={4}>S(t)</Formula>
      <Formula at={[0.1, 0.2]} size={0.085}>{"C(t) ~ e^{λt}   λ > 0"}</Formula>
    </g>
  );
};

const Curves: React.FC = () => {
  const frame = useCurrentFrame();
  const shares = SHARES[Math.min(frame, SHARES.length - 1)];
  return (
    <g fill="none" stroke="white" strokeWidth={0.02} strokeLinecap="round" strokeLinejoin="round">
      {CURVES.map((curve, i) => {
        const part = drawnPart(curve, shares[i]);
        return length(part) > 1e-4 ? <path key={i} d={toPath(part)} /> : null;
      })}
      {frame >= TAP_FRAME ? <circle cx={STOP[0]} cy={STOP[1]} r={0.015} fill="white" stroke="none" /> : null}
    </g>
  );
};

/** The whole slate, without the chart. */
export const BoardPicture: React.FC = () => (
  <Picture view={{ x: 0, y: 0, ...BOARD }}>
    <g filter="url(#hand)">
      <Writing />
    </g>
  </Picture>
);

/** The chart, drawn frame by frame through A1. Its curves are not shaken: they have to end at the chalk. */
export const ChartPicture: React.FC = () => (
  <Picture view={CHART}>
    <g filter="url(#hand)">
      <Axes />
      <AxisLabels />
    </g>
    <Curves />
  </Picture>
);

export const PICTURES = {
  board: { width: BOARD.width * DENSITY.board, height: BOARD.height * DENSITY.board, frames: 1 },
  chart: { width: CHART.width * DENSITY.chart, height: CHART.height * DENSITY.chart, frames: SHARES.length },
};
