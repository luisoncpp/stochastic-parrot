import { AbsoluteFill, interpolate, interpolateColors, useCurrentFrame, useVideoConfig } from "remotion";
import { type Cue, cueAt, PLACES, type Word, wordsOf } from "./cues";

const GOLD = "#F2BF3A";
const WHITE = "#FFFFFF";
const FADE_MS = 125; // a cue fades in and out over three frames
const LIGHT_MS = 80; // a word lights up over two frames
const COOL_MS = 160; // and goes from gold to white after it is sung
const COMING = 0.6; // opacity of words not sung yet
// A thin dark outline (eight offsets) keeps the text readable on white shirts and paper; the soft glow lifts it off busy texture.
const OUTLINE = [
  ...[[-2, -2], [0, -2], [2, -2], [-2, 0], [2, 0], [-2, 2], [0, 2], [2, 2]].map(([x, y]) => `${x}px ${y}px 1px rgba(0,0,0,0.85)`),
  "0 3px 6px rgba(0,0,0,0.8)",
  "0 0 18px rgba(0,0,0,0.5)",
].join(", ");
const CLAMP = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Lyrics over the film, transparent elsewhere: the cue of the moment, its sung word gold. */
export const Subtitles: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const cue = cueAt(ms);
  return <AbsoluteFill>{cue ? <CueLine cue={cue} ms={ms} /> : null}</AbsoluteFill>;
};

const CueLine: React.FC<{ cue: Cue; ms: number }> = ({ cue, ms }) => {
  const opacity = Math.min(
    interpolate(ms, [cue.showMs, cue.showMs + FADE_MS], [0, 1], CLAMP),
    interpolate(ms, [cue.hideMs - FADE_MS, cue.hideMs], [1, 0], CLAMP),
  );
  const { bottom, shift } = PLACES[cue.place];
  return (
    <div
      style={{
        position: "absolute",
        left: `calc(50% + ${shift}px)`,
        bottom,
        transform: "translateX(-50%)",
        whiteSpace: "nowrap",
        opacity,
        fontFamily: "'Segoe UI', sans-serif",
        fontWeight: 600,
        fontSize: 52,
        letterSpacing: 0.3,
        textShadow: OUTLINE,
      }}
    >
      {wordsOf(cue).map((word, index) => (
        <SungWord key={index} word={word} ms={ms} />
      ))}
    </div>
  );
};

const SungWord: React.FC<{ word: Word; ms: number }> = ({ word, ms }) => {
  const reached = interpolate(ms, [word.startMs, word.startMs + LIGHT_MS], [0, 1], CLAMP);
  const lit = reached * interpolate(ms, [word.endMs, word.endMs + COOL_MS], [1, 0], CLAMP);
  return (
    <>
      <span
        style={{
          display: "inline-block",
          color: interpolateColors(lit, [0, 1], [WHITE, GOLD]),
          opacity: COMING + (1 - COMING) * reached,
          transform: `translateY(${-3 * lit}px) scale(${1 + 0.05 * lit})`,
        }}
      >
        {word.text}
      </span>
      {word.space ? " " : null}
    </>
  );
};
