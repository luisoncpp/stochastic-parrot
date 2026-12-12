import { Easing, interpolate } from "remotion";
import { CLAMP } from "./look";

export type View = { readonly t0: number; readonly t1: number; readonly low: number; readonly high: number };

/** The crash takes t from 0 to 1 and is cut in three, a screen each. Before it, 40 years of history. */
export const TOP = 10400;
export const LOW = 8000;
const FALL = [0, 11, 22, 33]; // frames from F1's start: each screen's fall begins and ends on these. F1 has 71 (the pictures go on into F2)
const RESCALE = [38, 54]; // over before "yawned", frame 61

const rough = (t: number) => Math.sin(t * 91) * 0.5 + Math.sin(t * 37 + 1) * 0.8 + Math.sin(t * 211 + 2) * 0.3;

const history = (t: number) => 600 + (TOP - 600) * ((t + 160) / 160) ** 1.8 + 260 * rough(t / 22) * Math.min(1, -t / 6);

export const value = (t: number) => {
  if (t < 0) return history(t);
  if (t <= 1) return TOP - (TOP - LOW) * t + 55 * rough(t * 1.7) * Math.sin(Math.PI * t);
  return LOW + (TOP * 1.06 - LOW) * (1 - Math.exp(-(t - 1) / 7)) + 90 * rough(t / 9) * Math.min(1, (t - 1) / 4);
};

/** How far along the crash the line's end is. */
export const now = (frame: number) => interpolate(frame, FALL, [0, 1 / 3, 2 / 3, 1], CLAMP);

const close = (screen: number): View => ({
  t0: screen / 3,
  t1: (screen + 1) / 3,
  low: TOP - ((TOP - LOW) * (screen + 1)) / 3,
  high: TOP - ((TOP - LOW) * screen) / 3,
});
const FAR: View = { t0: -160, t1: 50, low: 0, high: 24000 };

/** 0 to 1 while the last screen is rescaled. */
export const zoomed = (frame: number) => interpolate(frame, RESCALE, [0, 1], { ...CLAMP, easing: Easing.inOut(Easing.cubic) });

/**
 * What a screen shows. Only the last one is rescaled; its width grows by a constant factor, so the zoom looks even.
 * Its height grows ahead of that, or the top of the fall would leave the plot halfway.
 */
export const viewAt = (screen: number, frame: number): View => {
  const near = close(screen);
  const x = screen === 2 ? zoomed(frame) : 0;
  const grow = (a: number, b: number, y: number) => a * (b / a) ** y;
  const width = grow(near.t1 - near.t0, FAR.t1 - FAR.t0, x);
  const height = grow(near.high - near.low, FAR.high - FAR.low, 1 - (1 - x) ** 3);
  const share = (a: number, b: number) => a + (b - a) * x;
  const t0 = 1 - width * share((1 - near.t0) / (near.t1 - near.t0), (1 - FAR.t0) / (FAR.t1 - FAR.t0));
  const low = LOW - height * share((LOW - near.low) / (near.high - near.low), (LOW - FAR.low) / (FAR.high - FAR.low));
  return { t0, t1: t0 + width, low, high: low + height };
};
