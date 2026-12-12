# Karaoke subtitles: timing words without stems, placing text without saliency

- **Whisper knows the words, not the times.** ffmpeg's `whisper` (`ggml-base.en.bin`, `max_len=1`) over the mix names most sung words, even in the choruses, but its
  times drift 0.1–0.6 s, differently per window (queue 7 s vs 10 s disagree by 0.3 s). Its time used directly would light words visibly early or late.
- **Warp it onto what is measured.** With measured line onsets and a few measured words per line, warping whisper's times piecewise-linearly between the
  anchors on either side (the next line's onset counts as one) gives a median 0.12 s leave-one-out error. Shifting by the nearest anchor alone extrapolates
  badly at line ends. Run whisper twice with different queue sizes and take, per line, the run that matches more letters.
- **Match letters, not tokens.** Whisper splits words (`St och astic`, `par rot`). Aligning the line's letters to whisper's letters (difflib) survives that and
  most mishearings. A misheard line shows as several words crammed into a few hundredths: drop whisper times that leave under 0.08 s a syllable.
- **Edge detail is not "something interesting".** A blurred-gradient score under the text box finds calm floor and sky well, but it rated a hand on a chess
  board and a professor's hand on a desk as calmer than blurred background. Let it choose only within the bottom row (sideways nudges); moving text up is
  a decision made by looking.
- **Keep the subbed and unsubbed films apart.** Subtitles render alone as transparent PNGs and are laid over the ProRes clips in the join. Redrawing them
  takes minutes and never touches the film's frames; a fix spliced into the clips reaches the subbed film by joining again.
