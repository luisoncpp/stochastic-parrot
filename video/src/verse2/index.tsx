import { CrashPicture } from "./Crash";
import { PanelPicture, WebcamPicture } from "./Pundits";
import { TAG_FRAMES, TagChartPicture, TagCurvePicture } from "./Tag";
import { SealMark, Treaty } from "./Treaty";

const F1 = { frames: 82, width: 1160, height: 680 };

/** Screens of the tag and verse 2, numbered from their shot's first frame. */
export const SCREENS = [
  { id: "Crash1", component: () => <CrashPicture screen={0} />, ...F1 },
  { id: "Crash2", component: () => <CrashPicture screen={1} />, ...F1 },
  { id: "Crash3", component: () => <CrashPicture screen={2} />, ...F1 },
  { id: "TagChart", component: TagChartPicture, frames: TAG_FRAMES, width: 1144, height: 676 },
  { id: "Panel", component: PanelPicture, frames: 41, width: 1280, height: 720 },
  { id: "Webcam", component: WebcamPicture, frames: 82, width: 1280, height: 800 },
];

export const SHEETS = [
  { id: "TagCurve", component: TagCurvePicture, width: 1500, height: 2000 },
  { id: "Treaty", component: Treaty, width: 1000, height: 1414 },
  { id: "SealMark", component: SealMark, width: 800, height: 800 },
];
