"""The ground: asphalt with lane marks, pavements, lamp light, and traffic that moves with the clock."""

from ... import finish
from ...build import Build
from . import blackout, sky, towers

SIZE = 2600.0


def _road(graph, across, along):
    """Light of one street that runs along `along`. Returns (on the road, emission, colour)."""
    pitch = towers.BLOCK + towers.STREET
    off = graph.math("SUBTRACT", graph.math("FLOORED_MODULO", graph.math("ADD", across, pitch / 2), pitch), pitch / 2)
    side, dist = graph.math("SIGN", off), graph.math("ABSOLUTE", off)
    on = graph.math("LESS_THAN", dist, towers.STREET / 2 - 3.0)
    lane = graph.math("FLOOR", graph.math("DIVIDE", dist, 3.0))
    moved = graph.math("ADD", graph.math("MULTIPLY", along, side), graph.math("MULTIPLY", graph.math("ADD", 9.0, graph.math("MULTIPLY", lane, 3.0)), graph.value("clock", 0.0)))
    slot = graph.math("DIVIDE", moved, 13.0)
    street = graph.math("ROUND", graph.math("DIVIDE", across, pitch))
    here = graph.math("GREATER_THAN", graph.dice(graph.join(graph.math("FLOOR", slot), graph.math("ADD", lane, graph.math("MULTIPLY", side, 7.0)), street)), 0.42)
    long = graph.math("LESS_THAN", graph.math("FRACT", slot), 0.09)
    wide = graph.math("LESS_THAN", graph.math("ABSOLUTE", graph.math("SUBTRACT", graph.math("FRACT", graph.math("DIVIDE", dist, 3.0)), 0.5)), 0.3)
    car = graph.math("MULTIPLY", graph.math("MULTIPLY", on, here), graph.math("MULTIPLY", long, wide))
    post = graph.math("SUBTRACT", graph.math("FLOORED_MODULO", along, 24.0), 12.0)
    kerb = graph.math("SUBTRACT", dist, towers.STREET / 2 - 3.0)
    reach = graph.math("SQRT", graph.math("ADD", graph.math("POWER", graph.math("ABSOLUTE", post), 2.0), graph.math("POWER", graph.math("ABSOLUTE", kerb), 2.0)))
    pool = graph.math("DIVIDE", 0.5, graph.math("ADD", 1.0, graph.math("POWER", graph.math("DIVIDE", reach, 3.5), 3.0)))
    return on, graph.math("ADD", graph.math("MULTIPLY", car, 7.0), pool), graph.math("MULTIPLY", car, graph.math("GREATER_THAN", side, 0.0))


def _material():
    made, graph = finish.new("#15161F", "city_ground", rough=0.35)
    if not graph:
        return made
    spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    roads = (_road(graph, spot[0], spot[1]), _road(graph, spot[1], spot[0]))
    on = graph.math("MAXIMUM", roads[0][0], roads[1][0])
    tone = graph.math("ADD", graph.math("MULTIPLY", on, 0.012), graph.math("MULTIPLY", graph.noise(graph.join(*spot), 0.4), 0.03))
    graph.tree.links.new(graph.join(tone, tone, graph.math("MULTIPLY", tone, 1.3)), graph.shader.inputs["Base Color"])
    light = graph.math("MULTIPLY", graph.math("MAXIMUM", roads[0][1], roads[1][1]), blackout.lit(graph, spot[0], spot[1]))
    graph.tree.links.new(light, graph.shader.inputs["Emission Strength"])
    red = graph.math("MAXIMUM", roads[0][2], roads[1][2])
    graph.tree.links.new(graph.ramp(red, [(0.0, "#FFD9A6"), (0.5, "#FF3848")]), graph.shader.inputs["Emission Color"])
    return sky.hazed(made)


def build(ground):
    """Returns the materials with a clock."""
    made = _material()
    half = SIZE / 2
    Build().poly([(-half, -half, 0), (half, -half, 0), (half, half, 0), (-half, half, 0)], made).obj("city_ground", (0, 0, ground))
    return [made]
