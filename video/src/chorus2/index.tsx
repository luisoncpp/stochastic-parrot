import { Banner } from "./Banner";
import { EARTH, EarthMap } from "./Earth";
import { GAZE, GazePicture } from "./Gaze";
import { COLUMNS, GLYPH, LINE, ROWS } from "./banner-text";

const WHOLE = { row: 0, column: 0, scale: 1 };
const HEM = { row: 0, column: 52, scale: 7 };

/** Chorus 2's pictures, as stills. The hem is the banner's top rows, large enough to read. */
export const CHORUS2 = [
  { id: "BannerPrint", component: () => <Banner crop={WHOLE} width={COLUMNS * GLYPH} height={ROWS * LINE} />, width: COLUMNS * GLYPH, height: ROWS * LINE },
  { id: "BannerHem", component: () => <Banner crop={HEM} width={26 * GLYPH * 7} height={6 * LINE * 7} />, width: 26 * GLYPH * 7, height: 6 * LINE * 7 },
  { id: "EarthMap", component: EarthMap, ...EARTH },
  { id: "Gaze", component: GazePicture, ...GAZE },
];
