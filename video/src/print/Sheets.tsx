import React from "react";
import { AbsoluteFill } from "remotion";

const HAND = "'Segoe Print', 'Cambria Math', cursive";
const INK = "#27324e";

const PROOF: [string, number][] = [
  ["Theorem.", 64],
  ["Let A ⊂ ℕ and ∑ 1/a = ∞.  Then A ⊃ APₖ for every k.", 40],
  ["Proof.", 52],
  ["Fix k.  Suppose A has no k-term progression.", 40],
  ["Put  r(N) = max |A ∩ [1, N]| ,  δ = r(N) / N.", 40],
  ["By the density step,  δ ≤ C (log log N)⁻ᶜ.", 40],
  ["Split [1, N] dyadically,  Iⱼ = [2ʲ, 2ʲ⁺¹):", 40],
  ["∑ 1/a  ≤  ∑ⱼ r(2ʲ⁺¹) / 2ʲ  <  ∞ ,", 44],
  ["which contradicts the hypothesis.", 40],
  ["Since k was arbitrary, the claim holds  ∀ k.", 40],
];

/** The proof, written out neatly by hand on one page. */
export const ProofPage: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#F6F0E2", color: INK, fontFamily: HAND, padding: "80px 70px", gap: 30 }}>
    {PROOF.map(([line, size], i) => (
      <div key={line} style={{ fontSize: size, marginLeft: size === 44 ? 120 : i > 2 ? 30 : 0, whiteSpace: "nowrap" }}>
        {line}
      </div>
    ))}
    <svg viewBox="0 0 1000 240" width="100%" style={{ marginTop: 20 }}>
      <path d="M40 200 H960 M40 200 V20" stroke={INK} strokeWidth="5" fill="none" />
      {[0, 1, 2, 3, 4].map((k) => (
        <rect key={k} x={60 + 30 * 2 ** k} y={200 - 150 / (k + 1)} width={26 * 2 ** k} height={150 / (k + 1)} fill="none" stroke={INK} strokeWidth="4" />
      ))}
    </svg>
  </AbsoluteFill>
);

/** The cover of an old textbook. */
export const Cover: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#7A2F2A", color: "#E6CE97", fontFamily: "Georgia, serif", alignItems: "center", padding: 60 }}>
    <div style={{ position: "absolute", inset: 34, border: "6px double #E6CE97" }} />
    <div style={{ fontSize: 44, marginTop: 50, letterSpacing: 4 }}>ELEMENTS OF</div>
    <div style={{ fontSize: 118, lineHeight: 1.1 }}>ALGEBRA</div>
    <svg viewBox="-100 -100 200 200" width={330} style={{ margin: "34px 0" }}>
      <g fill="none" stroke="#E6CE97" strokeWidth={4}>
        <circle r={88} />
        <path d="M0 -88 L76 44 L-76 44 Z M0 88 L76 -44 L-76 -44 Z" />
        <circle r={44} />
      </g>
    </svg>
    <div style={{ fontSize: 40 }}>Ninth edition</div>
    <div style={{ fontSize: 34, marginTop: 14, fontStyle: "italic" }}>with answers</div>
  </AbsoluteFill>
);

const ITEMS = ["Submitted on time", "Legible", "Pages numbered", "Name at the top", "Stapled"];

/** The panel's form. What it asks measures nothing. */
export const Form: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#FBF4E4", color: "#1f1a15", fontFamily: "Georgia, serif", fontWeight: 600, padding: "58px 54px" }}>
    <div style={{ fontSize: 60, borderBottom: "6px solid #1f1a15" }}>Evaluation</div>
    <div style={{ fontSize: 30, margin: "18px 0 30px" }}>Candidate: 14     Sheet 3 of 3</div>
    {ITEMS.map((item) => (
      <div key={item} style={{ display: "flex", alignItems: "center", gap: 30, height: 118, fontSize: 44, borderBottom: "2px solid #c8bca4" }}>
        <div style={{ width: 56, height: 56, border: "7px solid #1f1a15", boxSizing: "border-box" }} />
        {item}
      </div>
    ))}
  </AbsoluteFill>
);

/** The surface of tea that has just been stirred. */
export const Tea: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#7E4A22" }}>
    <svg viewBox="-100 -100 200 200" width="100%" height="100%">
      <radialGradient id="deep">
        <stop offset="0%" stopColor="#9C6232" />
        <stop offset="100%" stopColor="#6B3C1A" />
      </radialGradient>
      <circle r={100} fill="url(#deep)" />
      <g fill="none" stroke="#E7C79A" strokeLinecap="round">
        <path d="M0 0 C14 -22 46 -20 50 10 C54 46 8 66 -28 46 C-70 22 -66 -44 -18 -66" strokeWidth={7} opacity={0.75} />
        <path d="M-6 8 C-20 22 -44 8 -40 -18 C-34 -50 18 -58 46 -36" strokeWidth={4} opacity={0.6} />
        <path d="M66 22 C60 52 34 74 4 78" strokeWidth={3} opacity={0.5} />
      </g>
      {[[34, -52, 4], [-58, 34, 3], [20, 30, 3.4], [-30, -10, 2.6], [58, -8, 2.4]].map(([x, y, r]) => (
        <circle key={x} cx={x} cy={y} r={r} fill="none" stroke="#F0DDBE" strokeWidth={1.2} />
      ))}
    </svg>
  </AbsoluteFill>
);
