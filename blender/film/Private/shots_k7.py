"""Chorus 3: "Keep swearing it's a trick... you never saw the sting". The lens is in his open beak, the caged professor below between its edges. It closes, and the picture goes black as it does."""

import math

import bpy
from mathutils import Matrix, Vector

from . import beak_inside, k57_set, kit, throne
from .build import Build
from .clock import FPS, lin, mix, seg, to_frame
from .registry import shot
from .tempo5 import BITE, K7, K8, STING, beat, count

HEAD = Vector((0.0, -0.05, k57_set.FLOOR + throne.SEAT + 0.42))    # his head's centre: he stands on the throne's seat
PITCH, TIP = 0.12, 0.62             # how far his head leans down; how far under that the lens looks
SPOT = Vector((0.004, -0.1, -0.05))  # the lens, in head space: before the hinge
SHUTS = beat(count(STING) - 1)       # a beat before STING the beak starts to close; on BITE it is shut and the picture black
WIDE = 0.78
BLACK = (to_frame(BITE), to_frame(BITE) + 2)   # the frames with nothing in them


def jaw(t):
    """The one clock of both halves: wide open, then shutting faster and faster from SHUTS to BITE."""
    return WIDE * (1 - lin(t, SHUTS, BITE) ** 1.8)


def light(t):
    """How much of the picture is left: all of it until SHUTS, then down with the beak to nothing on BITE."""
    return (1 - lin(t, SHUTS, BITE)) ** 1.5


def _slit(s):
    """His eye, shut to a line: as a thing before the lens, in the dark."""
    look, n = kit.mat("#F1D487", glow=2.2), 48
    points = [(0.0105 * math.cos(a) * abs(math.cos(a)) ** 0.4, 0.0225 * math.sin(a), 0) for a in (2 * math.pi * k / n for k in range(n))]
    made = Build().poly(points, look).obj("eye_slit")
    made.parent, made.location = s.camera, (0.012, 0.004, -0.14)
    return made


def _hidden(keep):
    """(thing, whether it is hidden) of everything the shot built."""
    return [(o, o.hide_render) for o in bpy.data.objects if o not in keep]


def _light(mouth):
    """The horn takes the room's light from ahead, warm from one side, cold from the other: edges that read, no dark mouth."""
    def at(y, z):
        return mouth.root.matrix_world @ Vector((0, y, z))
    kit.lamp("AREA", (HEAD + Vector((0.5, -0.9, 0.35)), at(-0.2, 0)), (18, "#FFC27A", 0.35))
    kit.lamp("AREA", (HEAD + Vector((-0.6, -0.6, -0.3)), at(-0.2, -0.05)), (12, "#7F9CFF", 0.3))


@shot("K7", K7, K8)
def k7(s):
    place, chief = k57_set.build(s)
    kit.lamp("SPOT", ((0.6, -2.2, 6.5), (0, -3.2, -1.2)), (900, "#FFD9A0", 26))
    dimmer = k57_set.Dimmer(s)
    mouth = beak_inside.Mouth(flesh=False)
    mouth.root.location, mouth.root.rotation_euler = HEAD, (PITCH, 0, 0)
    bpy.context.view_layer.update()
    _light(mouth)
    s.camera.data.clip_start = 0.0006
    slit = _slit(s)
    everything = _hidden((slit, s.camera))
    eye = mouth.root.matrix_world @ SPOT
    way = Matrix.Rotation(PITCH + TIP, 3, "X") @ Vector((0, -1, 0))
    spots = getattr(place, "spots", None)

    def show(t):
        frame, gone = round(t * FPS), round(t * FPS) >= BLACK[0]
        mouth.open(jaw(t))
        for thing, was in everything:
            thing.hide_render = gone or was
        dimmer.level(0.0 if gone else 0.8, 0.0 if gone else 0.8, 0.0 if gone else 1.0)
        if spots:
            spots.show([0.0 if gone else 0.35 * (k % 3 == 0) for k in range(16)])
        chief.look(0.05, 0.37).mood(-0.4, 0.8).speak(0)
        s.scene.view_settings.exposure = math.log2(max(light(t), 1e-4)) if not gone else 0.0
        slit.hide_render = frame < BLACK[1]
        slit.scale.x = mix(0.04, 1.0, seg(t, (BLACK[1] - 0.5) / FPS, K8))
        s.cam(eye + Vector((0, -0.002 * seg(t, K7, BITE), 0)), eye + way, 14, focus=eye + way * 3.6, fstop=9.0, t=t)
    return show
