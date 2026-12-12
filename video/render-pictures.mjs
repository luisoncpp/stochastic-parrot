/** Renders the pictures Blender uses: node render-pictures.mjs [scribble bars slider box prints], default all. Overwrites them. */
import { execSync } from "node:child_process";

const TEXTURES = "../blender/textures";
const SEQUENCES = { scribble: ["Scribble", "board"], bars: ["Bars", "light"], slider: ["Slider", "light"], box: ["Box", "light"] };
const PRINTS = ["Paper0", "Paper1", "Paper2", "Paper3", "Proof", "Cover", "Form", "Tea"];

const SHEETS = { tagcurve: ["TagCurve", "board"], treaty: ["Treaty", "print"], sealmark: ["SealMark", "print"] };
for (const n of [1, 2, 3]) SEQUENCES[`crash${n}`] = [`Crash${n}`, "light"];
for (const [name, id] of [["tagchart", "TagChart"], ["panel", "Panel"], ["webcam", "Webcam"]]) SEQUENCES[name] = [id, "light"];

SEQUENCES.copy = ["Copy", "light"];
for (const n of [0, 1, 2, 3, 4, 5]) SHEETS[`words${n}`] = [`Words${n}`, "print"];

Object.assign(SHEETS, { ticked: ["Ticked", "print"], banner: ["BannerPrint", "print"], hem: ["BannerHem", "print"], earth: ["EarthMap", "print"], "gaze/0": ["Gaze", "light"] });

const run = (command) => execSync(`npx remotion ${command} --overwrite --log=error`, { stdio: "inherit" });

const wanted = process.argv.slice(2);
const isWanted = (name) => wanted.length === 0 || wanted.includes(name);

for (const [name, [id, folder]] of Object.entries(SEQUENCES)) {
  if (!isWanted(name)) continue;
  run(`render src/index.ts ${id} ${TEXTURES}/${folder}/${name} --sequence --image-format=png --image-sequence-pattern="[frame].[ext]"`);
}
for (const id of isWanted("prints") ? PRINTS : []) {
  run(`still src/index.ts ${id} ${TEXTURES}/print/${id.toLowerCase()}.png`);
}
for (const [name, [id, folder]] of Object.entries(SHEETS)) {
  if (isWanted(name)) run(`still src/index.ts ${id} ${TEXTURES}/${folder}/${name}.png`);
}
