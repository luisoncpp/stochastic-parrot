import React from "react";
import { useCurrentFrame } from "remotion";
import { Frame, INK } from "./look";

type Look = { readonly coat: string; readonly skin: string; readonly hair: string; readonly glasses: boolean; readonly seed: number };

const LOOKS: Look[] = [
  { coat: "#7A3E4A", skin: "#E0B08C", hair: "#D8D2C4", glasses: true, seed: 0 },
  { coat: "#35506E", skin: "#A8714E", hair: "#2A211C", glasses: false, seed: 2.2 },
  { coat: "#5C5A3A", skin: "#EBC3A2", hair: "#8A5A36", glasses: true, seed: 4.1 },
];

/** A talking head and shoulders, about 1 wide and 1 tall, the foot of the bust at y = 0. */
const Bust: React.FC<{ readonly look: Look; readonly beat: number }> = ({ look, beat }) => {
  const open = Math.max(0.1, 0.5 + 0.5 * Math.sin(beat * 0.9 + look.seed) * Math.sin(beat * 0.37 + look.seed * 2));
  const tilt = 5 * Math.sin(beat * 0.19 + look.seed);
  const hand = -0.3 - 0.2 * Math.max(0, Math.sin(beat * 0.31 + look.seed));
  return (
    <g>
      <path d="M-0.46 0 C-0.46 -0.36 -0.28 -0.46 0 -0.46 C0.28 -0.46 0.46 -0.36 0.46 0 Z" fill={look.coat} />
      <path d="M-0.09 -0.46 L0 -0.2 L0.09 -0.46 Z" fill={INK.paper} />
      <g transform={`rotate(${tilt} 0 -0.45)`}>
        <ellipse cx={0} cy={-0.7} rx={0.2} ry={0.26} fill={look.skin} />
        <path d="M-0.21 -0.72 C-0.22 -1.02 0.22 -1.02 0.21 -0.72 C0.14 -0.86 -0.14 -0.86 -0.21 -0.72 Z" fill={look.hair} />
        {[-0.08, 0.08].map((x) => (
          <g key={x}>
            <circle cx={x} cy={-0.72} r={0.022} fill="#201A18" />
            {look.glasses ? <circle cx={x} cy={-0.72} r={0.06} fill="none" stroke="#201A18" strokeWidth={0.014} /> : null}
          </g>
        ))}
        <ellipse cx={0} cy={-0.56} rx={0.065} ry={0.055 * open} fill="#5A2320" />
      </g>
      <path d={`M0.42 0 L0.5 ${hand / 2} L0.36 ${hand}`} stroke={look.coat} strokeWidth={0.12} fill="none" strokeLinejoin="round" />
      <circle cx={0.36} cy={hand - 0.04} r={0.07} fill={look.skin} />
    </g>
  );
};

/** F8: three of them, in a box, on the television. */
export const PanelPicture: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Frame size={[1.6, 0.9]} ground="#B9C6DE">
      <rect y={0.4} width={1.6} height={0.5} fill="#6A82A8" />
      {LOOKS.map((look, i) => (
        <g key={look.coat} transform={`translate(${0.3 + i * 0.5} 0.66) scale(0.55)`}>
          <Bust look={look} beat={frame * 1.25} />
        </g>
      ))}
      <rect x={0} y={0.62} width={1.6} height={0.09} fill="#5A4034" />
      <rect x={0} y={0.7} width={1.6} height={0.13} fill="#8E1F2C" />
      <text x={0.05} y={0.793} fontSize={0.085} fontWeight={700} fill="white">
        DOES HE KNOW WHAT IT’S FOR?
      </text>
      <rect x={0} y={0.83} width={1.6} height={0.07} fill={INK.paper} />
      <text x={0.05} y={0.882} fontSize={0.05} fill="#222">
        Panel, day four · no agreement yet
      </text>
      <rect x={1.36} y={0.04} width={0.2} height={0.08} fill="#D0222E" />
      <text x={1.46} y={0.102} fontSize={0.06} fontWeight={700} fill="white" textAnchor="middle">
        LIVE
      </text>
    </Frame>
  );
};

const CHAT = ["is it back?", "why so dark there", "he doesn’t know lol", "no power here too", "look outside"];

/** F4: the stream he talks to, on his laptop's battery. */
export const WebcamPicture: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <Frame size={[0.32, 0.2]} ground="#101426">
      <clipPath id="feed">
        <rect x={0.01} y={0.024} width={0.2} height={0.135} />
      </clipPath>
      <g clipPath="url(#feed)">
        <rect x={0.01} y={0.024} width={0.2} height={0.135} fill="#1C1A28" />
        <circle cx={0.045} cy={0.12} r={0.09} fill={INK.amber} opacity={0.14 + 0.02 * Math.sin(frame)} />
        <g transform="translate(0.11 0.16) scale(0.13)">
          <Bust look={LOOKS[0]} beat={frame} />
        </g>
      </g>
      <rect x={0.015} y={0.03} width={0.03} height={0.012} fill="#D0222E" />
      <g fontSize={0.0105} fill={INK.paper}>
        <text x={0.03} y={0.0395} fontWeight={700} textAnchor="middle">
          LIVE
        </text>
        <text x={0.012} y={0.0165}>
          Backup stream
        </text>
        <text x={0.308} y={0.0165} fill={INK.amber} textAnchor="end">
          battery 41%
        </text>
        <text x={0.012} y={0.177} fontSize={0.0135} fontWeight={600}>
          “He doesn’t know what he did”
        </text>
        <text x={0.012} y={0.192} fill={INK.dim}>{`${312 + Math.floor(frame / 9)} watching`}</text>
        {CHAT.slice(0, 2 + Math.floor(frame / 22)).map((words, i) => (
          <text key={words} x={0.217} y={0.04 + i * 0.026}>
            {words}
          </text>
        ))}
      </g>
    </Frame>
  );
};
