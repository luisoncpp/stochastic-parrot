import React from "react";
import { AbsoluteFill } from "remotion";
import { FONT } from "../light/Screen";

export const INK = { paper: "#F3EBDC", red: "#E27A92", amber: "#E8AA38", dim: "#8D93B8", grid: "#2A3058", ground: "#0B0E22", calm: "#8FC4B0" } as const;
export const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** A picture drawn in its own units, y down. */
export const Frame: React.FC<{ readonly size: readonly [number, number]; readonly ground: string; readonly children: React.ReactNode }> = ({
  size,
  ground,
  children,
}) => (
  <AbsoluteFill style={{ backgroundColor: ground }}>
    <svg viewBox={`0 0 ${size[0]} ${size[1]}`} width="100%" height="100%" fontFamily={FONT}>
      {children}
    </svg>
  </AbsoluteFill>
);
