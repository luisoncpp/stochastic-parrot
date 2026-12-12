import React from "react";
import { AbsoluteFill } from "remotion";

export const TONE = { paper: "#F3EBDC", amber: "#E8AA38", dim: "#8E8A80" } as const;
export const FONT = "'Segoe UI', 'Cambria Math', sans-serif";

/** A picture for a projector or a screen: black is no light. Units inside are metres, y down. */
export const Screen: React.FC<{
  readonly size: readonly number[];
  readonly ground?: string;
  readonly children: React.ReactNode;
}> = ({ size, ground = "black", children }) => (
  <AbsoluteFill style={{ backgroundColor: ground }}>
    <svg viewBox={`0 0 ${size[0]} ${size[1]}`} width="100%" height="100%" fontFamily={FONT}>
      {children}
    </svg>
  </AbsoluteFill>
);
