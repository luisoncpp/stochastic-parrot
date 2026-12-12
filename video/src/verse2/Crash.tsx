import React from "react";
import { useCurrentFrame } from "remotion";
import { Frame, INK } from "./look";
import { LOW, now, TOP, value, View, viewAt, zoomed } from "./market";

const SIZE = [2.9, 1.7] as const;
const [LEFT, RIGHT, HEAD, FOOT] = [0.12, 2.5, 0.34, 1.42];
const NAMES = ["WORLD COMPOSITE", "FUTURES", "ALL MARKETS"];
const TICKER = "GRAIN −18.2   STEEL −21.4   BANKS −23.0   RAIL −19.7   COPPER −22.8   TEA +0.1   ";

const comma = (price: number) => Math.round(price).toLocaleString("en-US");
const xOf = (view: View, t: number) => LEFT + ((t - view.t0) / (view.t1 - view.t0)) * (RIGHT - LEFT);
const yOf = (view: View, price: number) => FOOT - ((price - view.low) / (view.high - view.low)) * (FOOT - HEAD);

/** The line from t = a to t = b, sampled where it shows. */
const line = (view: View, [a, b]: readonly [number, number]) => {
  const from = Math.max(a, view.t0);
  const spots = Array.from({ length: 401 }, (_, k) => from + ((b - from) * k) / 400);
  const corners = [0, 1].filter((t) => t > from && t < b);
  return [...spots, ...corners]
    .sort((p, q) => p - q)
    .map((t, i) => `${i ? "L" : "M"}${xOf(view, t).toFixed(4)} ${yOf(view, value(t)).toFixed(4)}`)
    .join(" ");
};

/** Round prices on the axis. Each step fades out as the scale outgrows it, so labels never pop. */
const Grid: React.FC<{ readonly view: View }> = ({ view }) => {
  const span = view.high - view.low;
  const fits = (step: number) => Math.min(1, Math.max(0, 1.6 - Math.abs(Math.log(span / step / 4)) * 1.3));
  const rows = [200, 1000, 6000].flatMap((step) =>
    Array.from({ length: Math.min(30, Math.ceil(span / step) + 1) }, (_, k) => ({ step, price: (Math.ceil(view.low / step) + k) * step })),
  );
  return (
    <g>
      {rows
        .filter(({ step, price }) => fits(step) > 0 && price <= view.high + 1)
        .map(({ step, price }) => (
          <g key={`${step}:${price}`} opacity={fits(step)}>
            <line x1={LEFT} x2={RIGHT} y1={yOf(view, price)} y2={yOf(view, price)} stroke={INK.grid} strokeWidth={0.007} />
            <text x={RIGHT + 0.03} y={yOf(view, price) + 0.028} fontSize={0.085} fill={INK.dim}>
              {comma(price)}
            </text>
          </g>
        ))}
      <path d={`M${LEFT} ${FOOT} H${RIGHT} V${HEAD}`} stroke={INK.dim} strokeWidth={0.009} fill="none" />
    </g>
  );
};

const Head: React.FC<{ readonly screen: number; readonly calm: number; readonly t: number }> = ({ screen, calm, t }) => (
  <g fontSize={0.15} fontWeight={600}>
    <text x={LEFT} y={0.22} fill={INK.paper}>
      {NAMES[screen]}
    </text>
    <text x={RIGHT} y={0.22} textAnchor="end" opacity={Math.max(0, 1 - calm * 2)} fill={INK.red}>
      {`▼ ${(((TOP - value(t)) / TOP) * 100).toFixed(1)}%`}
    </text>
    <text x={RIGHT} y={0.22} textAnchor="end" opacity={Math.max(0, calm * 2 - 1)} fill={INK.calm}>
      40 years · normal
    </text>
  </g>
);

const Ticker: React.FC<{ readonly frame: number }> = ({ frame }) => (
  <g>
    <rect x={0} y={1.5} width={SIZE[0]} height={0.2} fill="#141A3A" />
    <text x={-((frame * 0.016) % 1.4)} y={1.64} fontSize={0.1} fill={INK.amber} style={{ whiteSpace: "pre" }}>
      {TICKER.repeat(2)}
    </text>
  </g>
);

/** F1: the line falls from screen to screen, and the last one is rescaled until the crash is a small dip. */
export const CrashPicture: React.FC<{ readonly screen: number }> = ({ screen }) => {
  const frame = useCurrentFrame();
  const view = viewAt(screen, frame);
  const calm = screen === 2 ? zoomed(frame) : 0;
  const end = Math.min(now(frame), (screen + 1) / 3);
  const reached = end > screen / 3;
  return (
    <Frame size={SIZE} ground={INK.ground}>
      <Grid view={view} />
      <clipPath id="plot">
        <rect x={LEFT} y={HEAD - 0.03} width={RIGHT - LEFT} height={FOOT - HEAD + 0.06} />
      </clipPath>
      <g clipPath="url(#plot)" fill="none" strokeLinejoin="round" strokeWidth={0.026 - 0.008 * calm}>
        {reached ? <path d={line(view, [-160, end])} stroke={INK.red} /> : null}
        {calm > 0 ? <path d={line(view, [-160, end])} stroke={INK.paper} opacity={calm} /> : null}
        {calm > 0 ? <path d={line(view, [1, view.t1])} stroke={INK.calm} strokeDasharray="0.04 0.03" opacity={calm} /> : null}
      </g>
      {reached ? <circle cx={xOf(view, end)} cy={yOf(view, value(end))} r={0.032} fill={INK.red} opacity={1 - calm} /> : null}
      <text x={xOf(view, 22)} y={yOf(view, LOW) + 0.16} fontSize={0.09} fill={INK.calm} opacity={Math.max(0, calm * 4 - 3)} textAnchor="middle">
        forecast
      </text>
      <Head screen={screen} calm={calm} t={end} />
      <Ticker frame={frame} />
    </Frame>
  );
};
