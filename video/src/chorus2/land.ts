import land from "world-atlas/land-50m.json";

type Arc = readonly (readonly number[])[];
const { scale, translate } = land.transform;

/** Degrees of one arc of the atlas: its points are steps from one to the next. */
const degrees = (arc: Arc) => {
  let [x, y] = [0, 0];
  return arc.map(([dx, dy]) => {
    x += dx;
    y += dy;
    return [x * scale[0] + translate[0], y * scale[1] + translate[1]] as const;
  });
};
const ARCS = (land.arcs as Arc[]).map(degrees);
/** A ring may cross the date line: its longitudes go on past 180 instead of jumping. One that goes all round closes over the pole. */
const whole = (points: (readonly [number, number])[]) => {
  let shift = 0;
  const found = points.map(([x, y], k) => {
    const jump = k ? x - points[k - 1][0] : 0;
    shift -= Math.abs(jump) > 180 ? 360 * Math.sign(jump) : 0;
    return [x + shift, y] as const;
  });
  return shift ? [...found, [found[found.length - 1][0], -90] as const, [found[0][0], -90] as const] : found;
};
const ring = (arcs: readonly number[]) => whole(arcs.flatMap((k) => (k < 0 ? [...ARCS[~k]].reverse() : ARCS[k])));

/** Every coast of the world as rings of (longitude, latitude). Natural Earth, public domain. */
export const COASTS = (land.objects.land as unknown as { geometries: { arcs: number[][][] }[] }).geometries.flatMap(({ arcs }) => arcs.flatMap((polygon) => polygon.map(ring)));
