import { AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SONG, sectionAt } from "./song";

/**
 * Placeholder frame: title, current section and timecode.
 * Real shots replace this once Blender renders exist.
 */
export const StochasticComposition: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const seconds = frame / fps;
  const section = sectionAt(seconds);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0d0b12",
        color: "#E8B93C",
        fontFamily: "sans-serif",
        alignItems: "center",
        justifyContent: "center",
        gap: 24,
      }}
    >
      <Audio src={staticFile(SONG.audioFile)} />
      <div style={{ fontSize: 120, fontWeight: 700 }}>Stochastic</div>
      <div style={{ fontSize: 48, opacity: 0.85 }}>{section?.name ?? "-"}</div>
      <div style={{ fontSize: 32, opacity: 0.6, fontVariantNumeric: "tabular-nums" }}>
        {seconds.toFixed(2)} s
      </div>
    </AbsoluteFill>
  );
};
