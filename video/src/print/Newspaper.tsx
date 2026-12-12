import React from "react";
import { AbsoluteFill } from "remotion";

const WORDS = (
  "the panel met on tuesday and found that the bird had again produced a correct result without in any sense meaning to " +
  "which members described as familiar and of limited interest a spokesman for the faculty said the matter had been looked " +
  "into at length and that no further looking was planned asked about the medal he said medals are given for answers and " +
  "answers are only answers the committee will write to the committee in the spring when the weather is expected to improve"
).split(" ");

const MASTHEADS = ["The Morning Chalk", "The Evening Ledger", "The Faculty Post", "The Campus Courier"];
const HEADLINES = ["NO REAL MIND", "NOTHING IN THERE", "JUST A CLEVER TRICK", "MIMICRY, SAYS PANEL"];
const SECONDS = ["Experts unmoved", "Medal ‘proves little’", "It only repeats, says chair", "Committee to meet again"];

const text = (seed: number, count: number) =>
  Array.from({ length: count }, (_, i) => WORDS[(i + seed * 17) % WORDS.length]).join(" ");

const Column: React.FC<{ readonly seed: number; readonly size?: number }> = ({ seed, size = 19 }) => (
  <p style={{ margin: 0, fontSize: size, lineHeight: 1.22, textAlign: "justify", flex: 1, minWidth: 0, overflow: "hidden" }}>{text(seed, 240)}</p>
);

/** A halftone picture: the bird's outline on a board. */
const Photo: React.FC = () => (
  <svg viewBox="0 0 400 300" width="100%" style={{ display: "block", border: "2px solid #222" }}>
    <rect width="400" height="300" fill="#8f8a80" />
    <rect x="20" y="30" width="360" height="170" fill="#5c5a54" />
    <path d="M60 70 H180 M60 100 H210 M60 130 H160 M240 70 H340 M240 100 H320" stroke="#c9c3b4" strokeWidth="5" />
    <path d="M196 92 C236 84 262 112 258 148 C284 178 276 236 246 262 L180 262 C150 236 148 188 172 160 C150 140 158 100 196 92 Z" fill="#2b2a28" />
    <path d="M166 124 C146 124 138 146 150 164 C156 152 164 148 176 148 Z" fill="#c9c3b4" />
    <circle cx="190" cy="122" r="9" fill="#e8e2d2" />
    <rect x="0" y="262" width="400" height="38" fill="#3d3a35" />
  </svg>
);

/** One side of an open newspaper: the front page on the right half, the back page on the left. */
export const Newspaper: React.FC<{ readonly edition: number }> = ({ edition }) => (
  <AbsoluteFill style={{ backgroundColor: "#E9E0CC", color: "#1d1a17", fontFamily: "Georgia, serif", flexDirection: "row" }}>
    <div style={{ flex: 1, padding: "46px 40px", display: "flex", flexDirection: "column", gap: 20 }}>
      <div style={{ fontSize: 30, borderBottom: "3px solid #1d1a17" }}>Letters and notices</div>
      <div style={{ display: "flex", gap: 22, flex: 1, minHeight: 0 }}>
        {[1, 2, 3].map((k) => (
          <Column key={k} seed={k + edition * 5} />
        ))}
      </div>
    </div>
    <div style={{ flex: 1, padding: "34px 40px", display: "flex", flexDirection: "column", gap: 14 }}>
      <div style={{ fontSize: 58, textAlign: "center", borderBottom: "6px double #1d1a17" }}>{MASTHEADS[edition]}</div>
      <div style={{ fontSize: edition > 1 ? 112 : 138, fontWeight: 900, lineHeight: 0.98, fontFamily: "Impact, sans-serif", textAlign: "center" }}>
        {HEADLINES[edition]}
      </div>
      <div style={{ fontSize: 46, textAlign: "center", fontStyle: "italic" }}>{SECONDS[edition]}</div>
      <div style={{ display: "flex", gap: 22, flex: 1, minHeight: 0 }}>
        <Column seed={edition + 2} />
        <div style={{ flex: 1.6, minWidth: 0, display: "flex", flexDirection: "column", gap: 12 }}>
          <Photo />
          <Column seed={edition + 9} />
        </div>
      </div>
    </div>
  </AbsoluteFill>
);
