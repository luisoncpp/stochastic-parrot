/**
 * Song and timing constants. Times come from STORYBOARD.md ("Measured song structure").
 * Keep this file the only place where section times are written down.
 */

export const SONG = {
  fps: 24,
  width: 1920,
  height: 1080,
  durationSeconds: 235.6,
  bpm: 140,
  audioFile: "stochastic.mp3",
} as const;

export const DURATION_IN_FRAMES = Math.ceil(SONG.durationSeconds * SONG.fps);

export type Section = {
  name: string;
  start: number;
  end: number;
};

export const SECTIONS: Section[] = [
  { name: "Intro", start: 0.0, end: 13.74 },
  { name: "Verse 1", start: 13.74, end: 42.88 },
  { name: "Pre-chorus 1", start: 42.88, end: 60.05 },
  { name: "Chorus 1", start: 60.05, end: 87.45 },
  { name: "Post-chorus tag", start: 87.45, end: 92.59 },
  { name: "Verse 2", start: 92.59, end: 118.31 },
  { name: "Pre-chorus 2", start: 118.31, end: 133.74 },
  { name: "Chorus 2", start: 133.74, end: 160.3 },
  { name: "Bridge", start: 160.3, end: 177.23 },
  { name: "Build-up", start: 177.23, end: 193.74 },
  { name: "Chorus 3", start: 193.74, end: 223.13 },
  { name: "Outro", start: 223.13, end: 235.6 },
];

export const sectionAt = (seconds: number): Section | undefined =>
  SECTIONS.find((section) => seconds >= section.start && seconds < section.end);
