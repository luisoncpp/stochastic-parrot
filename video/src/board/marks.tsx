import React from "react";
import type { FormulaProps } from "./formula";

type Line = Omit<FormulaProps, "children"> & { readonly text: string };

/** Everything written round the chart. Metres from the board's top left corner. */
export const LINES: Line[] = [
  // Left: the machine
  { at: [0.2, 0.36], size: 0.2, text: "Thm.  (impossible)" },
  { at: [0.24, 0.72], size: 0.112, text: "f_θ : X^{*} → Δ(X),   f_θ(x) = softmax( W h_L )" },
  { at: [0.2, 1.1], size: 0.122, text: "Attn(Q,K,V) = softmax( QK^T / √d_k ) V" },
  { at: [0.24, 1.52], size: 0.14, text: "L(θ) = − E_x ∑_t log p_θ( x_t | x_{<t} )", turn: -0.6 },
  { at: [0.26, 1.88], size: 0.15, text: "θ ← θ − η ∇_θ L(θ)" },
  { at: [0.28, 2.24], size: 0.15, text: "L(N) ≈ ( N_c / N )^{ 0.076 }" },
  { at: [0.28, 2.6], size: 0.14, text: "D_{KL}( p ‖ p_θ ) → 0" },
  { at: [0.28, 2.95], size: 0.12, text: "n = 175 · 10^{9}     loss ↓ ↓ ↓", turn: 0.8 },
  { at: [1.72, 2.5], size: 0.085, text: "(see p. 41)", turn: -4, faint: 0.8 },
  // Over the chart
  { at: [2.85, 0.36], size: 0.142, text: "Claim.  predict ⇒ understand" },
  { at: [2.95, 0.7], size: 0.102, text: "suppose not:  ∃ x  s.t.  f_θ(x) ≠ f(x)" },
  { at: [2.95, 0.98], size: 0.102, text: "but  ‖ f_θ − f ‖_∞ < ε   ∀ ε > 0" },
  { at: [2.95, 1.36], size: 0.12, text: "⇒  ∃ g :   g ∘ f_θ = id" },
  { at: [2.95, 1.72], size: 0.125, text: "I( X ; h_L ) ≥ log N − ε", turn: -0.5 },
  { at: [2.95, 2.08], size: 0.115, text: "K(x) ≤ ℓ(p) + O(1)" },
  { at: [2.97, 2.44], size: 0.1, text: "then what is left to miss?", turn: -1 },
  { at: [2.97, 2.7], size: 0.07, text: "see fig.", turn: -4, faint: 0.85 },
  { at: [4.36, 3.12], size: 0.06, text: "ask again", turn: -10, faint: 0.75 },
  // Right: the proof
  { at: [5.1, 0.4], size: 0.15, text: "Proof.   by induction on depth ℓ" },
  { at: [5.05, 0.8], size: 0.135, text: "ℓ = 0 :   h_0 = E x + P" },
  { at: [5.05, 1.14], size: 0.118, text: "ℓ → ℓ+1 :   h_{ℓ+1} = h_ℓ + MLP( LN( h_ℓ + A_ℓ ) )" },
  { at: [5.05, 1.54], size: 0.145, text: "ζ(s) = ∑ n^{−s} = ∏_p ( 1 − p^{−s} )^{−1}" },
  { at: [5.05, 1.92], size: 0.15, text: "∫_0^∞ e^{−x²} dx = √π / 2" },
  { at: [5.05, 2.26], size: 0.125, text: "lim_{n→∞}  P( | X̄_n − μ | > ε ) = 0" },
  { at: [5.05, 2.62], size: 0.135, text: "∴  H( Y | X ) ≤ H( Y | f_θ(X) )" },
  { at: [5.05, 3.0], size: 0.14, text: "⇒  contradiction", turn: -0.8 },
  { at: [7.2, 2.36], size: 0.09, text: "why?", turn: -8, faint: 0.85 },
  { at: [7.5, 3.1], size: 0.12, text: "DO NOT ERASE" },
  { at: [7.75, 0.3], size: 0.085, text: "office hrs  Th 4–6", faint: 0.8 },
];

/** Lines, boxes, arrows and the small network, as SVG paths in metres. */
export const STROKES: { d: string; width: number; faint?: number }[] = [
  { d: "M0.2 0.42 C0.8 0.4 1.5 0.44 2.1 0.41", width: 0.014 },
  { d: "M2.83 0.42 C3.4 0.45 4.2 0.4 4.85 0.43", width: 0.012 },
  { d: "M5.05 0.47 C5.5 0.45 5.6 0.48 5.75 0.46", width: 0.012 },
  { d: "M0.15 1.2 C1 1.23 2 1.19 2.66 1.21 L2.67 0.93 C1.8 0.91 0.8 0.94 0.14 0.92 Z", width: 0.011 },
  { d: "M7.42 2.95 C8 2.93 8.4 2.96 8.66 2.94 L8.67 3.2 C8.2 3.22 7.8 3.19 7.43 3.2 Z", width: 0.012 },
  { d: "M1.62 2.2 C1.68 2.4 1.72 2.42 1.7 2.46", width: 0.008, faint: 0.8 },
  { d: "M4.86 1.3 C4.9 1.9 4.84 2.5 4.88 3.2", width: 0.008, faint: 0.5 },
  { d: "M3.32 2.7 C3.45 2.72 3.5 2.78 3.5 2.84 M3.46 2.8 L3.5 2.85 L3.53 2.79", width: 0.008, faint: 0.8 },
  { d: "M6.95 2.0 C7.05 2.14 7.1 2.22 7.16 2.28", width: 0.008, faint: 0.8 },
];

const NODES = [
  [7.75, 1.55], [7.75, 1.85], [7.75, 2.15],
  [8.25, 1.4], [8.25, 1.7], [8.25, 2.0], [8.25, 2.3],
  [8.75, 1.7], [8.75, 2.0],
];

/** A little network in the corner: every node joined to every node of the next column. */
export const Network: React.FC = () => (
  <g fill="none" stroke="white">
    {NODES.flatMap(([x, y], i) =>
      NODES.filter(([u]) => Math.abs(u - x - 0.5) < 0.01).map(([u, v], j) => (
        <line key={`${i}-${j}`} x1={x + 0.05} y1={y} x2={u - 0.05} y2={v} strokeWidth={0.006} opacity={0.65} />
      )),
    )}
    {NODES.map(([x, y], i) => (
      <circle key={i} cx={x} cy={y} r={0.05} strokeWidth={0.011} />
    ))}
  </g>
);

/** Where earlier work was rubbed out: [x, y, half width, half height, tilt]. */
export const SMEARS = [
  [1.3, 2.75, 0.75, 0.24, -8], [3.6, 2.95, 0.9, 0.22, 4], [4.1, 2.3, 0.5, 0.3, -14],
  [6.6, 2.9, 0.9, 0.26, -6], [6.9, 0.55, 0.7, 0.2, 5], [2.4, 0.7, 0.6, 0.25, 10], [8.3, 2.2, 0.5, 0.4, 12], [5.9, 2.0, 1.0, 0.3, 3],
];

/** Work that can still be read under the smears. */
export const GHOSTS: Line[] = [
  { at: [0.75, 2.78], size: 0.16, text: "E = − J ∑ s_i s_j", turn: -2 },
  { at: [2.95, 3.0], size: 0.15, text: "a^n + b^n = c^n", turn: 1 },
  { at: [6.2, 2.95], size: 0.15, text: "∂u/∂t = α ∇^{2} u", turn: -3 },
  { at: [6.5, 0.6], size: 0.14, text: "P ≟ NP", turn: 2 },
];
