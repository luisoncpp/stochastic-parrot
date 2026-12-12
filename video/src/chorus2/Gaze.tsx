import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

export const GAZE = { width: 1056, height: 792 };

/** What every billboard shows in H8: his eyes, in two tones. Drawn over the portrait the banners are printed from. */
export const GazePicture: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#FFC07A", overflow: "hidden" }}>
    <Img src={staticFile("film/portrait.png")} style={{ position: "absolute", width: 1180, left: -70, top: -470, filter: "contrast(3.2) brightness(1.1)", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ backgroundColor: "#0B1030", mixBlendMode: "lighten" }} />
  </AbsoluteFill>
);
