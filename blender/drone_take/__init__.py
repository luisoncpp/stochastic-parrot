"""Blocking of the drone take (STORYBOARD G3-G4). The only way any code reads its paths: pure functions of a frame."""

import numpy as np

from .Private import beats, camera, city, lids, pads, people, swarm

START, END = beats.START, beats.END
BEATS = {name: value for name, value in vars(beats).items() if name.isupper()}
BOXES = city.BOXES
PARTS = people.PARTS
PANEL_HEADS = [f"panel_{i}_head" for i in range(len(people.PANEL_SEATS))]
DRONE_COUNT = swarm.COUNT
DRONE_SIZE = pads.DRONE_SIZE
# name: (slice of swarm_positions, bank in degrees per frame). Same drone in both; only the lids bank.
SWARMS = {
    "lids": (slice(0, swarm.LID_COUNT), lids.bank.at),
    "city": (slice(swarm.LID_COUNT, None), lambda frame: 0.0),
}
SWARM_HEADING = camera.MOON_HEADING - 90.0
SENSOR_WIDTH_MM = camera.SENSOR_WIDTH_MM
MOON_AXIS, MOON_HALF_ANGLE, MOON_DISTANCE = camera.MOON_AXIS, lids.MOON_HALF_ANGLE, 1500.0
MOON_CENTRE = camera.camera_position(END) + MOON_AXIS * MOON_DISTANCE

camera_position = camera.camera_position
camera_axes = camera.camera_axes
lens_mm = camera.lens_mm
hero_position = camera.hero_position
swarm_positions = swarm.positions
swarm_airborne = swarm.airborne


def part_position(part, frame):
    return people.part_position(part, frame, camera.hero_position(frame))


def eye_gap(frame):
    """Half-width of the moon's visible slit, in moon radii (0 or less = shut)."""
    return lids.gap.at(frame) - lids.DRONE_REACH


def project(point, frame):
    """Frame coordinates: x, y in -1..1 (right, up) and depth in metres."""
    local = camera_axes(frame).T @ (np.asarray(point, float) - camera_position(frame))
    depth = -local[2]
    half_width = SENSOR_WIDTH_MM / 2 / lens_mm(frame)
    return local[0] / depth / half_width, local[1] / depth / (half_width * 9 / 16), depth


def drone_pixels(frame, width=1280):
    """Width in pixels of every swarm drone in frame. Ignores what hides it."""
    local = (swarm.positions(frame) - camera_position(frame)) @ camera_axes(frame)
    depth = -local[:, 2]
    half_width = SENSOR_WIDTH_MM / 2 / lens_mm(frame)
    ahead = np.maximum(depth, 0.01)
    x, y = local[:, 0] / ahead / half_width, local[:, 1] / ahead / (half_width * 9 / 16)
    in_frame = (depth > 0) & (np.abs(x) < 1) & (np.abs(y) < 1)
    return DRONE_SIZE / depth[in_frame] / half_width * width / 2


def roofs_launched(frame):
    """(roofs in frame, how many of those have had a drone lift off)."""
    homes = swarm.positions(START)
    up = swarm.airborne(frame)
    shown = launched = 0
    for name, low, high, _ in BOXES:
        x, y, depth = project(((low[0] + high[0]) / 2, (low[1] + high[1]) / 2, high[2]), frame)
        if not name.startswith("block") or depth < 0 or abs(x) > 1 or abs(y) > 1:
            continue
        on_roof = np.all((homes[:, :2] >= low[:2]) & (homes[:, :2] <= high[:2]), axis=1)
        shown, launched = shown + 1, launched + bool(up[on_roof].any())
    return shown, launched


def drones_over_open_moon(frame):
    """How many drones the camera sees against the part of the moon the lids leave open."""
    return swarm.over_open_moon(frame)


def first_hit(point, frame):
    """Name of the set box between the lens and the point, or None when the point is seen."""
    origin = camera_position(frame)
    ray = np.asarray(point, float) - origin
    with np.errstate(divide="ignore", invalid="ignore"):
        for name, low, high, _ in BOXES:
            a, b = (low - origin) / ray, (high - origin) / ray
            enter, leave = np.minimum(a, b).max(), np.maximum(a, b).min()
            if enter <= leave and leave > 0 and enter < 0.999:
                return name
    return None
