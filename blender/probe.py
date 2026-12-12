"""Camera report for the drone take. Run from blender/: python probe.py"""

import numpy as np

import drone_take as take
from song_clock import FPS

WATCHED = (3004, 3034, 3058, 3075, 3086, 3095, 3100, 3105, 3110, 3115, 3120, 3127, 3140, 3150, 3160, 3168, 3190, 3209)


def motion():
    frames = np.arange(take.START, take.END)
    axes = np.array([take.camera_axes(f) for f in frames])
    velocity = np.diff([take.camera_position(f) for f in frames], axis=0) * FPS
    acceleration = np.linalg.norm(np.diff(velocity, axis=0), axis=1) * FPS
    cosine = (np.einsum("nij,nij->n", axes[:-1], axes[1:]) - 1) / 2
    turn = np.degrees(np.arccos(np.clip(cosine, -1, 1))) * FPS
    return {"speed": np.linalg.norm(velocity, axis=1), "acceleration": acceleration,
            "turn": turn, "turn change": np.abs(np.diff(turn)) * FPS}


def describe(frame):
    targets = {"hero": take.hero_position(frame), "panel": take.part_position("panel_2_head", frame),
               "prof": take.part_position("professor_head", frame), "moon": take.MOON_CENTRE}
    places = {}
    for name, point in targets.items():
        x, y, depth = take.project(point, frame)
        if depth > 0 and abs(x) < 1 and abs(y) < 1:
            places[name] = f"({x:.2f},{y:.2f}) {depth:.1f}m {take.first_hit(point, frame) or ''}"
    return f"{frame} cam {np.round(take.camera_position(frame), 1)} {take.lens_mm(frame):.0f}mm gap {take.eye_gap(frame):.2f} {places}"


if __name__ == "__main__":
    for name, values in motion().items():
        print(f"{name}: max {values.max():.1f} at f{take.START + values.argmax()}")
    print("\n".join(describe(f) for f in WATCHED))
    print(take.DRONE_COUNT, "drones; airborne:", {f: int(take.swarm_airborne(f).sum()) for f in (3004, 3085, 3092, 3110, 3127, 3150)})
