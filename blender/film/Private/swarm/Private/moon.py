"""The moon: a lit ball with seas, so far away that it doesn't move."""

import numpy as np

from ... import finish
from ...build import Build
from . import paths

FAR = 3000.0


class Moon:
    def __init__(self):
        radius = FAR * np.tan(paths.HALF_ANGLE)
        made, graph = finish.new("#FFF0CC", "moon", glow=1.0)
        self.face = made
        if graph:
            spot = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
            seas = graph.noise(spot, 2.6 / radius, 6.0)
            pits = graph.noise(spot, 14.0 / radius, 5.0)
            tone = graph.math("ADD", graph.math("MULTIPLY", graph.math("SUBTRACT", seas, 0.5), 2.3), graph.math("MULTIPLY", graph.math("SUBTRACT", pits, 0.5), 0.7))
            level = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("ADD", 0.95, tone), 0.5), 1.3)
            graph.tree.links.new(graph.math("MULTIPLY", level, graph.value("shine", 1.0)), graph.shader.inputs["Emission Strength"])
        self.thing = Build().ball((0, 0, 0), (radius,) * 3, made, sides=128).obj("moon")

    def show(self, eye, shine=1.0):
        """eye: the lens. It is always the same way off."""
        self.thing.location = np.asarray(eye, float) + paths.AXIS * FAR
        self.face.node_tree.nodes["shine"].outputs[0].default_value = shine
