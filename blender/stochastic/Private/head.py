"""Head: a round skull that turns on the neck, its feathers, brows, crest and slit eyes. Built in head space."""

from dataclasses import replace

import numpy as np

from . import vec
from .parts import Ball, Feather, both_sides

RADII = np.array([0.212, 0.22, 0.212])


def toward(azimuth, elevation):
    return np.array([np.sin(azimuth) * np.cos(elevation), -np.cos(azimuth) * np.cos(elevation), np.sin(elevation)])


DOWN = np.array([0.0, 0.25, -0.97])
EYE = toward(np.radians(43), np.radians(12))


def skin(alpha, phi):
    """Point on the skull. alpha is measured from the beak axis, phi round it, 0 at the crown."""
    ring = np.sin(alpha)
    return RADII * np.array([ring * np.sin(phi), -np.cos(alpha), ring * np.cos(phi)])


def _eye_gap(point):
    """Angle from the nearest eye."""
    return np.arccos(np.clip(vec.unit(point * [np.sign(point[0]) or 1, 1, 1]) @ EYE, -1, 1))


def _clear_of_eyes(alpha, phi):
    """Neither the root nor the middle of the feather may lie on an eye. The lores and the beak's root are bare."""
    above, below = np.cos(phi) > -0.2 and abs(np.sin(phi)) > 0.75, np.cos(phi) < 0
    if alpha < (0.64 if above else 0.53 if below else 0):
        return False
    return min(_eye_gap(skin(alpha, phi)), _eye_gap(skin(alpha + 0.2, phi))) >= 0.25


def _tone(point, alpha):
    if _eye_gap(point) < 0.5 and point[2] > -0.05:
        return "mask"
    return "cheek" if alpha < 1.25 and point[2] < -0.02 else "head"


def _contour(alpha, phi):
    point = skin(alpha, phi)
    back = vec.unit(skin(alpha + 0.02, phi) - skin(alpha - 0.02, phi))
    out = vec.unit(point / RADII**2)
    back = vec.unit(back + np.interp(alpha, [1.0, 1.9], [0, 2.6]) * (DOWN - out * (DOWN @ out)))  # towards the nape
    length = np.interp(alpha, [0.4, 1.2, 1.8, 2.6], [0.05, 0.085, 0.13, 0.17]) * (1 + vec.wobble(point, 0.09))
    return Feather("contour", _tone(point, alpha), point - out * 0.004, vec.unit(back + out * 0.22), out, length,
                   length * 0.7, curl=-length / np.interp(alpha, [1.2, 2.2], [0.21, 0.42]), arch=0.2)


def _plumage():
    made, alpha, row = [], 0.42, 0
    while alpha < 2.9:
        spacing = np.interp(alpha, [0.4, 1.2], [0.026, 0.04])
        count = max(int(2 * np.pi * np.sin(alpha) * 0.2 / spacing), 6)
        angles = 2 * np.pi * (np.arange(count) + row % 2 / 2) / count
        made += [_contour(alpha, phi) for phi in angles if _clear_of_eyes(alpha, phi)]
        alpha, row = alpha + np.interp(alpha, [0.4, 1.2], [0.1, 0.15]), row + 1
    return made


def _brow(i, menace):
    """Long feathers over the eye: they carry the expression. 1 hoods the eye and sweeps up and back, 0 lies flat, clear of it."""
    azimuth, elevation = np.radians(20 + 13 * i), np.radians(25 + 4 * i + 11 * (1 - menace))
    rise = vec.mix(-0.06, 0.36, menace)
    out = toward(azimuth, elevation)
    along = vec.unit(vec.unit(toward(azimuth + 0.5, elevation + 0.12) - out) + out * rise)
    return Feather("contour", "mask", out * RADII * 1.005, along, out, 0.105 + 0.014 * i, 0.06, curl=-0.2, arch=0.3)


def _crest(lift):
    made, angle, curl = [], np.interp(lift, [-1, 0, 1], [0.12, -0.1, 1.25]), np.interp(lift, [-1, 0], [-1.6, 0.45])
    for spread, length, tone in ((-1, 0.4, "crest"), (1, 0.4, "crest"), (0, 0.5, "crest_mid")):
        pitch = angle + (0.12 if spread == 0 else 0)
        along = vec.unit([0.22 * spread, np.cos(pitch), np.sin(pitch)])
        up = np.array([0.35 * spread, -np.sin(pitch), np.cos(pitch)])
        root = np.array([0.03 * spread, -0.02, 0.188])
        made.append(Feather("crest", tone, root, along, up, length, 0.085, curl=float(curl), arch=0.35))
    return made


def _eye(side, opening):
    out = EYE * [side, 1, 1]
    across = vec.unit(vec.cross([0, 0, 1], out))
    axes = np.column_stack([across, out, vec.cross(out, across)])
    lid = Ball(f"lid_{side}", "lid", out * RADII * 0.95, axes * [0.06, 0.013, 0.088])
    lens = Ball(f"eye_{side}", "eye", out * RADII * 0.965, axes * [0.036 * opening, 0.022, 0.07])
    return [lid, lens]


class Head:
    def __init__(self, pose, body):
        self._pose = pose
        offset = vec.mix([0, -0.12, 0.09], [0, -0.05, 0.1], pose.posture)
        self.centre = body.station(1.0)[0] + offset
        self.turn = vec.turn([0, 0, 1], pose.head_yaw) @ vec.turn([0, 1, 0], pose.head_tilt)
        self.turn = self.turn @ vec.turn([1, 0, 0], pose.head_pitch)

    def place(self, local):
        """From head space (centre at the origin, unturned) to the world."""
        return self.centre + np.asarray(local, float) @ self.turn.T

    def feathers(self):
        local = _plumage() + both_sides([_brow(i, self._pose.brow) for i in range(5)]) + _crest(self._pose.crest)
        return [replace(f, root=self.place(f.root), along=self.turn @ f.along, up=self.turn @ f.up) for f in local]

    def solids(self):
        opening = 0.03 + 0.97 * self._pose.eye
        local = [Ball("skull", "skin", np.zeros(3), np.diag(RADII * 0.97)), *_eye(1, opening), *_eye(-1, opening)]
        return [replace(ball, centre=self.place(ball.centre), axes=self.turn @ ball.axes) for ball in local]
