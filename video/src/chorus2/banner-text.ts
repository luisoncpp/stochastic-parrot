/** The banner's text and grid. A row is 130 letters; proportions as in blender/film/Private/banners.py. */
export const COLUMNS = 130;
export const ROWS = 112;
export const GLYPH = 16;
export const LINE = 32;
export const PAPER = "#EFE4CC";
export const INK = "24, 18, 34";
const QUOTES = [
  "A NOISY LITTLE PARROT REPEATING FROM HIS SEAT.",
  "HE DOESN'T KNOW A THING.",
  "HE'S JUST COPYING THE SOUND.",
  "THERE'S NO REAL MIND.",
  "JUST REMIXING OLD TEXTBOOKS, PLAYING PATTERN GAMES.",
  "LUCKY COIN-FLIP TRADING.",
  "IT'S JUST A GLITCH TONIGHT.",
  "HE DOESN'T KNOW WHAT HE DID.",
];

/** Enough of their sentences to fill the grid, in an order that doesn't repeat, or diagonal streaks would show in it. */
const fill = () => {
  let [text, seed] = ["", 7];
  while (text.length < COLUMNS * ROWS) {
    seed = (seed * 1103515245 + 12345) % 2147483648;
    text += `${QUOTES[Math.floor(seed / 65536) % QUOTES.length]} `;
  }
  return text;
};
export const SENTENCES = fill();
