# Song map: `assets/stochastic.mp3`, measured

Measured on the mix on 2026-11-30 (`ffmpeg`, `scipy`, no stems, no recogniser). **Nobody has listened to it**: what is a word and which word it is was read off
spectrograms. Times are seconds of the decoded file, 0 = the first sample `ffmpeg` gives, the same zero as the film's. Nothing has been re-timed from this yet.

**Beat numbers:** beat 0 is the kick that opens chorus 1 (57.93). Multiples of 4 are downbeats. Line ids: I intro, V verse 1, P pre-chorus 1, C*n*.*k* line *n* of chorus *k*,
W verse 2, Q pre-chorus 2, B bridge, U build-up, O outro.

## 1. Beats

The song has one unbroken grid: no beat is added or dropped from 0.38 to 233.20. It only speeds up, from about 141 to 146 BPM. A constant tempo can't follow it: 140 BPM is wrong
everywhere, and any single tempo fits only its own section (see the traps in part 4). The time of a beat is a straight line between these knots (within 8 ms of the smooth curve they come from):

| beat | time (s) | BPM to the next knot |
|---|---|---|
| -136 | 0.376 | 142.18 |
| -128 | 3.752 | 140.80 |
| -112 | 10.570 | 141.80 |
| -48 | 37.650 | 142.02 |
| 72 | 88.346 | 142.45 |
| 128 | 111.933 | 142.92 |
| 160 | 125.367 | 143.21 |
| 220 | 150.505 | 143.70 |
| 248 | 162.196 | 144.50 |
| 280 | 175.483 | 144.93 |
| 300 | 183.763 | 145.55 |
| 340 | 200.252 | 145.54 |
| 384 | 218.391 | 145.84 |
| 416 | 231.556 | 146.39 |
| 424 | 234.835 | (end) |

Beat -136 is the first sound of the song: it is cut in at 0.36, 10 ms before the fit. The last hit is beat 420, 233.20.

Checked against single kicks (attack read to 1 ms), the two clearest of the first and last 12 beats of each section (8 in the two short ones). Over all 173 clean kicks on a beat or a half beat: median +1 ms, half within 4 ms, 90 % within 11 ms.
A few are read 20-28 ms early; why was not looked into.

| section | first kicks (distance to the fit) | last kicks |
|---|---|---|
| Intro | 0.366 (beat -136: -10 ms); 3.748 (beat -128: -4 ms) | 11.405 (beat -110: -11 ms); 11.829 (beat -109: -10 ms) |
| Verse 1 | 16.281 (beat -98.5: -1 ms); 19.668 (beat -90.5: +1 ms) | 39.974 (beat -42.5: +0 ms); 41.018 (beat -40: -12 ms) |
| Pre-chorus 1 | 44.177 (beat -32.5: -21 ms) | 51.161 (beat -16: -8 ms); 52.015 (beat -14: +2 ms) |
| Chorus 1 | 60.044 (beat 5: +4 ms); 61.311 (beat 8: +3 ms) | 82.013 (beat 57: +4 ms); 83.692 (beat 61: -7 ms) |
| Tag | 86.234 (beat 67: +0 ms); 87.080 (beat 69: +1 ms) | 89.611 (beat 75: +1 ms); 90.033 (beat 76: +2 ms) |
| Verse 2 | 93.794 (beat 85: -28 ms); 94.455 (beat 86.5: +2 ms) | 113.826 (beat 132.5: +3 ms); 115.929 (beat 137.5: +8 ms) |
| Pre-chorus 2 | 119.483 (beat 146: -7 ms); 122.636 (beat 153.5: -3 ms) | 128.299 (beat 167: -1 ms); 130.384 (beat 172: -11 ms) |
| Chorus 2 | 135.633 (beat 184.5: +1 ms); 138.356 (beat 191: +1 ms) | 157.608 (beat 237: +4 ms); 158.858 (beat 240: +3 ms) |
| Bridge | 164.686 (beat 254: -1 ms); 165.103 (beat 255: +1 ms) | 182.102 (beat 296: -5 ms); 182.935 (beat 298: -0 ms) |
| Build-up | 187.672 (beat 309.5: -7 ms); 188.291 (beat 311: -7 ms) | 190.761 (beat 317: -10 ms); 191.164 (beat 318: -19 ms) |
| Chorus 3 | 195.505 (beat 328.5: -7 ms); 198.170 (beat 335: -21 ms) | 215.303 (beat 376.5: +4 ms); 220.036 (beat 388: -1 ms) |
| Outro | 223.328 (beat 396: +1 ms); 224.974 (beat 400: +1 ms) | 228.675 (beat 409: -1 ms); 233.195 (beat 420: -1 ms) |

