import React from "react";
import { AbsoluteFill } from "remotion";
import { Formula } from "../board/formula";
import patch from "./patch.json";

/** The patch of slate the title is chalked on, in metres; y grows downward from its top. */
const VIEW = { x: 0, y: 0, width: patch.size[0], height: patch.size[1] };

const TITLE = "'Segoe Print', cursive";

type Ghost = { at: [number, number]; size: number; text: string; turn?: number };

/** Old, rubbed-out working round the title, so it reads as a board in use. */
const GHOSTS: Ghost[] = [
  { at: [0.06, 0.09], size: 0.04, text: "p_θ( x_t | x_{<t} )" },
  { at: [0.8, 0.08], size: 0.034, text: "θ ← θ − η ∇L", turn: -2 },
  { at: [0.06, 0.8], size: 0.038, text: "E[ x ] = ∑ x p(x)", turn: 1 },
  { at: [0.86, 0.84], size: 0.032, text: "n → ∞", turn: -3 },
];

/** Chalk on a dry board: the edges of a stroke are not straight. */
const Dry: React.FC = () => (
  <defs>
    <filter id="dry" {...VIEW} filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency={9} numOctaves={2} seed={3} result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale={0.006} xChannelSelector="R" yChannelSelector="G" />
    </filter>
  </defs>
);

/** Its title, chalked big: white on black, a mask Blender lays in the slate. */
export const TitleBoard: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <svg viewBox={`0 0 ${VIEW.width} ${VIEW.height}`} width="100%" height="100%">
      <Dry />
      <g filter="url(#dry)">
        {GHOSTS.map(({ text, ...place }) => (
          <Formula key={text} {...place} faint={0.16}>
            {text}
          </Formula>
        ))}
        <text x={0.0} y={0.3} fontFamily={TITLE} fontWeight={700} fontSize={0.215} fill="white" transform="rotate(-3 0.0 0.3)">
          Stochastic,
        </text>
        <text x={0.08} y={0.53} fontFamily={TITLE} fontWeight={700} fontSize={0.15} fill="white" transform="rotate(-3 0.08 0.53)">
          the parrot
        </text>
        <path d="M0.07 0.58 C0.31 0.57 0.61 0.55 0.84 0.52" fill="none" stroke="white" strokeWidth={0.011} strokeLinecap="round" />
      </g>
    </svg>
  </AbsoluteFill>
);

export const TITLE_PICTURE = { width: patch.size[0] * patch.density, height: patch.size[1] * patch.density };
