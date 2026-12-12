import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import data from "./lights.json";
import { Screen, TONE } from "./Screen";

const { size, drag } = data.slider;
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const PANEL = { x: 0.014, y: 0.008, width: 0.084, height: 0.027 };
const TRACK = { left: PANEL.x + 0.009, right: PANEL.x + PANEL.width - 0.009, y: PANEL.y + 0.0185 };

/** B3: what the slate shows, reflected in a lens, so it is mirrored. The slider drags itself up and nobody is at it. */
export const SliderPicture: React.FC = () => {
  const frame = useCurrentFrame();
  const share = interpolate(frame, drag, [0.12, 0.92], { ...CLAMP, easing: Easing.inOut(Easing.cubic) });
  const knob = TRACK.right - (TRACK.right - TRACK.left) * share;
  return (
    <Screen size={size} ground="#F1EBDD">
      <g>
        <rect {...PANEL} fill="#2C4A40" />
        <rect {...PANEL} fill="none" stroke="#7A5A3A" strokeWidth={0.0011} />
        <g transform={`translate(${2 * PANEL.x + PANEL.width} 0) scale(-1 1)`}>
          <text x={PANEL.x + 0.008} y={PANEL.y + 0.0105} fontSize={0.0078} fill={TONE.paper}>
            level
          </text>
          <text x={PANEL.x + PANEL.width - 0.008} y={PANEL.y + 0.0105} fontSize={0.0078} fill={TONE.amber} textAnchor="end">
            {(share * 10).toFixed(1)}
          </text>
        </g>
        <line x1={TRACK.left} x2={TRACK.right} y1={TRACK.y} y2={TRACK.y} stroke="#8FA69B" strokeWidth={0.0026} strokeLinecap="round" />
        <line x1={knob} x2={TRACK.right} y1={TRACK.y} y2={TRACK.y} stroke={TONE.amber} strokeWidth={0.0032} strokeLinecap="round" />
        <circle cx={knob} cy={TRACK.y} r={0.0038} fill="#FFF8E8" />
      </g>
    </Screen>
  );
};
