"""Writes what Blender and Remotion must agree on, for Remotion: python export_drawing.py. Needs no Blender."""

import importlib.util
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = os.path.join(HERE, "film", "Private")
SOURCES = os.path.join(HERE, "..", "video", "src")
TARGETS = {"drawing": os.path.join(SOURCES, "board", "drawing.json"), "scribble": os.path.join(SOURCES, "board", "scribble.json"),
           "lights": os.path.join(SOURCES, "light", "lights.json")}


def load(name):
    """A module of film/Private without the rest of the film, which needs bpy."""
    package = types.ModuleType("drawing_only")
    package.__path__ = [PRIVATE]
    sys.modules["drawing_only"] = package
    for part in ("clock", name):
        spec = importlib.util.spec_from_file_location(f"drawing_only.{part}", os.path.join(PRIVATE, f"{part}.py"))
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
    return sys.modules[f"drawing_only.{name}"]


if __name__ == "__main__":
    for name, target in TARGETS.items():
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as out:
            json.dump(load(name).export(), out)
        print("wrote", os.path.normpath(target))
