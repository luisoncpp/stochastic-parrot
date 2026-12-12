"""Plans the film's clips from the shot registry. Run it inside Blender, because the registry comes from the film module.

blender -b --factory-startup -P blender/plan_clips.py -- <film root> [target frames]
Writes <film root>/plan.json. Refuses to overwrite it: delete it to re-plan, and re-render what changes.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True

import film  # noqa: E402
from clips import DEFAULT_TARGET, check_tiling, group  # noqa: E402


def shots_in_order():
    found = [(first, end, name) for name, (first, end, _) in film.SHOTS.items()]
    return sorted(found)


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    root = os.path.abspath(args[0])
    target = int(args[1]) if len(args) > 1 else DEFAULT_TARGET
    path = os.path.join(root, "plan.json")
    if os.path.exists(path):
        raise SystemExit(f"plan exists, delete it to re-plan: {path}")
    found = shots_in_order()
    plan = {"fps": film.FPS, "total": check_tiling(found), "target": target, "clips": group(found, target)}
    os.makedirs(root, exist_ok=True)
    with open(path, "w", encoding="utf-8") as sink:
        json.dump(plan, sink, indent=2)
    print("planned", len(plan["clips"]), "clips over", plan["total"], "frames:", path, flush=True)


main()
