"""The subtitles' word times and cues hold their rules. Run from video/scripts/subtitles/: python -m unittest test_subtitles"""

import json
import unittest
from pathlib import Path

import make_cues
import time_words

HERE = Path(__file__).parent
LYRICS = (HERE.parent.parent.parent / "docs" / "specs" / "song.md").read_text(encoding="utf-8")
DATA = json.loads((HERE / "lines.json").read_text(encoding="utf-8"))
CONTEXT = {"lines": DATA["lines"], "knots": DATA["knots"], "by_id": {line["id"]: line for line in DATA["lines"]}}
WORDS = time_words.time_all(CONTEXT)


plain = time_words.letters


class WordTimes(unittest.TestCase):
    def test_every_line_is_on_the_lyric_sheet(self):
        sheet = plain(LYRICS)
        for line in DATA["lines"]:
            self.assertIn(plain(line["text"].replace("|", "")), sheet, line["id"])

    def test_starts_rise_and_ends_follow(self):
        for a, b in zip(WORDS, WORDS[1:]):
            self.assertLess(a["start"], b["start"], (a["line"], a["text"], b["text"]))
        for word in WORDS:
            self.assertLess(word["start"], word["end"], (word["line"], word["text"]))

    def test_anchors_are_kept_exactly(self):
        for line in DATA["lines"]:
            words = [w for w in WORDS if w["line"] == line["id"]]
            keys = [w["key"] for w in words]
            self.assertEqual(words[0]["start"], line["onset"])
            for name, value in line["anchors"].items():
                start = value[0] if isinstance(value, list) else value
                self.assertEqual(words[time_words.anchor_index(keys, name)]["start"], start, (line["id"], name))

    def test_no_word_is_crammed(self):
        for a, b in zip(WORDS, WORDS[1:]):
            if a["line"] == b["line"]:
                self.assertGreaterEqual(b["start"] - a["start"], 0.04, (a["line"], a["text"]))

    def test_beat_grid_round_trips(self):
        for t in (5.0, 57.93, 133.75, 200.0):
            self.assertAlmostEqual(time_words.beat_time(DATA["knots"], time_words.beat_count(DATA["knots"], t)), t, places=6)


class Cues(unittest.TestCase):
    def setUp(self):
        self.words = [{"text": w["text"], "startMs": round(w["start"] * 1000), "endMs": round(w["end"] * 1000)} for w in WORDS]

    def test_long_chunks_are_halved_never_after_a_weak_word(self):
        line = [{"text": t, "startMs": 0, "endMs": 100} for t in "Now I’m stepping off the perch and I’m taking the dark".split()]
        breaks = make_cues.auto_breaks(line)
        for start in breaks[1:]:
            self.assertNotIn(line[start - 1]["text"].lower(), make_cues.WEAK)

    def test_a_held_word_keeps_its_own_cue(self):
        line = [{"text": "Stochastic!", "startMs": 0, "endMs": 1900}, {"text": "Yeah,", "startMs": 1900, "endMs": 2300},
                {"text": "you", "startMs": 2300, "endMs": 2500}]
        self.assertEqual(make_cues.auto_breaks(line), [0, 1])

    def test_cues_never_overlap(self):
        cues = [{"first": n, "last": n} for n in range(len(self.words))]
        cues = make_cues.show_windows(cues, self.words)
        for a, b in zip(cues, cues[1:]):
            self.assertLessEqual(a["hideMs"], b["showMs"])
            self.assertLess(a["showMs"], a["hideMs"])


if __name__ == "__main__":
    unittest.main()
