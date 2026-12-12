"""The dais: six rings, each inside the next. Its skirts are long enough to reach the ring below at any moment of the rise."""

from ... import kit
from ...build import Build
from .. import plan

SKIRT, GAP, RIM = 0.2, 0.004, 0.03


def _ring(k):
    radius, inner = plan.RINGS[k][0], plan.RINGS[k + 1][0] + GAP if k < 5 else 0.001
    shape = Build().arc((0, 360), ((inner, radius - GAP), (-SKIRT, 0)), kit.wood("#3A2A24"))
    shape.arc((0, 360), ((radius - RIM, radius - 0.001), (-0.035, 0.003)), kit.brass())
    return shape.obj(f"dais_{k}")


class Dais:
    def __init__(self):
        self._rings = [_ring(k) for k in range(len(plan.RINGS))]

    def rise(self, share):
        for k, ring in enumerate(self._rings):
            ring.location.z = plan.top(k, share)
        return plan.top(len(self._rings) - 1, share)
