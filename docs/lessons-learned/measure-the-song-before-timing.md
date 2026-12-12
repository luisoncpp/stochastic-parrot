# Measure the song before timing anything to it

- The project's 140 BPM grid came from a tempo estimate and was never checked against the hits. Kicks and the Fourier strength of the onsets
  (4-11 times higher) say about 142, drifting from 141.4 to 143.5. A 1.4 % error is a whole beat after 30 s: section starts, cuts and "on the beat"
  events were up to 0.2 s off in pre-chorus 1, and chorus 1's drop was five beats off.
- A grid that fits one section by its phase proves nothing. Check it against single kicks at both ends of the stretch you're timing.
- Words can be read off a spectrogram of the mix: keep the bins that are equal in both channels. An S is a block over 4 kHz with nothing below, a held
  note is flat lines. A repeated chorus checks it: the same picture must show at both places.
- A user's "it doesn't fit the song" may be a timing error in the map, not in the staging. Measure first.
- Which bar a line is in can't be told from bars and gaps: two readings of chorus 1, 1.7 s apart, both fitted. ffmpeg has a `whisper` filter (model `ggml-base.en.bin`, `max_len=1`,
  `use_gpu=false`): run it over several windows and over every repeat of the chorus. It tells which words are where; its times are up to 0.4 s off, so the onset still comes from the spectrogram.
- For beats, no speech recogniser, `librosa` or stems were needed: `ffmpeg`, `scipy` and Pillow did it.
