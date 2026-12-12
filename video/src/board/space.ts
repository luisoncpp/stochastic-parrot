import drawing from "./drawing.json";

/** The board in metres. Blender measures x from the slate's middle and z up from the floor; here y goes down from its top. */
export const BOARD = { width: drawing.size[0], height: drawing.size[1] };

const LEFT = drawing.centre[0] - BOARD.width / 2;
const TOP = drawing.centre[1] + BOARD.height / 2;

export const toBoard = (spot: readonly number[]): [number, number] => [spot[0] - LEFT, TOP - spot[1]];

const [low, size] = [drawing.patch.low, drawing.patch.size];
const [patchX, patchY] = toBoard([low[0], low[1] + size[1]]);

/** Where the chart is on the board. */
const PATCH = { x: patchX, y: patchY };

/** The chart in its own units, which it is drawn in: the patch is this, shrunk. */
const UNIT = drawing.patch.scale;
export const CHART = { x: 0, y: 0, width: drawing.chart[0], height: drawing.chart[1] };
const toChart = ([x, y]: readonly number[]): [number, number] => [(x - PATCH.x) / UNIT, (y - PATCH.y) / UNIT];

/** Pixels per metre of the board, and per unit of the chart. */
export const DENSITY = { board: 900, chart: 2400 };

export const CURVES = drawing.curves.map((curve) => curve.map(toBoard).map(toChart));
export const SHARES = drawing.shares;
export const STOP = toChart(toBoard(drawing.stop));
export const TAP_FRAME = drawing.tapFrame;
