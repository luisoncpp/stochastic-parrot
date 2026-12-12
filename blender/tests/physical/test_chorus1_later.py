"""Chorus 1, D5-D8: the crown in the hands and on the head, the pages held by the stacks, the beak and the pane, the perch.

blender -b --factory-startup -P tests/physical/test_chorus1_later.py [-- D7]
"""

import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import opening  # noqa: E402
import unittest  # noqa: E402
import world  # noqa: E402
from film.Private import tempo  # noqa: E402


def frame(t):
    return round(t * 24)


def crown():
    return [o for o in world.bird_parts("crown") if "tip" not in o.name]


class D5(opening.Shot, unittest.TestCase):
    name = "D5"
    LANDS = frame(tempo.chorus(35))

    def test_both_hands_hold_the_crown_until_it_is_on(self):
        for f in (1717, 1730, self.LANDS):
            self.at(f)
            hands = [o for o in world.named("hand_") if world.part_of(o, world.root_of(world.named("body_kneel")[0]))]
            for hand in hands:
                self.near([hand], crown(), 0.008)

    def test_the_hands_have_let_go(self):
        self.at(1775)
        self.assertGreater(world.gap(world.named("hand_"), crown()), 0.05)

    def test_the_crown_lands_on_the_head_on_the_beat(self):
        self.at(self.LANDS - 8)
        self.assertGreater(world.gap(crown(), world.bird_parts("skull")), 0.004)
        self.at(self.LANDS + 1)
        self.near(crown(), [o for o in world.meshes() if world.part_of(o, world.bird()) and "head" in o.name.lower()] + world.bird_parts("skull"), 0.02)

    def test_hands_do_not_go_through_his_head(self):
        for f in (1717, 1730, *range(1742, 1772)):
            self.at(f)
            self.assertEqual(world.crossing(world.named("hand_"), world.bird_parts("skull", "beak")), [], f)

    def test_he_stands_on_the_plinth(self):
        self.at(1740)
        self.assertLess(world.drop(opening.foot(), world.named("plinth")), 0.015)

    def test_his_head_dips_under_it(self):
        heights = []
        for f in (self.LANDS - 2, self.LANDS + 5, 1782):
            self.at(f)
            heights.append(world.points(world.bird_parts("beak_upper"))[:, 2].min())
        self.assertLess(heights[1], heights[0] - 0.005)
        self.assertGreater(heights[2], heights[1] + 0.004)


class D6(opening.Shot, unittest.TestCase):
    name = "D6"

    def test_every_page_is_tucked_into_a_stack(self):
        self.at(1860)
        stacks = world.named("stack")
        for page in world.named("page")[::25]:
            mine = [s for s in stacks if world.part_of(page, s) or world.root_of(s) == world.root_of(page)]
            self.assertLess(world.gap([page], mine), 0.004, page.name)

    def test_he_stands_on_the_tallest_stack(self):
        self.at(1860)
        self.assertLess(world.drop(opening.foot(), world.named("stack")), 0.015)

    def test_the_shot_starts_on_a_clip_on_a_page(self):
        self.at(1787)
        x, y, _ = world.on_screen(world.centre(world.named("paperclip")[0])) if not world.named("clip") else (0.5, 0.5, 0)
        seen = {world.first_hit(0.5 + dx, 0.5 + dy) for dx in (-0.2, 0, 0.2) for dy in (-0.2, 0, 0.2)}
        self.assertTrue(any(name.startswith("page") for name in seen), seen)

    def test_he_is_in_the_last_frames(self):
        self.at(1866)
        x, y, _ = world.on_screen(world.centre(world.bird_parts("torso")[0]))
        self.assertTrue(0 < x < 1 and 0 < y < 0.97, (x, y))


class D7(opening.Shot, unittest.TestCase):
    name = "D7"

    def test_the_beak_touches_the_pane_on_sting_and_never_goes_through(self):
        self.at(frame(tempo.BITE))
        self.near(world.bird_parts("beak_upper"), world.named("pane"), 0.012)
        for f in range(frame(tempo.STING), 1949):
            self.at(f)
            self.assertEqual(world.crossing(world.bird_parts("beak", "skull", "crown"), world.named("pane")), [], f)

    def test_the_pane_cracks_on_the_bite(self):
        self.at(frame(tempo.BITE) - 2)
        self.assertEqual(world.named("crack"), [])
        self.at(frame(tempo.BITE))
        self.assertEqual(len(world.named("crack")), 1)

    def test_the_beak_opens(self):
        spans = []
        for f in (1870, 1936):
            self.at(f)
            spans.append(world.points(world.bird_parts("beak_upper"))[:, 2].min() - world.points(world.bird_parts("beak_lower"))[:, 2].min())
        self.assertGreater(spans[1], spans[0] + 0.005)

    def test_no_bare_head_shows_between_the_halves_of_the_open_beak(self):
        """Between the halves one sees the mouth: otherwise the lower half looks like a ball of its own."""
        for f in (1905, 1920, 1932, 1935):
            for pane in (o for o in bpy.data.objects if o.name.startswith(("pane", "crack"))):
                pane.hide_viewport = True  # rays would stop at it
            self.at(f)
            lower = [world.on_screen(spot) for spot in world.points(world.bird_parts("beak_lower"))]
            middle, half = (max(p[0] for p in lower) + min(p[0] for p in lower)) / 2, (max(p[0] for p in lower) - min(p[0] for p in lower)) / 2
            top = max(p[1] for p in lower)
            seen = [world.first_hit(middle + half * u, top + 0.012 * k) for u in (-0.7, -0.45, 0.45, 0.7) for k in range(1, 7)]
            self.assertNotIn("skull", {name.split(".")[0] for name in seen}, (f, seen))


class D8(opening.Shot, unittest.TestCase):
    name = "D8"

    def test_he_stands_on_the_finial_and_the_finial_on_the_roof(self):
        self.at(1970)
        self.near(world.named("claw_", "toe_"), world.named("finial"), 0.02)
        self.near(world.named("finial"), world.named("landing_tower"), 0.02)

    def test_the_eyes_open_only_when_the_voice_is_alone(self):
        def gaze():
            return max(n.outputs[0].default_value for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "VALUE" and n.name.startswith("gaze"))
        self.at(frame(tempo.NOW) - 2)
        self.assertEqual(gaze(), 0.0)
        self.at(2030)
        self.assertGreater(gaze(), 0.95)

    def test_he_stays_in_the_picture(self):
        for f in range(1949, 2039, 3):
            self.at(f)
            x, y, depth = world.on_screen(world.centre(world.bird_parts("torso")[0]))
            self.assertTrue(0.02 < x < 0.98 and 0 < y < 0.98 and depth > 0, (f, x, y))

    def test_the_camera_ends_where_the_eyes_are_eyes(self):
        from film.Private import city, landing
        self.at(2030)
        x, y, z = bpy.context.scene.camera.matrix_world.translation
        self.assertLess(abs(x - city.GAZE[0]) + abs(y - city.GAZE[1]) + abs(z - landing.GROUND - city.GAZE[2]), 0.1)


if __name__ == "__main__":
    opening.run("chorus1")
