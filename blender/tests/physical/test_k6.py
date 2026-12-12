"""K6: the word's layout, the last ream lands on SAID, no tower through another, the lens keeps 3 m off every tower."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from opening import MAKER, frames_of, run  # noqa: E402
import film  # noqa: E402
import world  # noqa: E402
from film.Private import k6, tempo5  # noqa: E402
from film.Private.shots_k6 import UP  # noqa: E402

plan = k6.plan


class Layout(unittest.TestCase):
    def test_letters(self):
        ink = {code: plan.letter(code).mean() for code in "PARROT"}
        for code, share in ink.items():
            self.assertTrue(0.25 < share < 0.8, (code, share))
        r, p, o, t = (plan.letter(code) for code in "RPOT")
        self.assertFalse(o[36, 5] or p[52, 4] or p[5, 8] or t[20, 1], "the holes")
        self.assertTrue(o[36, 0] and p[5, 0] and r[2, 9] and t[70, 0] and t[20, 5], "the strokes")

    def test_no_tower_through_another(self):
        near, _ = plan.blank()
        ink = np.vstack([plan.cells(k) for k in range(6)] + [plan.cells(*row) for row in plan.lines()])
        spots = np.vstack([ink[np.hypot(*(ink - (0, 200)).T) < 900], near[np.hypot(*(near - (0, 200)).T) < 900]])
        for k in range(0, len(spots), 7):
            off = np.abs(spots - spots[k]).max(axis=1)
            off[k] = 99
            self.assertGreater(off.min(), plan.WALL, spots[k])
        self.assertGreater(np.hypot(*(spots - plan.LAST).T).min(), np.hypot(*plan.LAST_SIZE) / 2 + 3)


class Built(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _, show = film.open_shot("K6", MAKER)

        def at(frame):
            show(frame)
            bpy.context.view_layer.update()
        cls.at = staticmethod(at)

    def gap(self):
        ream, tower = (world.points(world.named(name)) for name in ("last_ream", "last_tower"))
        return ream[:, 2].min() - tower[:, 2].max()

    def test_ream_lands_on_said(self):
        frame = round(tempo5.SAID * 24)
        self.at(frame - 2)
        self.assertGreater(self.gap(), 2.0)
        self.at(frame + 1)
        self.assertTrue(-0.05 <= self.gap() < 0.5, self.gap())

    def test_clip_shuts_on_the_ream(self):
        face = plan.LAST[1] - plan.LAST_SIZE[1] / 2
        frame = round(tempo5.SAID * 24)
        self.at(frame - 1)
        self.assertLess(world.points(world.named("last_clip"))[:, 1].min(), face - 4)
        self.at(frame + 12)
        clip = world.points([o for o in world.named("last_clip") if "bend" not in o.name])
        self.assertTrue(face - 2 < clip[:, 1].min() and clip[:, 1].max() < face, (clip[:, 1].min(), face))

    def test_lens_keeps_off(self):
        towers = np.vstack([plan.cells(k) for k in range(6)])
        for frame in frames_of("K6"):
            self.at(frame)
            eye = bpy.context.scene.camera.matrix_world.translation
            for number, at in enumerate(UP):
                spots = np.column_stack([plan.cells(number), np.zeros(int(plan.letter(plan.WORD[number]).sum()))])
                side = np.maximum(np.abs(spots[:, :2] - eye[:2]) - plan.WALL / 2, 0)
                high = max(eye[2] - plan.TALL[1] - 1.5, 0)
                self.assertGreater(np.sqrt((side ** 2).sum(axis=1) + high ** 2).min(), 3.0, frame)
        self.assertGreater(np.abs(towers[:, 0]).min(), 13)


run(__file__)