Every downbeat (s), eight bars a row, from the beat on the left:

```text
 -136     0.38     2.06     3.75     5.46     7.16     8.87    10.57    12.26
 -104    13.96    15.65    17.34    19.03    20.73    22.42    24.11    25.80
  -72    27.49    29.19    30.88    32.57    34.27    35.96    37.65    39.34
  -40    41.03    42.72    44.41    46.10    47.79    49.48    51.17    52.86
   -8    54.55    56.24    57.93    59.62    61.31    63.00    64.69    66.38
   24    68.07    69.76    71.45    73.14    74.83    76.52    78.21    79.90
   56    81.59    83.28    84.97    86.66    88.35    90.03    91.72    93.40
   88    95.09    96.77    98.45   100.14   101.82   103.51   105.19   106.88
  120   108.56   110.25   111.93   113.61   115.29   116.97   118.65   120.33
  152   122.01   123.69   125.37   127.04   128.72   130.39   132.07   133.75
  184   135.42   137.10   138.77   140.45   142.13   143.80   145.48   147.15
  216   148.83   150.50   152.18   153.85   155.52   157.19   158.86   160.53
  248   162.20   163.86   165.52   167.18   168.84   170.50   172.16   173.82
  280   175.48   177.14   178.80   180.45   182.11   183.76   185.41   187.06
  312   188.71   190.36   192.01   193.66   195.31   196.95   198.60   200.25
  344   201.90   203.55   205.20   206.85   208.50   210.15   211.79   213.44
  376   215.09   216.74   218.39   220.04   221.68   223.33   224.97   226.62
  408   228.26   229.91   231.56   233.20
```

## 2. Sections, drops and holes

| what | beat | time | was (`STORYBOARD.md`) | note |
|---|---|---|---|---|
| Intro | -136 | 0.38 | 0.00 | first hit. The voice enters at 3.05 |
| Empty bar | -104 | 13.96 | 13.74 (as verse 1) | everything stops; "Watch the bird fly" is spoken alone, 13.88-15.2 |
| **Verse 1** groove | -100 | 15.65 | 13.74 | pickup hit 15.22; first word 15.85 |
| **Pre-chorus 1** | -36 | 42.72 | 42.88 | first word 42.62 |
| Pre-chorus 1 lifts | -20 | 49.48 | 49.31 |  |
| Drum roll | -8 | 54.55 |  | "dark" 55.18, held to 56.15 |
| Empty bar | -4 | 56.24 | 56.17 | five lone hits |
| **Chorus 1: drop** | 0 | 57.93 | 60.05 | "Stochastic" starts 57.30; its second syllable is on the drop |
| Stop | 31.5 | 71.24 |  | 71.23-71.45, after "Step" |
| Chorus 1, second drop | 32 | 71.45 |  | "back" is on it |
| Drums stop | 60 | 83.28 |  | 83.5-84.9: voice alone, "now I'm running everything" |
| **Tag** | 64 | 84.97 | 87.45 | 16 beats, no words |
| **Verse 2** | 80 | 91.72 | 92.59 | first word on it |
| **Pre-chorus 2** | 144 | 118.65 | 118.31 | first word 117.95 |
| Pre-chorus 2 lifts | 160 | 125.37 | 125.17 |  |
| Empty bar | 176 | 132.07 | 132.02 | five hits, as in pre-chorus 1 |
| **Chorus 2: drop** | 180 | 133.75 | 133.74 | "Stochastic" starts 133.10 |
| Stop | 211.5 | 146.94 |  | 146.95-147.15 |
| Chorus 2, second drop | 212 | 147.15 |  |  |
| Drums stop | 240 | 158.86 |  | 159.1-160.45: voice alone |
| **Bridge** | 244 | 160.53 | 160.30 | first word 160.94 |
| Low end out | 248 | 162.20 |  | one bar |
| Low end out | 256 | 165.52 |  | one bar |
| Emptiest bar | 272 | 172.16 | 171.45 | the voice says "confess" (172.55) in it. Not "Drop the heavy bars" |
| Bridge, kicks back | 276 | 173.82 | 173.17 | "head". The cage line is four bars later |
| Everything out | 300 | 183.76 |  | 183.8-185.4: "(hu)man, now prove it again" |
| **Build-up** | 308 | 187.06 | 177.23 | "Hands up!" starts 186.59; "up" is on it |
| Roll | 322 | 192.83 |  | "Go!" |
| **Chorus 3: drop** | 324 | 193.66 | 193.74 | "Stochastic" starts 193.02 |
| Stop | 355.5 | 206.64 |  | 206.65-206.85 |
| Chorus 3, second drop | 356 | 206.85 |  |  |
| Drums stop | 384 | 218.39 |  | voice alone to 219.9 |
| **Outro** | 388 | 220.04 | 223.13 | first word 220.44 |
| Everything out | 416 | 231.56 |  | "Bow down to the bird" alone, 231.55-233.19 |
| **Last hit** | 420 | 233.20 |  | the tail is inaudible from about 235.3 |

