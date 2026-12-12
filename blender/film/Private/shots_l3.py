"""L3: "Stochastic on the throne / Q-E-D". From inside the cage: he breathes on the pane and chalks the box on it. It closes round the professor."""

from . import kit, l3_glass, l3_plan as plan, l3_set
from .clock import seg
from .registry import shot
from .tempo5 import L3, L4


@shot("L3", L3, L4)
def l3(s):
    arena = l3_set.hall(s)
    if not arena:
        l3_set.door()
    l3_set.plate()
    glass = l3_glass.Glass()
    x, y, z = plan.ROOT
    kit.lamp("AREA", ((-0.75, y - 0.1, 0.85), (x, y, 0.25)), (5.0, "#FFCE94", 0.3))
    kit.lamp("AREA", ((0.75, y + 0.35, 0.55), (x, y, 0.25)), (6.5, "#7F9CFF", 0.3))
    kit.lamp("SPOT", ((0.3, -1.4, 7), (0, 0.1, 1.2)), (900, "#FFD9A8", 22))

    def show(t):
        glass.show(t)
        s.bird(t, at=plan.ROOT, yaw=plan.YAW, **plan.pose(t))
        s.cam(plan.LENS, (plan.SIDE, plan.FACE, 0.205), 85, focus=(plan.SIDE, plan.FACE + 0.02, 0.2), fstop=8)
        x_ = seg(t, L3, L4)
        s.air("#20203C", 0.10 - 0.02 * x_)
    return show
