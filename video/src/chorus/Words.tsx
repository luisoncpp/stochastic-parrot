import React from "react";
import { AbsoluteFill } from "remotion";

export const WORDS = [
  { head: "Referee report", quote: "It is only remixing old textbooks.", from: "Panel, member 1" },
  { head: "Memorandum", quote: "The bird does not know a thing.", from: "Panel, member 2" },
  { head: "Minutes, item 4", quote: "He is copying the sound.", from: "Panel, all members" },
  { head: "Letter to the editor", quote: "A pattern game. Nothing more.", from: "Panel, member 5" },
  { head: "Assessment", quote: "There is no real mind here.", from: "Panel, member 3" },
  { head: "Press release", quote: "A noisy little parrot repeating from his seat.", from: "The Chair" },
];

const FILLER = "The committee has considered the matter at length and sees no reason to consider it further. ".repeat(9);

/** A page of what the experts said. */
export const Words: React.FC<{ readonly page: number }> = ({ page }) => {
  const { head, quote, from } = WORDS[page];
  return (
    <AbsoluteFill style={{ backgroundColor: "#F4ECDA", color: "#1f1a15", fontFamily: "Georgia, serif", padding: "64px 60px", gap: 26 }}>
      <div style={{ fontSize: 34, letterSpacing: 5, textTransform: "uppercase", borderBottom: "5px solid #1f1a15", paddingBottom: 14 }}>{head}</div>
      <div style={{ fontSize: 96, lineHeight: 1.06, fontWeight: 700 }}>“{quote}”</div>
      <div style={{ fontSize: 32, fontStyle: "italic" }}>{from}</div>
      <div style={{ fontSize: 27, lineHeight: 1.45, textAlign: "justify", flex: 1, overflow: "hidden" }}>{FILLER}</div>
    </AbsoluteFill>
  );
};
