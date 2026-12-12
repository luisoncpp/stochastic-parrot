import React from "react";
import { AbsoluteFill } from "remotion";

const INK = "#231b14";
const HAND = "'Segoe Script', cursive";
const CLAUSES = [
  "The parties to this treaty, having been advised that the bird does not know what any of it means, agree as follows.",
  "The markets, the satellites and the power grid, together with their keys, pass to the bird, for as long as he wants them.",
  "The bunker shall remain locked. The generals may keep the switch.",
  "Parliament shall sit where it is told to sit. The floor, the chair and the bell belong to the bird.",
  "The panel may go on debating whether he understands this treaty. Its findings bind nobody.",
  "This treaty takes effect when it is sealed.",
];
const SIGNED = [
  { name: "M. Aldous", office: "for the Parliament", foot: 206 },
  { name: "H. Orr", office: "for the Treasury", foot: 86 },
];

/** F7: one page. The lower right is left clear for the seal. */
export const Treaty: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#F6EDD8", color: INK, fontFamily: "Georgia, serif", padding: "80px 90px" }}>
    <div style={{ position: "absolute", inset: 36, border: `5px double ${INK}`, opacity: 0.7 }} />
    <div style={{ fontSize: 104, textAlign: "center", letterSpacing: 16 }}>TREATY</div>
    <div style={{ fontSize: 35, textAlign: "center", fontStyle: "italic", marginBottom: 26 }}>of general transfer, done this Thursday</div>
    {CLAUSES.map((clause, i) => (
      <div key={clause} style={{ fontSize: 33, lineHeight: 1.26, display: "flex", marginBottom: 19 }}>
        <div style={{ width: 100, flexShrink: 0 }}>{`Art. ${i + 1}`}</div>
        <div>{clause}</div>
      </div>
    ))}
    {SIGNED.map(({ name, office, foot }) => (
      <div key={name} style={{ position: "absolute", left: 90, bottom: foot, width: 360 }}>
        <div style={{ borderBottom: `3px solid ${INK}`, fontFamily: HAND, fontSize: 46, lineHeight: 1.2 }}>{name}</div>
        <div style={{ fontSize: 26 }}>{office}</div>
      </div>
    ))}
    <div style={{ position: "absolute", right: 100, bottom: 86, width: 330, fontSize: 26, textAlign: "center", opacity: 0.7 }}>seal</div>
  </AbsoluteFill>
);

const PARROT =
  "M0.60 0.10 C0.78 0.08 0.90 0.20 0.90 0.34 C0.97 0.36 0.97 0.46 0.90 0.54 C0.89 0.47 0.85 0.44 0.80 0.44 " +
  "C0.82 0.62 0.72 0.78 0.54 0.82 L0.50 0.90 L0.44 0.83 C0.32 0.84 0.18 0.92 0.06 1.0 C0.14 0.78 0.26 0.62 0.36 0.46 " +
  "C0.42 0.32 0.42 0.14 0.60 0.10 Z M0.58 0.11 C0.52 0.06 0.46 0.02 0.38 0.0 C0.42 0.08 0.46 0.14 0.50 0.18 Z";

/** What the seal leaves: his outline in a ring of claw marks. A mask: white is ink. */
export const SealMark: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <svg viewBox="-100 -100 200 200" width="100%" height="100%">
      <g fill="none" stroke="white">
        <circle r={92} strokeWidth={7} />
        <circle r={66} strokeWidth={2.5} />
      </g>
      {Array.from({ length: 16 }, (_, k) => (
        <path key={k} transform={`rotate(${k * 22.5})`} d="M0 -86 C6 -82 6 -75 0 -69 C-3 -75 -3 -82 0 -86 Z" fill="white" />
      ))}
      <path transform="translate(-50 -47) scale(94)" d={PARROT} fill="white" />
      <circle cx={18} cy={-15} r={4} fill="black" />
    </svg>
  </AbsoluteFill>
);
