"""Times every sung word for the subtitles and writes video/src/subtitles/words.json.

Measured anchors (lines.json) are kept as they are. Whisper's times are warped between them; words it missed are spread by syllables.
  python time_words.py           write words.json
  python time_words.py --check   leave each anchor out in turn and report how far its prediction lands
"""

import json
import re
import statistics
import sys
from pathlib import Path

from align import best_match, letters, load_run

HERE = Path(__file__).parent
OUT = HERE.parent.parent / "src" / "subtitles" / "words.json"
RUNS = [load_run(HERE / "whisper" / name) for name in ("q7.json", "q10.json")]
END = {"onset": 235.6, "text": "end"}  # stands in for a line after the last one
GAP, SYLLABLE, LAST_WORD, SQUEEZE = 0.04, 0.17, 0.6, 0.08  # least gap between onsets; a syllable when nothing else says; a line's last word; least time a syllable


def tokenize(text):
    """Words of a line: shown text, lookup key, and whether a space follows ('|' splits without one)."""
    words = []
    for chunk in text.split(" "):
        parts = chunk.split("|")
        for k, part in enumerate(parts):
            words.append({"text": part, "key": letters(part), "space": k == len(parts) - 1})
    return words


def syllables(text):
    """Rough syllable count: vowel groups, each spelled-out letter (I-M-O) one."""
    parts = [letters(part) for part in text.split("-")]
    return sum(max(1, len(re.findall(r"[aeiouy]+", part))) for part in parts if part) or 1


def beat_time(knots, k):
    """Song seconds of beat k, straight between the song map's knots."""
    pair = next((p for p in zip(knots, knots[1:]) if k <= p[1][0]), knots[-2:])
    (a, start), (b, end) = pair
    return start + (end - start) * (k - a) / (b - a)


def beat_count(knots, t):
    """The beat at song seconds t, fractions included: the inverse of beat_time."""
    pair = next((p for p in zip(knots, knots[1:]) if t <= p[1][1]), knots[-2:])
    (a, start), (b, end) = pair
    return a + (b - a) * (t - start) / (end - start)


def anchor_index(keys, name):
    """Index of an anchor's word: 'word' or 'word#n' for its n-th occurrence. Raises if the line has no such word."""
    key, _, nth = name.partition("#")
    return [i for i, k in enumerate(keys) if k == key][int(nth or 1) - 1]


def anchors_of(line, keys, context):
    """{word index: (start, held end or None)}: the onset, another chorus's anchors moved by whole beats, then the line's own."""
    named = {}
    if "copy" in line:
        source, shift = line["copy"]
        knots = context["knots"]
        for name, value in context["by_id"][source]["anchors"].items():
            start, end = (value if isinstance(value, list) else [value, None])
            moved = beat_time(knots, beat_count(knots, start) + shift)
            named[name] = (moved, end and moved + end - start)
    for name, value in line["anchors"].items():
        named[name] = tuple(value) if isinstance(value, list) else (value, None)
    found = {anchor_index(keys, name): value for name, value in named.items()}
    found.pop(context.get("drop"), None)
    found[0] = (line["onset"], found.get(0, (None, None))[1])
    return found


def warp(heard, fixed):
    """Whisper's starts moved onto the measured clock: straight between the anchors on either side, else shifted by the nearest one."""
    pivots = [(i, heard[i], fixed[i][0]) for i in sorted(fixed) if heard[i] is not None]
    out = [None] * len(heard)
    for i, w in enumerate(heard):
        if w is None or i in fixed:
            continue
        before = [p for p in pivots if p[0] < i]
        after = [p for p in pivots if p[0] > i]
        if before and after and before[-1][1] < w < after[0][1]:
            (_, wa, ta), (_, wb, tb) = before[-1], after[0]
            out[i] = ta + (w - wa) * (tb - ta) / (wb - wa)
        elif before or after:
            _, wp, tp = before[-1] if before else after[0]
            out[i] = tp + w - wp
    return out


def settle(words, fixed, warped):
    """Final starts: anchors, then warped times that keep the order, then syllable spread for the rest."""
    starts = [fixed[i][0] if i in fixed else None for i in range(len(words))]
    for i, t in enumerate(warped):
        later = [starts[j] for j in range(i + 1, len(words)) if j in fixed]
        earlier = [s for s in starts[:i] if s is not None]
        if t is not None and (not earlier or t > earlier[-1] + GAP) and (not later or t < later[0] - GAP):
            starts[i] = t
    return unsqueeze(words, starts, fixed)


