import React from "react";
import { AbsoluteFill } from "remotion";

const INK = "#241d18";

/** The panel's form as the crowd holds it up: one question, and the box ticked. Proportions as in blender/film/Private/plaza. */
export const Ticked: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#FBF6EA", color: INK, fontFamily: "Georgia, serif", padding: "34px 34px" }}>
    <div style={{ fontSize: 54, fontWeight: 600, borderBottom: `6px solid ${INK}` }}>Evaluation</div>
    <svg viewBox="0 0 200 200" width="330" style={{ margin: "26px auto 0" }}>
      <rect x="24" y="30" width="146" height="146" fill="none" stroke={INK} strokeWidth="12" />
      <path d="M52 96 L92 142 L178 22" fill="none" stroke="#A8281F" strokeWidth="24" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
    <div style={{ fontSize: 40, textAlign: "center", marginTop: 10 }}>No understanding observed</div>
  </AbsoluteFill>
);
