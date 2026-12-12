"""The neon city at night. Public interface: City, built to be seen from a tower, from the air and from the street.

Its streets are at z = `ground`. One avenue runs along x = 0 toward +Y from the origin's block, which is left clear.
"""

from .Private import blackout, chessmen, facade, sky, streets, towers

__all__ = ["City", "Chessmen", "BLOCK", "STREET", "GAZE", "wings"]

Chessmen = chessmen.Chessmen
wings = blackout.picture     # D2's outline, as times the dark gets there: H2 draws it over the planet
BLOCK, STREET, GAZE = towers.BLOCK, towers.STREET, blackout.GAZE


class City:
    def __init__(self, stage, ground=0.0, seed=7):
        sky.build(stage)
        walls, self.fronts = towers.build(ground, seed)  # fronts: (low x, y, width, height) of the faces toward the university
        self._materials = [*walls, *streets.build(ground)]
        self._dark = blackout.clocked()

    def show(self, t, **how):
        """Pure in t. how: awake (metres from the origin whose windows are lit), pulse (0 to 1, how bright a beat makes them), dark (the
        blackout's clock: 0 none, 1 the wings are whole, 1.7 everything is out), gaze (0 to 1, how far the eyes in the windows have opened).
        """
        for material in self._materials:
            facade.set_clock(material, t, (how.get("awake", 1e5), how.get("pulse", 0.0)))
        for node in self._clocks():
            node.outputs[0].default_value = how.get(node.name.split(".")[0], 0.0)

    def _clocks(self):
        """The nodes that hold the blackout's clock and the eyes'."""
        return [n for m in self._dark for n in m.node_tree.nodes if n.type == "VALUE" and n.name.startswith(("dark", "gaze"))]
