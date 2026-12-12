/**
 * Renders the subtitles alone, transparent PNGs, one per film frame: node render-subtitles.mjs <name>
 * Writes ../renders/subtitles/<name>/0000.png on; refuses a name that exists and fails on a short render. Lay them over the film with blender/join_subbed.sh.
 */
import { execSync } from "node:child_process";
import { existsSync, readdirSync } from "node:fs";

const name = process.argv[2];
if (!name) throw new Error("usage: node render-subtitles.mjs <name>");
const out = `../renders/subtitles/${name}`;
if (existsSync(out)) throw new Error(`${out} exists, pick a new name`);

execSync(
  `npx remotion render src/index.ts Subtitles ${out} --sequence --image-format=png --image-sequence-pattern="[frame].[ext]" --concurrency=4 --log=error`,
  { stdio: "inherit" },
);
// Chrome running out of memory ends the render early with exit code 0: count the frames.
const want = 5655; // DURATION_IN_FRAMES in src/song.ts
const got = readdirSync(out).filter((name) => name.endsWith(".png")).length;
if (got !== want) throw new Error(`${out} has ${got} frames, expected ${want}: render again with lower concurrency`);
console.log(out);