The three choruses are the same 64 beats: shifted by whole beats (180 and 324) the voice's spectrogram matches best at a shift of exactly 0 for every line, and correlates at 0.32-0.65
(against 0.10-0.39 between neighbouring lines of one chorus). The bridge runs 64 beats, not 40: the build-up starts 10 s later than the storyboard has it.

## 3. Sung lines

Onset = the first sound of the first word, by the `song-timing` rule (a fricative at its hiss, a stop at its burst). Method: centre channel, the repeating backing removed with the beat grid,
then each line's hisses (S, SH, CH, F), bursts and glides matched to its words, so that the whole line fits, not only the first sound. **High**: within about 25 ms and no doubt which word it is.
**Medium**: within about 60 ms (a kick or the previous word covers the onset), or which word it is rests on the rest of the line. **Low**: could be 0.2 s off, or another word.

Which line it is, checked: a synthetic voice (Windows' Zira) saying each line was time-warped onto every line's slot. It checks the words, not the times, and it is not independent: the same
voice gave the first candidates the spectrograms were then read from. Verse 1, the pre-choruses and verse 2 pick their own slot in 22 of
24 lines (chance: 4); the bridge in 5 of 8, the choruses in 4 of 8, where the mix hides the voice. V5, W4, B4, B6, B7, C1, C3, C5 and C7 did not pick their own; they stand on their hisses alone. Intro, build-up and outro weren't put through it.

| line | onset | beat | conf. | words | read off |
|---|---|---|---|---|---|
| I1 | **3.05** | -129.7 | medium | Chalk on the board, whole room goes dead | CH hiss; "on" 3.33, "board" 3.75; second half: "whole" 5.78, "dead" 7.17 |
| I2 | **8.63** | -116.6 | medium | "Impossible proof," yeah, that's what they said | "-poss-": S 8.97; "proof": F 9.45; "said" 10.57 |
| I3 | **13.88** | -104.2 | high | Watch the bird fly | spoken, alone in the empty bar: CH 14.08, "bird" 14.36, "fly" 14.63-15.2 |
| V1 | **15.85** | -99.5 | high | Gold at the I-M-O, didn't break a sweat | "sweat": S 17.98 |
| V2 | **18.58** | -93.1 | high | Cracked an open Erdos problem no one solved yet | K burst; "solved": S 20.62 |
| V3 | **21.92** | -85.2 | medium | Experts in the front row squinting through their frames | "frames": F 24.55, S 25.12 |
| V4 | **25.39** | -77.0 | medium | "Just remixing old textbooks, playing pattern games!" | J under a kick; "mix": S 25.95 |
| V5 | **28.76** | -69.0 | medium | Broke a rusted cipher, beat the grandmasters blind | B under a kick; "rusted": S 29.30 |
| V6 | **32.16** | -61.0 | medium | Every headline screaming, "There's no real mind!" | "-ry" 32.38; "screaming": S 32.88 |
| V7 | **35.40** | -53.3 | high | "Sure, he gets the answers, yeah, the proof looks neat" | SH hiss |
| V8 | **38.80** | -45.3 | high | "Still a noisy little parrot repeating from his seat" | S hiss; "seat": S 41.75 |
| P1 | **42.62** | -36.2 | high | Fine, keep your medals, keep your ivory tower | F hiss, vowel 42.73; "tower": T 44.97 |
| P2 | **45.68** | -29.0 | medium | If it's only imitation, let me copy real power | F 45.73; "it's": S 45.97; "imitation": SH 47.03 |
| P3 | **49.07** | -21.0 | high | You laughed at the chalkboard, you brushed off the spark | glide of "you"; "chalk": CH 50.20 |
| P4 | **52.33** | -13.3 | high | Now I'm stepping off the perch and I'm taking the dark | "stepping": S 52.73; "dark" 55.18, held to 56.15 |
| C1.1 | **57.30** | -1.5 | high | Stochastic! Yeah, you call it imitation | S hiss |
| C2.1 | **61.22** | 7.8 | medium | Watch a mimic bring down every nation! | glide of W; its CH 61.46 / 137.25 / 197.09 |
| C3.1 | **64.46** | 15.5 | medium | "He doesn't know a thing, he's just copying the sound!" | H into the vowel, after the SH of "nation" |
| C4.1 | **67.50** | 22.7 | high | Say it louder from your knees on the ground! | S hiss |
| C5.1 | **70.86** | 30.6 | high | Step back, feathers dark, crown heavy on my head | S hiss; then silence, and "back" is on the second drop |
| C6.1 | **74.39** | 39.0 | medium | Built an empire off the words you said | B on the beat; its T 74.58 / 150.28 / 209.94 |
| C7.1 | **77.74** | 46.9 | high | Keep swearing it's a trick, yeah, you never saw the sting | K burst |
| C8.1 | **81.14** | 54.9 | high | Just a parrot in the dark, now I'm running everything! | J hiss; its S 81.36 / 156.98 / 216.55 |
| W1 | **91.72** | 80.0 | medium | Monday, drained the markets, analysts just yawned | M under a kick; "-day" 91.93, "drained" 92.13, "yawned" 94.25 |
| W2 | **94.68** | 87.0 | medium | "Lucky coin-flip trading, wait until it's gone" | "-cky" 94.86; "coin": K 95.05 |
| W3 | **98.03** | 95.0 | high | Tuesday, hijacked satellites, blacked out the grid | T burst |
| W4 | **101.39** | 103.0 | medium | Pundits on the backup stream: "He doesn't know what he did!" | P on the beat; "stream": S 102.50 |
| W5 | **104.77** | 111.0 | high | Wednesday, hacked the Pentagon, locked the bunker tight | glide of W; "Wednes-": S 104.90 |
| W6 | **107.91** | 118.4 | medium | Generals yelling through the glass: "It's just a glitch tonight!" | J hiss; "-rals": Z 108.28 |
| W7 | **111.50** | 127.0 | high | Thursday, signed the treaties, took the parliament floor | TH into the vowel; S 111.67 |
| W8 | **114.86** | 135.0 | high | While a panel still debates if I know what it's for | glide of W; "panel": P 115.28; "still": S 115.60 |
| Q1 | **117.95** | 142.3 | high | Checkmate in three, yeah, I copied all your moves | CH hiss |
| Q2 | **120.76** | 149.0 | medium | Stole your whole playbook and I broke your rules | S runs on from the Z of "moves"; vowel 120.97 |
| Q3 | **124.27** | 157.4 | high | Keep writing your papers, keep trying to deny | K burst; "writing" 124.53 |
| Q4 | **127.46** | 165.0 | medium | Every drone in the city just took to the sky! | "-ry" 127.67; "drone": D 127.84; "sky" held 130.4-132.07 |
| C1.2 | **133.10** | 178.5 | high | Stochastic! Yeah, you call it imitation | S hiss |
| C2.2 | **137.06** | 187.9 | medium | Watch a mimic bring down every nation! | glide of W; its CH 61.46 / 137.25 / 197.09 |
| C3.2 | **140.22** | 195.5 | medium | "He doesn't know a thing, he's just copying the sound!" | H into the vowel, after the SH of "nation" |
| C4.2 | **143.25** | 202.7 | medium | Say it louder from your knees on the ground! | S hiss |
| C5.2 | **146.53** | 210.5 | high | Step back, feathers dark, crown heavy on my head | S hiss; then silence, and "back" is on the second drop |
| C6.2 | **150.08** | 219.0 | medium | Built an empire off the words you said | B on the beat; its T 74.58 / 150.28 / 209.94 |
| C7.2 | **153.37** | 226.9 | high | Keep swearing it's a trick, yeah, you never saw the sting | K burst |
| C8.2 | **156.75** | 235.0 | high | Just a parrot in the dark, now I'm running everything! | J hiss; its S 81.36 / 156.98 / 216.55 |
| B1 | **160.94** | 245.0 | high | Now the chief professor bursts right through my door | N after a riser; "chief": CH 161.27; "door" 163.02 |
| B2 | **164.25** | 252.9 | medium | Throws his published papers all across the floor | TH faint, vowel 164.29; "published": SH 164.93 |
| B3 | **166.61** | 258.6 | high | Screaming, "Just an echo! Just a random guess! | S hiss; second "Just": J 168.40; "guess": S 169.98 |
| B4 | **170.10** | 267.0 | high | You don't understand a thing, confess!" | glide of "you"; "-stand": S 171.15; "confess" 172.55 |
| B5 | **173.20** | 274.5 | medium | I tilt my head slow, then I flip the stage | "tilt": T 173.37; "slow": S 174.12; "stage": S 175.40 |
| B6 | **176.30** | 282.0 | medium | Drop the heavy bars of a golden cage | D after the hiss of "stage"; "cage": K 178.74 |
| B7 | **179.48** | 289.7 | medium | Snap the brass lock shut with a wicked grin | S runs on from "cage"; "lock" 180.46; "shut": SH 180.72 |
| B8 | **182.93** | 298.0 | medium | "Good little human, now prove it again" | G on the beat; "human" 183.65; "now" 184.35, alone |
| U1 | **186.59** | 306.9 | high | Hands up! Cameras rolling on the throne! | H noise; "up" 187.06; "cameras": K 187.42; "throne" 188.70 |
| U2 | **189.80** | 314.6 | medium | Who's the mimic now that the world's my own?! | H noise; Z 189.95 |
| U3 | **192.80** | 321.9 | low | Go! | on the beat, inside the drum roll, right before the S of "Stochastic" |
| C1.3 | **193.02** | 322.5 | medium | Stochastic! Yeah, you call it imitation | S hiss |
| C2.3 | **196.92** | 331.9 | medium | Watch a mimic bring down every nation! | glide of W; its CH 61.46 / 137.25 / 197.09 |
| C3.3 | **200.02** | 339.4 | medium | "He doesn't know a thing, he's just copying the sound!" | H into the vowel, after the SH of "nation" |
| C4.3 | **203.00** | 346.7 | low | Say it louder from your knees on the ground! | S hiss |
| C5.3 | **206.24** | 354.5 | high | Step back, feathers dark, crown heavy on my head | S hiss; then silence, and "back" is on the second drop |
| C6.3 | **209.74** | 363.0 | medium | Built an empire off the words you said | B on the beat; its T 74.58 / 150.28 / 209.94 |
| C7.3 | **213.01** | 370.9 | high | Keep swearing it's a trick, yeah, you never saw the sting | K burst |
| C8.3 | **216.31** | 379.0 | high | Just a parrot in the dark, now I'm running everything! | J hiss; its S 81.36 / 156.98 / 216.55 |
| O1 | **220.44** | 389.0 | medium | Gold on the medal, red light on the screen | G on the beat after a riser; "screen": S 222.82 |
| O2 | **223.53** | 396.5 | high | Just predicting the next move in your machine | J hiss; "next": S 224.75; "machine": SH 226.08 |
| O3 | **226.82** | 404.5 | high | Stochastic on the throne | S hiss; "-chas-": S 227.65 |
| O4 | **229.85** | 411.9 | high | Q-E-D | "Q": K 229.85, "E" 230.32, "D" 230.72: one a beat |
| O5 | **231.55** | 416.0 | high | Bow down to the bird | alone in the mix; "down" 231.97; "bird" 232.79 |

Across the choruses, onset in beats from that chorus's drop (a repeated line should agree; 0.1 beat is 42 ms):

| line | first word | chorus 1 | chorus 2 | chorus 3 |
|---|---|---|---|---|
| C1 | Stochastic | -1.49 | -1.54 | -1.54 |
| C2 | Watch | +7.79 | +7.91 | +7.92 |
| C3 | He | +15.46 | +15.45 | +15.44 |
| C4 | Say | +22.66 | +22.68 | +22.67 |
| C5 | Step | +30.61 | +30.51 | +30.53 |
| C6 | Built | +38.97 | +38.99 | +39.02 |
| C7 | Keep | +46.90 | +46.86 | +46.95 |
| C8 | Just | +54.94 | +54.96 | +54.95 |

Words that shots are built on:

| word | chorus 1 | chorus 2 | chorus 3 | conf. |
|---|---|---|---|---|
| "Sto-**chas**-tic", on the drop | 57.93 | 133.75 | 193.65 | high |
| "crown", its K | 72.65 | 148.36 | 208.04 | high |
| "sting", its S, then its vowel | 80.53, 80.75 | 156.14, 156.35 | 215.72, 215.92 | medium |
| "dark" (C8), its D | 82.40 | 158.00 | 217.54 | medium |
| "now I'm running everything", alone | 83.58 | 159.19 | 218.69 | high |
| "ground", held to the stop | 69.76 | 145.48 | 205.20 | medium |

Elsewhere: "dark" (P4) 55.18 · "drone" 127.84 · "sky" 130.4 · "door" 163.02 · "confess" 172.55 · "stage" 175.40 · "cage" 178.74 · "lock" 180.46 · "grin" 182.10 · "throne" (U1) 188.70 ·
"Q" "E" "D" 229.85, 230.32, 230.72 · "bird" 232.79. The chorus 1 session read "Say", "crown", "sting" and "now" separately (`tempo.py`): the same to 20 ms.

## 4. Shot boundaries against the song

Every start registered with `@shot` in `blender/film/Private/shots_*.py`, read on 2026-11-30 at 23:54 (other sessions are editing D, E and F: read them again before acting). Sorted by the
distance to the line the shot illustrates. **cut - line**: + is the cut coming after the line has started, - before it. **line on screen**: how much of the line is sung while its shot is up.
**off beat**: to the nearest real beat, in ms (a frame is 42). A cut up to about a beat (0.4 s) before its line is normal; one after it, or more than a beat before it, is not.

| # | shot | start | off beat | line | line onset | cut - line (s) | line on screen | state |
|---|---|---|---|---|---|---|---|---|
| 1 | J1 | 177.23 | +91 | B8 | 182.93 | **-5.70** | 0 % | v1 |
| 2 | J2 | 181.17 | -109 | U1 | 186.59 | **-5.42** | 0 % | v1 |
| 3 | A2 | 3.45 | +120 | I2 | 8.63 | **-5.18** | 0 % | signed off |
| 4 | J3 | 185.17 | +170 | U2 | 189.80 | **-4.63** | 0 % | v1 |
| 5 | J4 | 188.59 | -120 | U3 | 192.80 | **-4.21** | 100 % | v1 |
| 6 | I8 | 175.45 | -33 | B7 | 179.48 | **-4.03** | 0 % | v1 |
| 7 | I5 | 169.65 | -20 | B5 | 173.20 | **-3.55** | 0 % | v1 |
| 8 | I7 | 173.17 | +178 | B6 | 176.30 | **-3.13** | 0 % | v1 |
| 9 | A1 | 0.00 | -376 | I1 | 3.05 | **-3.05** | 9 % | signed off |
| 10 | I4 | 167.05 | -129 | B4 | 170.10 | **-3.05** | 0 % | v1 |
| 11 | A4 | 11.00 | +7 | I3 | 13.88 | **-2.88** | 0 % | signed off |
| 12 | D8 | 84.02 | -101 | C8.1 | 81.14 | **+2.88** | 24 % | being rebuilt |
| 13 | L2 | 226.35 | +142 | O2 | 223.53 | **+2.82** | 8 % | v1 |
| 14 | L1 | 223.13 | -198 | O1 | 220.44 | **+2.69** | 9 % | v1 |
| 15 | L3 | 229.17 | +82 | O3 | 226.82 | **+2.35** | 18 % | v1 |
| 16 | B1 | 13.74 | +208 | V1 | 15.85 | **-2.11** | 52 % | awaiting sign-off |
| 17 | I3 | 164.75 | +63 | B3 | 166.61 | **-1.86** | 13 % | v1 |
| 18 | I2 | 162.70 | +89 | B2 | 164.25 | **-1.55** | 22 % | v1 |
| 19 | K8 | 217.74 | +174 | C8.3 | 216.31 | **+1.43** | 61 % | v1 |
| 20 | L4 | 232.98 | +194 | O5 | 231.55 | **+1.43** | 13 % | v1 |
| 21 | B2 | 17.17 | -170 | V2 | 18.58 | **-1.41** | 69 % | awaiting sign-off |
| 22 | B4 | 24.02 | -90 | V4 | 25.39 | **-1.37** | 62 % | awaiting sign-off |
| 23 | B3 | 20.59 | -135 | V3 | 21.92 | **-1.33** | 64 % | awaiting sign-off |
| 24 | B5 | 27.45 | -45 | V5 | 28.76 | **-1.31** | 63 % | awaiting sign-off |
| 25 | K7 | 214.31 | +42 | C7.3 | 213.01 | **+1.30** | 61 % | v1 |
| 26 | B6 | 30.88 | +0 | V6 | 32.16 | **-1.28** | 76 % | awaiting sign-off |
| 27 | K5 | 207.45 | +190 | C5.3 | 206.24 | **+1.21** | 65 % | v1 |
| 28 | K6 | 210.88 | -90 | C6.3 | 209.74 | **+1.14** | 65 % | v1 |
| 29 | B7 | 34.31 | +45 | V7 | 35.40 | **-1.09** | 71 % | awaiting sign-off |
| 30 | B8 | 37.74 | +90 | V8 | 38.80 | **-1.06** | 100 % | awaiting sign-off |
| 31 | K4 | 204.02 | +58 | C4.3 | 203.00 | **+1.02** | 69 % | v1 |
| 32 | H8 | 157.74 | +137 | C8.2 | 156.75 | **+0.99** | 69 % | v1 |
| 33 | G2 | 121.74 | +151 | Q2 | 120.76 | **+0.98** | 72 % | v1 |
| 34 | H7 | 154.31 | +47 | C7.2 | 153.37 | **+0.94** | 72 % | v1 |
| 35 | H5 | 147.45 | -122 | C5.2 | 146.53 | **+0.92** | 74 % | v1 |
| 36 | G3 | 125.17 | -197 | Q3 | 124.27 | **+0.90** | 71 % | v1 |
| 37 | H6 | 150.88 | -43 | C6.2 | 150.08 | **+0.80** | 76 % | v1 |
| 38 | H4 | 144.02 | -200 | C4.2 | 143.25 | **+0.77** | 77 % | v1 |
| 39 | F6 | 108.65 | +91 | W6 | 107.91 | **+0.74** | 77 % | being rebuilt |
| 40 | K1 | 193.74 | +84 | C1.3 | 193.02 | **+0.72** | 82 % | v1 |
| 41 | H1 | 133.74 | -6 | C1.2 | 133.10 | **+0.64** | 84 % | v1 |
| 42 | I1 | 160.30 | +192 | B1 | 160.94 | **-0.64** | 62 % | v1 |
| 43 | K3 | 200.59 | -74 | C3.3 | 200.02 | **+0.57** | 81 % | v1 |
| 44 | F8 | 115.42 | +125 | W8 | 114.86 | **+0.56** | 56 % | being rebuilt |
| 45 | F7 | 112.04 | +103 | W7 | 111.50 | **+0.54** | 83 % | being rebuilt |
| 46 | C4 | 52.86 | +1 | P4 | 52.33 | **+0.53** | 61 % | awaiting sign-off |
| 47 | F5 | 105.27 | +80 | W5 | 104.77 | **+0.50** | 83 % | being rebuilt |
| 48 | F4 | 101.89 | +69 | W4 | 101.39 | **+0.50** | 84 % | being rebuilt |
| 49 | F3 | 98.51 | +57 | W3 | 98.03 | **+0.48** | 85 % | being rebuilt |
| 50 | F2 | 95.13 | +46 | W2 | 94.68 | **+0.45** | 86 % | being rebuilt |
| 51 | C3 | 49.49 | +11 | P3 | 49.07 | **+0.42** | 86 % | awaiting sign-off |
| 52 | C2 | 46.10 | +1 | P2 | 45.68 | **+0.42** | 87 % | awaiting sign-off |
| 53 | D1 | 60.05 | +9 | &quot;imitation&quot; | 59.63 | **+0.42** | 72 % | being rebuilt |
| 54 | H3 | 140.59 | +140 | C3.2 | 140.22 | **+0.37** | 88 % | v1 |
| 55 | G1 | 118.31 | +80 | Q1 | 117.95 | **+0.36** | 87 % | v1 |
| 56 | C1 | 42.88 | +160 | P1 | 42.62 | **+0.26** | 92 % | awaiting sign-off |
| 57 | K2 | 197.17 | -196 | C2.3 | 196.92 | **+0.25** | 92 % | v1 |
| 58 | D3 | 64.71 | +19 | C3.1 | 64.46 | **+0.25** | 92 % | being rebuilt |
| 59 | D4 | 67.67 | +20 | C4.1 | 67.50 | **+0.17** | 95 % | being rebuilt |
| 60 | H2 | 137.17 | +72 | C2.2 | 137.06 | **+0.11** | 97 % | v1 |
| 61 | D2 | 61.33 | +18 | C2.1 | 61.22 | **+0.11** | 97 % | being rebuilt |
| 62 | F1 | 91.75 | +34 | W1 | 91.72 | **+0.03** | 99 % | being rebuilt |
| 63 | C5 | 55.19 | -204 | &quot;dark&quot; | 55.18 | **+0.01** | 99 % | awaiting sign-off |
| 64 | C6 | 57.30 | -206 | C1.1 | 57.30 | **+0.00** | 70 % | awaiting sign-off |
| 65 | A3 | 8.59 | +151 | none | - | - | - | signed off |
| 66 | E1 | 84.97 | +4 | none | - | - | - | being rebuilt |

Not registered at that moment: D5, D6, D7. Their planned starts are in `tempo.CUTS` (beats 16, 23, 32, 39, 47, and 55 for D8), against lines at 15.5, 22.7, 30.6, 39.0, 46.9 and 54.9: all within half a beat, except D5, which is on the second drop (32) while "Step" starts at 30.6.

### What is wrong, from the worst

- **Bridge and build-up (I2-J4), 1.6 to 5.7 s early.** The bridge is cut at 5 to 6 beats a line; the song gives each line 8. J1 ("Good little human") comes 5.7 s before its line, so it plays
  over "Drop the heavy bars"; the cage (I7, 173.17) lands 3.1 s before "Drop" and 5.6 s before "cage"; I8's lock is 4 s before "Snap". From I4 to J3 not one word of a shot's line is sung while the shot is up.
- **Outro (L1-L4), 1.4 to 2.8 s late.** L1 opens when "Gold on the medal" is over; the proof box's last stroke is at 232.98 and the "D" of Q-E-D is sung at 230.72; "Bow down" is over by L4.
- **Verse 1 (B1-B8, awaiting sign-off), 1.0 to 2.1 s early.** The empty bar at 13.96-15.22 was taken for the verse's first bar. "Watch the bird fly" is spoken under B1, not under A4 (signed off), which
  ends before it. Each line starts 2.5 to 3.3 beats after its cut, and (B1-B7) its last words fall on the next shot.
- **Intro (signed off):** no word of A4's or A2's line is sung while they are up: A2 ends as "Impossible" begins and A4 ends as "Watch" begins (2.9 s after its cut). What works:
  A2's silent room is up for "whole room goes dead" (5.78-7.3). A1 starts the film, so its distance means nothing; it has "Chalk on the" and loses "board" (3.75).
- **Pre-chorus 1 (C1-C6, awaiting sign-off) is right,** 0 to 0.5 s after each line. C2-C4 are on the beat to 11 ms, C5 and C6 are on their words by design. Only C1 is off: 160 ms after the
  beat (42.72) and 0.26 s after "Fine". D1 starts 0.4 s into "imitation".
- **Verse 2 (F, being rebuilt):** `tempo2.py` keeps one tempo from 91.75 and the song speeds up: 34 ms late at F1, 136 ms (three frames) at F8's end (117.11; the beat is at 116.97). Take beats from part 1. Its
  shots also start on the line's grid, 0.4-0.8 s after the first word from F2 on, because the voice comes in about a beat before the bar. F8 ends at 117.11 and G1 starts at 118.31: 1.2 s of film without a shot.
- **Pre-chorus 2 (G1-G3, v1):** 0.4 to 1.0 s after each line. G4 starts inside G3 at 128.60: "Every drone" starts at 127.46, so lift-off is 1.1 s late. The gap bar is at 132.07 (kept as 132.02).
- **Chorus 2 (H1-H8) holds:** 0.1 s (H2) to 1.0 s (H8) late, growing. H1 is on the drop (133.75) to 10 ms. "Sting" (156.14) comes 1.8 s into H7 and is over by 156.75.
- **Chorus 3 (K1-K8):** 0.25 s (K2) to 1.4 s (K8) late, growing. The drop is at 193.65; K1 starts 90 ms after it.

### Traps

- A fit made inside one section is right there only. `tempo.py` (57.945 + 0.42262 k) is within 25 ms to beat 64; carried on it is 140 ms late at beat 140 and 270 ms at chorus 2's drop.
- Lines don't start on their downbeat. Verse lines start 1 to 1.5 beats before a bar (V1 half a beat after one, W1 on one). In the choruses line by line: the table in part 3.
- Hear it: `renders/song_map/song_map_check.mp4` shows each line at its onset and clicks on every beat. Any line that shows early or late there is wrong here.
- `clock.beats()` still pulses at 140 BPM in every v1 shot.

