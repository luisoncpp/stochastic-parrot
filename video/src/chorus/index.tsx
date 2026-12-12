import { COPY, CopyPicture } from "./Copy";
import { Words, WORDS } from "./Words";

/** Chorus 1's billboard (D1). Frames count from when a billboard starts to change. */
export const COPIES = [{ id: "Copy", component: CopyPicture, ...COPY }];

/** Chorus 1's pages (D6): what the experts said. */
export const PAGES = WORDS.map((_, page) => ({ id: `Words${page}`, component: () => <Words page={page} />, width: 840, height: 1188 }));