def unsqueeze(words, starts, fixed):
    """Drops whisper times that leave the words before or after them less than SQUEEZE a syllable (a misheard line)."""
    while True:
        known = [i for i, s in enumerate(starts) if s is not None]
        room = lambda a, b: (starts[b] - starts[a]) / sum(syllables(words[k]["text"]) for k in range(a, b))
        bad = [b for a, b, c in zip(known, known[1:], known[2:] + [None])
               if b not in fixed and (room(a, b) < SQUEEZE or (c is not None and room(b, c) < SQUEEZE))]
        if not bad:
            return starts
        starts[bad[0]] = None


def spread(words, starts, limit):
    """Fills unknown starts by syllables between known neighbours; after the last known one, a syllable each, squeezed before limit."""
    known = [i for i, s in enumerate(starts) if s is not None]
    for a, b in zip(known, known[1:] + [len(words)]):
        weights = [syllables(words[k]["text"]) for k in range(a, b)]
        span = starts[b] - starts[a] if b < len(words) else min(sum(weights) * SYLLABLE, limit - starts[a])
        for k in range(a + 1, b):
            starts[k] = starts[a] + span * sum(weights[: k - a]) / sum(weights)
    return starts


def time_line(line, after, context):
    """Every word of one line with start, end and where its start came from. after: the next line, whose onset bounds this one."""
    next_onset = after["onset"]
    words = tokenize(line["text"]) + tokenize(after["text"])[:1]  # the next line's first word: one more pivot, then dropped
    keys = [w["key"] for w in words]
    fixed = anchors_of(line, keys, context)
    fixed[len(words) - 1] = (next_onset, None)
    heard, _, _ = best_match(keys, RUNS, (line["onset"] - 1.2, next_onset + 1.0))
    settled = settle(words, fixed, warp(heard, fixed))
    starts = spread(words, list(settled), next_onset)
    words, fixed = words[:-1], {i: v for i, v in fixed.items() if i < len(words) - 1}
    for i, word in enumerate(words):
        word["start"], word["line"] = starts[i], line["id"]
        word["source"] = "anchor" if i in fixed else "whisper" if settled[i] is not None else "spread"
        word["end"] = starts[i + 1] if i + 1 < len(words) else last_end(word, fixed.get(i), next_onset)
    return words


def last_end(word, anchor, next_onset):
    """A line's last word: its held end if measured, else a short hold, never into the next line."""
    held = anchor[1] if anchor and anchor[1] else word["start"] + LAST_WORD
    return min(held, next_onset - 0.02)


def time_all(context):
    """Every word of the song, line by line."""
    lines = context["lines"]
    return [word for line, nxt in zip(lines, lines[1:] + [END]) for word in time_line(line, nxt, context)]


def check(context):
    """Leave-one-out: each anchor (onsets excepted) predicted with itself removed. Prints the error spread."""
    errors = []
    lines = context["lines"]
    for n, line in enumerate(lines):
        keys = [w["key"] for w in tokenize(line["text"])]
        nxt = lines[n + 1] if n + 1 < len(lines) else END
        for index, (start, _) in anchors_of(line, keys, context).items():
            if index == 0:
                continue
            words = time_line(line, nxt, {**context, "drop": index})
            errors.append((abs(words[index]["start"] - start), line["id"], words[index]["text"], words[index]["source"]))
    errors.sort()
    print("anchors", len(errors), "median %.3f  p90 %.3f  max %.3f" % (
        statistics.median(e[0] for e in errors), errors[int(len(errors) * 0.9)][0], errors[-1][0]))
    for e in errors[-12:]:
        print("  %.3f %s %s (%s)" % e)


def main():
    data = json.loads((HERE / "lines.json").read_text(encoding="utf-8"))
    context = {"lines": data["lines"], "knots": data["knots"], "by_id": {line["id"]: line for line in data["lines"]}}
    if "--check" in sys.argv:
        return check(context)
    words = [{"text": w["text"], "line": w["line"], "startMs": round(w["start"] * 1000), "endMs": round(w["end"] * 1000),
              "space": w["space"], "source": w["source"]} for w in time_all(context)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(words, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(words), "words ->", OUT)


if __name__ == "__main__":
    main()
