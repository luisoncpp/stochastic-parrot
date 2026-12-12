import React from "react";

/** A run of text with its size and height relative to the line. */
type Run = { text: string; scale: number; shift: number };

const PIECE = /([_^])(?:\{([^}]*)\}|(.))/g;

/** Splits `x_{t}` and `N^α` into runs. */
const toRuns = (source: string): Run[] => {
  const runs: Run[] = [];
  let last = 0;
  for (const match of source.matchAll(PIECE)) {
    runs.push({ text: source.slice(last, match.index), scale: 1, shift: 0 });
    runs.push({
      text: match[2] ?? match[3] ?? "",
      scale: 0.62,
      shift: match[1] === "_" ? 0.26 : -0.42,
    });
    last = match.index + match[0].length;
  }
  runs.push({ text: source.slice(last), scale: 1, shift: 0 });
  return runs.filter((run) => run.text !== "");
};

const FONT = "'Segoe Print', 'Cambria Math', cursive";

export type FormulaProps = {
  /** Left end of the baseline, in board metres. */
  readonly at: readonly [number, number];
  /** Letter height in metres. */
  readonly size: number;
  readonly turn?: number;
  readonly faint?: number;
  readonly children: string;
};

/** One handwritten line. y grows downward, in metres from the board's top. */
export const Formula: React.FC<FormulaProps> = ({ at, size, turn = 0, faint = 1, children }) => {
  const runs = toRuns(children);
  return (
    <text
      transform={`translate(${at[0]} ${at[1]}) rotate(${turn})`}
      fontFamily={FONT}
      fontSize={size}
      fill="white"
      opacity={faint}
      xmlSpace="preserve"
    >
      {runs.map((run, i) => {
        const before = i === 0 ? 0 : runs[i - 1].shift;
        return (
          <tspan key={i} fontSize={size * run.scale} dy={(run.shift - before) * size}>
            {run.text}
          </tspan>
        );
      })}
    </text>
  );
};
