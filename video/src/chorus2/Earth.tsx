import React, { useEffect, useRef, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { CITIES } from "./cities";
import { COASTS } from "./land";

export const EARTH = { width: 8192, height: 4096 };
const { width, height } = EARTH;
const place = (longitude: number, latitude: number) => [((longitude + 180) / 360) * width, ((90 - latitude) / 180) * height] as const;

const coasts = (ctx: CanvasRenderingContext2D) => {
  ctx.beginPath();
  for (const turn of [-360, 0, 360]) {
    for (const ring of COASTS) {
      ring.forEach(([longitude, latitude], k) => (k ? ctx.lineTo(...place(longitude + turn, latitude)) : ctx.moveTo(...place(longitude + turn, latitude))));
      ctx.closePath();
    }
  }
};

const glow = (ctx: CanvasRenderingContext2D, [longitude, latitude, size]: readonly number[]) => {
  const [x, y] = place(longitude, latitude);
  const radius = 9 + 15 * size;
  const wide = radius / Math.cos((latitude * Math.PI) / 180);
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(wide / radius, 1);
  const spot = ctx.createRadialGradient(0, 0, 0, 0, 0, radius);
  spot.addColorStop(0, `rgba(255, 0, 0, ${Math.min(0.35 + 0.2 * size, 1)})`);
  spot.addColorStop(0.35, `rgba(255, 0, 0, ${0.1 + 0.06 * size})`);
  spot.addColorStop(1, "rgba(255, 0, 0, 0)");
  ctx.fillStyle = spot;
  ctx.fillRect(-radius, -radius, 2 * radius, 2 * radius);
  ctx.restore();
};

/** Where people live everywhere, not only in big cities: longitude, latitude, degrees across, how many. */
const REGIONS = [
  [6, 49, 13, 0.32], [17, 50, 12, 0.24], [12, 43, 7, 0.2], [30, 49, 12, 0.14], [38, 55, 9, 0.16], [35, 33, 5, 0.2], [31, 29, 2.6, 0.3], [34, 39, 8, 0.12], [46, 33, 8, 0.12],
  [52, 34, 10, 0.1], [50, 25, 7, 0.12], [72, 31, 8, 0.2], [80, 26, 10, 0.26], [77, 15, 8, 0.2], [89, 24, 5, 0.24], [7, 8, 8, 0.16], [-1, 7, 6, 0.1], [38, 8, 7, 0.05], [34, -1, 7, 0.07],
  [28, -26, 7, 0.16], [0, 35, 8, 0.1], [-5, 39, 8, 0.16], [116, 33, 12, 0.28], [137, 36, 6, 0.3], [108, -7, 6, 0.24], [-82, 38, 13, 0.26], [-100, 38, 12, 0.12], [-99, 20, 7, 0.18], [-47, -22, 8, 0.2],
];

const spread = (ctx: CanvasRenderingContext2D, [longitude, latitude, across, many]: number[]) => {
  const [x, y] = place(longitude, latitude);
  const radius = (across / 360) * width;
  const spot = ctx.createRadialGradient(x, y, 0, x, y, radius);
  spot.addColorStop(0, `rgba(255, 0, 0, ${many})`);
  spot.addColorStop(0.5, `rgba(255, 0, 0, ${0.6 * many})`);
  spot.addColorStop(1, "rgba(255, 0, 0, 0)");
  ctx.fillStyle = spot;
  ctx.fillRect(x - radius, y - radius, 2 * radius, 2 * radius);
};

const draw = (ctx: CanvasRenderingContext2D) => {
  ctx.fillStyle = "black";
  ctx.fillRect(0, 0, width, height);
  ctx.fillStyle = "#00ff00";
  coasts(ctx);
  ctx.fill("evenodd");
  ctx.globalCompositeOperation = "lighter";
  REGIONS.forEach((region) => spread(ctx, region));
  CITIES.forEach((city) => glow(ctx, city));
  ctx.filter = "blur(5px)";
  ctx.strokeStyle = "#0000a0";
  ctx.lineWidth = 9;
  coasts(ctx);
  ctx.stroke();
};

/** H2's Earth, laid out by longitude and latitude. Red: where people live. Green: land. Blue: coast. */
export const EarthMap: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender("earth"));
  useEffect(/*draw once*/ () => {
    draw(ref.current!.getContext("2d")!);
    continueRender(handle);
  }, /*deps=*/ [handle]);
  return (
    <AbsoluteFill>
      <canvas ref={ref} width={width} height={height} />
    </AbsoluteFill>
  );
};
