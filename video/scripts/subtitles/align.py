"""Whisper's words lined up with a lyric line, letter by letter. Whisper finds the words; its clock drifts, so callers warp it onto measured anchors."""

import difflib
import json
import re
import unicodedata


def letters(text):
    """Lower-case letters only, accents dropped (Erdős: erdos): the key a word is matched and looked up by."""
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", text).lower())


def load_run(path):
    """One whisper run (ffmpeg's whisper filter, json lines): [(letters, start s, end s)], tokens with letters only."""
    tokens = []
    with open(path, encoding="utf-8", errors="replace") as source:
        for row in source:
            token = json.loads(row)
            key = letters(token["text"])
            if key:
                tokens.append((key, token["start"] / 1000, token["end"] / 1000))
    return tokens


def _chars_of_run(tokens, window):
    """Letters of the tokens inside the window, each with the time it is spoken at (spread across its token)."""
    chars, times = [], []
    for key, start, end in tokens:
        if not window[0] <= start <= window[1]:
            continue
        for k, char in enumerate(key):
            chars.append(char)
            times.append(start + (end - start) * k / len(key))
    return chars, times


def _chars_of_words(keys):
    """Letters of the lyric words, each with the index of its word."""
    chars, owner = [], []
    for index, key in enumerate(keys):
        chars.extend(key)
        owner.extend([index] * len(key))
    return chars, owner


def match_line(keys, tokens, window):
    """For each lyric word, whisper's time for its first sound and for its last letter (None where unmatched), and the match size."""
    run_chars, run_times = _chars_of_run(tokens, window)
    word_chars, owner = _chars_of_words(keys)
    matcher = difflib.SequenceMatcher(None, word_chars, run_chars, autojunk=False)
    heard = {}
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            heard[block.a + k] = run_times[block.b + k]
    starts, ends, first = [None] * len(keys), [None] * len(keys), 0
    for index, key in enumerate(keys):
        if first in heard:
            starts[index] = heard[first]
        elif len(key) > 1 and first + 1 in heard:
            starts[index] = heard[first + 1] - 0.06  # one letter late: back off about a letter
        last = first + len(key) - 1
        ends[index] = heard.get(last)
        first += len(key)
    return starts, ends, len(heard)


def best_match(keys, runs, window):
    """match_line on every whisper run; the run that matches the most letters wins."""
    results = [match_line(keys, tokens, window) for tokens in runs]
    return max(results, key=lambda result: result[2])
