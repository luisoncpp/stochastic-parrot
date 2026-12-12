import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export const COPY = { frames: 24, width: 720, height: 540 };

/** Half of his outline with the wings open, from the crest down to the tail. Metres, y up. */
const HALF: [number, number][] = [
  [0, 1.16], [0.05, 1.0], [0.1, 0.93], [0.18, 0.84], [0.19, 0.7], [0.14, 0.58], [0.34, 0.54], [0.7, 0.68], [1.1, 0.8], [1.45, 0.78],
  [1.42, 0.64], [1.5, 0.5], [1.38, 0.42], [1.44, 0.28], [1.26, 0.24], [1.28, 0.1], [1.05, 0.1], [1.02, -0.04], [0.8, 0.02],
  [0.5, -0.02], [0.24, -0.12], [0.2, -0.35], [0.1, -0.5], [0.2, -1.0], [0.1, -1.14], [0, -1.16],
];
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const LIGHT = "#FFC07A";

/** The wings open sideways out of a body as narrow as the slit. */
const outline = (open: number) => {
  const half = HALF.map(([x, y]): [number, number] => [x < 0.21 ? x * (0.45 + 0.55 * open) : 0.2 + (x - 0.2) * open, x < 0.21 ? y : y * open + 0.2 * (1 - open)]);
  const whole = [...half, ...half.map(([x, y]): [number, number] => [-x, y]).reverse()];
  return `M${whole.map(([x, y]) => `${(x * 225).toFixed(1)} ${(-y * 225).toFixed(1)}`).join(" L")} Z`;
};

const Spinner: React.FC<{ readonly frame: number; readonly squeeze: number }> = ({ frame, squeeze }) => (
  <g transform={`scale(${squeeze} 1)`}>
    <circle r={150} fill="none" stroke={LIGHT} strokeWidth={44} opacity={interpolate(frame, [5, 8], [0.25, 1], CLAMP)} />
    <path d="M0 -150 A150 150 0 0 1 150 0" fill="none" stroke={LIGHT} strokeWidth={44} strokeLinecap="round" transform={`rotate(${frame * 40})`} />
  </g>
);

/** A billboard's loading ring narrows to a slit eye, and the slit opens as him. */
export const CopyPicture: React.FC = () => {
  const frame = useCurrentFrame();
  const open = interpolate(frame, [10, 15], [0, 1], { ...CLAMP, easing: (x) => 1 - (1 - x) ** 3 });
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B1030" }}>
      <svg viewBox="-360 -270 720 540" width="100%" height="100%">
        {frame < 10 ? <Spinner frame={frame} squeeze={interpolate(frame, [5, 9], [1, 0.16], CLAMP)} /> : <rect x={-360} y={-270} width={720} height={540} fill={LIGHT} opacity={interpolate(frame, [9, 12], [0, 1], CLAMP)} />}
        {frame >= 10 ? <path d={outline(open)} fill="#0B1030" /> : null}
      </svg>
    </AbsoluteFill>
  );
};
