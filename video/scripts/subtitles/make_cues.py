"""Groups the timed words into cues (what is on screen at once) and writes video/src/subtitles/cues.json.

A line is cut after punctuation, chunks over MAX_WORDS or MAX_CHARS are halved, single words join a neighbour unless held long.
overrides.json, by line id: "breaks" (indices in the line where a new cue starts) replaces the automatic cut; "place" (one preset,
or one per cue) beats places.json, which place_cues.py writes from the frames.
  python make_cues.py
"""

import json
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parent.parent / "src" / "subtitles"
MAX_WORDS, MAX_CHARS, HELD = 5, 32, 1200  # most words and letters in a cue (a joined lone word may add one); a word held this long (ms) keeps its own cue
WEAK = {"the", "a", "an", "and", "of", "to", "in", "on", "at", "my", "your", "his", "their", "from", "i’m", "it’s", "that", "if"}  # never last in a cue
LEAD, TAIL, BRIDGE, CLEAR = 250, 500, 300, 250  # ms shown before the first word, after the last; gaps shorter than BRIDGE are closed; the previous cue's last word keeps CLEAR
CUT_AFTER = (",", "!", "?", ":", "—", ";", ".")


def read_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def chars(words):
    return sum(len(w["text"]) + 1 for w in words)


def halve(chunk):
    """Splits a chunk that is too long where the two halves are closest in letters; repeats until each fits."""
    if len(chunk) <= MAX_WORDS and chars(chunk) <= MAX_CHARS:
        return [chunk]
    cut = min(range(1, len(chunk)), key=lambda k: abs(chars(chunk[:k]) - chars(chunk[k:])) + 40 * (chunk[k - 1]["text"].lower() in WEAK))
    return halve(chunk[:cut]) + halve(chunk[cut:])


def auto_breaks(words):
    """Indices in the line where a cue starts: after punctuation, halved when long, lone words joined to a neighbour."""
    chunks, current = [], []
    for word in words:
        current.append(word)
        if word["text"].rstrip("”\"").endswith(CUT_AFTER) or word["text"].endswith("—"):
            chunks.append(current)
            current = []
    chunks = [piece for chunk in chunks + ([current] if current else []) for piece in halve(chunk)]
    merged = join_lone(chunks)
    starts, k = [], 0
    for chunk in merged:
        starts.append(k)
        k += len(chunk)
    return starts


def held(chunk):
    return len(chunk) == 1 and chunk[0]["endMs"] - chunk[0]["startMs"] >= HELD


def fits(chunk):
    return len(chunk) <= MAX_WORDS + 1 and chars(chunk) <= MAX_CHARS


def join_lone(chunks):
    """A single word that isn't held joins the next chunk if it fits, else the previous one (unless that is a held word)."""
    out, k = [], 0
    while k < len(chunks):
        chunk = chunks[k]
        lone = len(chunk) == 1 and not held(chunk)
        if lone and k + 1 < len(chunks) and fits(chunk + chunks[k + 1]):
            chunk, k = chunk + chunks[k + 1], k + 1
        elif lone and out and not held(out[-1]) and fits(out[-1] + chunk):
            chunk = out.pop() + chunk
        out.append(chunk)
        k += 1
    return out


def line_cues(indices, words, override):
    """Cues of one line (indices: its words in all words): word index ranges, key and place."""
    line_id = words[indices[0]]["line"]
    breaks = override.get("breaks") or auto_breaks([words[i] for i in indices])
    places = override.get("place")
    cues = []
    for n, start in enumerate(breaks):
        end = breaks[n + 1] if n + 1 < len(breaks) else len(indices)
        place = places[n] if isinstance(places, list) else places
        cues.append({"key": f"{line_id}.{start}", "line": line_id, "first": indices[start], "last": indices[end - 1], "place": place})
    return cues


def show_windows(cues, words):
    """showMs/hideMs of each cue: a little before its first word and after its last, never over the next cue, short gaps closed."""
    for n, cue in enumerate(cues):
        first, last = words[cue["first"]], words[cue["last"]]
        cue["showMs"] = first["startMs"] - LEAD
        if n:
            cue["showMs"] = max(cue["showMs"], words[cues[n - 1]["last"]]["startMs"] + CLEAR)
        cue["hideMs"] = last["endMs"] + TAIL
    for cue, after in zip(cues, cues[1:]):
        cue["hideMs"] = min(cue["hideMs"], after["showMs"])
        if after["showMs"] - cue["hideMs"] < BRIDGE:
            cue["hideMs"] = after["showMs"]
    return cues


def main():
    words = read_json(SRC / "words.json", [])
    overrides = read_json(HERE / "overrides.json", {})
    places = read_json(HERE / "places.json", {})
    lines = {}
    for index, word in enumerate(words):
        lines.setdefault(word["line"], []).append(index)
    cues = [cue for line_id, indices in lines.items() for cue in line_cues(indices, words, overrides.get(line_id, {}))]
    for cue in cues:
        cue["place"] = cue["place"] or places.get(cue["key"], "low")
    cues = show_windows(cues, words)
    (SRC / "cues.json").write_text(json.dumps(cues, ensure_ascii=False, indent=0), encoding="utf-8")
    print(len(cues), "cues ->", SRC / "cues.json")


if __name__ == "__main__":
    main()
