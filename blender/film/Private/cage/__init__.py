"""The golden cage a man stands in: A3's, 1.2 m in radius. Its own space: floor z = 0, door toward -Y."""

from mathutils import Matrix, Vector

from .. import kit
from .Private import door, frame, glass, lock, plan

RADIUS, HEIGHT = plan.RADIUS, plan.HEIGHT


class Cage:
    """.root is an empty, everything hangs on it. .door pivots on its hinges: .swing(angle), negative opens it outward."""

    def __init__(self, spot, yaw=0.0):
        self.root = kit.add(None)
        self.root.name, self._spot = "cage", Vector(spot)
        self.root.location, self.root.rotation_euler = self._spot, (0, 0, yaw)
        self.door, self.glass, hinges = door.build()
        for thing in (*frame.build(), hinges, lock.staple(), self.door):
            thing.parent = self.root
        self.glass.parent = self.door
        self._lock = lock.Lock(self.door)
        self.bars = len(plan.places())

    def _place(self):
        return Matrix.Translation(self.root.location) @ self.root.rotation_euler.to_matrix().to_4x4()

    def _in_door(self):
        return self._place() @ Matrix.Translation(self.door.location) @ self.door.rotation_euler.to_matrix().to_4x4()

    def fall(self, z):
        """Lifts the whole cage: its foot is z metres over its spot."""
        self.root.location = self._spot + Vector((0, 0, z))
        return self

    def swing(self, angle):
        self.door.rotation_euler = (0, 0, angle)
        return self

    def shackle(self, share):
        """0 open and swung out, 0.7 swung home, 1 down and shut."""
        self._lock.shut(share)
        return self

    @property
    def claw_at(self):
        """World point on the shackle's bow a claw presses, wherever the shackle is now."""
        return self._in_door() @ self._lock.press()

    @property
    def lock_at(self):
        """World point in the middle of the lock's body."""
        return self._in_door() @ Vector((*plan.LOCK, plan.SOLE + plan.BODY[2] / 2))

    @property
    def hang(self):
        """World point of the top ring's highest place."""
        return self._place() @ Vector(plan.HANG)

    @property
    def pane(self):
        """(world middle, width, height, world normal pointing out of the cage) of the glass; its thickness is plan.PLY."""
        place, (wide, tall) = self._in_door(), door.size()
        return place @ Vector(plan.PANE), wide, tall, place.to_3x3() @ Vector((0, -1, 0))

    def on_pane(self, across, up, off=0.0):
        """World point of the glass. across and up: -1 to 1, as seen from outside (+across is to the right). off: metres out of it."""
        middle, wide, tall, normal = self.pane
        right = Vector((-normal.y, normal.x, 0))
        return middle + right * across * wide / 2 + Vector((0, 0, up * tall / 2)) + normal * off

    def mirror(self):
        """Makes the pane reflect what is before it (a planar probe). Only where a shot needs it: it renders the scene twice."""
        probe = glass.probe(door.size())
        probe.parent, probe.location = self.door, plan.PANE
        return probe

    def bar(self, k):
        """(foot, top) of a bar that reaches the floor: 0 is the door's right post seen from outside, they run counterclockwise."""
        place, around = self._place(), plan.angle(plan.places()[k % self.bars])
        return place @ Vector(plan.round_at(RADIUS, around, plan.BASE[1][1])), place @ Vector(plan.round_at(RADIUS, around, plan.SPRING))
