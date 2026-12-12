import { BarsPicture } from "./Bars";
import { BoxPicture } from "./Box";
import data from "./lights.json";
import { SliderPicture } from "./Slider";

const pixels = (size: readonly number[], density: number) => ({
  width: Math.round(size[0] * density),
  height: Math.round(size[1] * density),
});

/** Everything the projector throws, each a sequence numbered from its shot's first frame. */
export const LIGHTS = [
  { id: "Bars", component: BarsPicture, frames: data.bars.count, ...pixels(data.bars.size, 520) },
  { id: "Slider", component: SliderPicture, frames: data.slider.count, ...pixels(data.slider.size, 8000) },
  { id: "Box", component: BoxPicture, frames: data.box.count, ...pixels(data.box.size, 1400) },
];
