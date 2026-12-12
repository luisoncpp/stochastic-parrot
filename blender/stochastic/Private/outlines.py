"""Reads the feather outlines in feathers.svg into edge profiles."""

import os
import re
import xml.etree.ElementTree as ET

import numpy as np

SVG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "feathers.svg")
TOKEN = re.compile(r"[MCLZ]|-?\d+(?:\.\d+)?")
STEPS = 60


def _bezier(points):
    a, b, c, d = points
    t = np.linspace(0, 1, STEPS)[:, None]
    return (1 - t)**3 * a + 3 * (1 - t)**2 * t * b + 3 * (1 - t) * t * t * c + t**3 * d


def _polyline(text):
    tokens, drawn, command, i = TOKEN.findall(text), [], "", 0
    while i < len(tokens):
        if tokens[i] in "MCLZ":
            command, i = tokens[i], i + 1
            continue
        count = 6 if command == "C" else 2
        numbers = np.array([float(v) for v in tokens[i:i + count]]).reshape(-1, 2)
        drawn.extend(_bezier(np.vstack([drawn[-1], numbers])) if command == "C" else numbers)
        i += count
    return np.array([*drawn, drawn[0]])


def _extents(line, y):
    """Leftmost and rightmost crossing of a horizontal line."""
    a, b = line[:-1], line[1:]
    hit = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (a[:, 1] != b[:, 1])
    share = (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1])
    x = a[hit, 0] + share * (b[hit, 0] - a[hit, 0])
    return x.min(), x.max()


def _profile(text):
    line = _polyline(text)
    tip, root = line[:, 1].min(), line[:, 1].max()
    shares = np.clip(np.linspace(0, 1, 101), 0.002, 0.9998)
    edges = np.array([_extents(line, root + (tip - root) * t) for t in shares])
    return edges / (edges[:, 1] - edges[:, 0]).max()


def load():
    """{id: 101 x 2 array of (left, right) edges, scaled so the feather's full width is 1}"""
    paths = ET.parse(SVG).getroot().iter("{http://www.w3.org/2000/svg}path")
    return {path.get("id"): _profile(path.get("d")) for path in paths}
