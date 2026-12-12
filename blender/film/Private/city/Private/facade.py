"""Façade materials. Walls and windows are laid on a grid of bays and floors; towers keep their corners on it, so no window is ever cut.

The object's own space is the city's: z = 0 is the street.
"""

from ... import finish, kit
from . import blackout, sky

BAY, FLOOR, SHOP = 3.0, 3.5, 3.5
# wall colour, pane (share of the bay, share of the floor), share of windows lit, tints of the light
STYLES = {
    "glass": ("#1A2140", (0.9, 0.82), 0.4, ("#7FA6FF", "#FFC884", "#6A80FF")),
    "stone": ("#4A3A44", (0.46, 0.5), 0.36, ("#FFC27A", "#FFD9A0", "#FFB066")),
    "bands": ("#2E2B44", (1.0, 0.46), 0.46, ("#FFC98A", "#8FB4FF", "#FFAE66")),
    "piers": ("#3A2C38", (0.56, 0.8), 0.34, ("#FFB870", "#FFDDB0", "#C0A0FF")),
}


def _inside(graph, value, share):
    """1 in the middle `share` of every unit."""
    return graph.math("LESS_THAN", graph.math("ABSOLUTE", graph.math("SUBTRACT", graph.math("FRACT", value), 0.5)), share / 2)


def _cells(graph):
    """(bays along the face, floors up, which face, height) of the point being shaded."""
    spot = graph.split(graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"])
    normal = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"])
    east = graph.math("GREATER_THAN", graph.math("ABSOLUTE", normal[0]), 0.5)
    along = graph.math("ADD", graph.math("MULTIPLY", spot[1], east), graph.math("MULTIPLY", spot[0], graph.math("SUBTRACT", 1.0, east)))
    plane = graph.math("ADD", graph.math("MULTIPLY", spot[0], east), graph.math("MULTIPLY", spot[1], graph.math("SUBTRACT", 1.0, east)))
    upright = graph.math("LESS_THAN", graph.math("ABSOLUTE", normal[2]), 0.5)
    face = graph.math("ADD", graph.math("ROUND", graph.math("DIVIDE", plane, BAY)), graph.math("MULTIPLY", east, 0.37))
    return graph.math("DIVIDE", along, BAY), graph.math("DIVIDE", spot[2], FLOOR), (face, upright), spot


def _awake(graph, spot):
    """Windows are lit inside a radius round the origin; a beat makes them brighter in floors that take turns."""
    away = graph.math("SQRT", graph.math("ADD", graph.math("POWER", spot[0], 2.0), graph.math("POWER", graph.math("ABSOLUTE", spot[1]), 2.0)))
    lit = graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("DIVIDE", graph.math("SUBTRACT", graph.value("awake", 1e5), away), 60.0), 0.0), 1.0)
    rack = graph.math("SINE", graph.math("ADD", graph.math("MULTIPLY", spot[2], 0.11), graph.math("MULTIPLY", away, 0.02)))
    beat = graph.math("MULTIPLY", graph.value("pulse", 0.0), graph.math("MAXIMUM", rack, 0.0))
    return graph.math("MULTIPLY", lit, graph.math("ADD", 1.0, graph.math("MULTIPLY", beat, 1.4)))


def _window_light(graph, cells, look):
    """How bright, and what colour. look: (pane, share lit, tints)."""
    (along, up, (face, _), spot), (_, share, tints) = cells, look
    column, level = graph.math("FLOOR", along), graph.math("FLOOR", up)
    luck = graph.dice(graph.join(column, level, face))
    office = graph.dice(graph.join(graph.math("FLOOR", graph.math("DIVIDE", column, 5.0)), level, graph.math("ADD", face, 91.0)))
    chance = graph.math("ADD", graph.math("MULTIPLY", luck, 0.55), graph.math("MULTIPLY", office, 0.45))
    lit = graph.math("LESS_THAN", chance, share)
    ceiling = graph.math("ADD", 0.35, graph.math("MULTIPLY", graph.math("FRACT", up), 1.0))
    mood = graph.math("ADD", 0.3, graph.math("MULTIPLY", graph.math("FRACT", graph.math("MULTIPLY", luck, 57.0)), 1.1))
    hue = graph.ramp(graph.math("FRACT", graph.math("MULTIPLY", luck, 131.0)), [(0.0, tints[0]), (0.5, tints[1]), (0.82, tints[2])])
    return graph.math("MULTIPLY", graph.math("MULTIPLY", lit, graph.math("MULTIPLY", ceiling, mood)), _awake(graph, spot)), hue


def _blend(graph, kind, factor, pair):
    node = graph.tree.nodes.new("ShaderNodeMix")
    node.data_type = kind
    graph.feed(node.inputs[0], factor)
    first, second, out = (6, 7, 2) if kind == "RGBA" else (2, 3, 0)
    for socket, value in zip((node.inputs[first], node.inputs[second]), pair):
        graph.feed(socket, (*kit.rgb(value), 1) if isinstance(value, str) else value)
    return node.outputs[out]


def _pane(graph, spot):
    """The middle of the window a point is in, so the dark and the eyes take whole windows."""
    normal = graph.split(graph.tree.nodes.new("ShaderNodeNewGeometry").outputs["Normal"])
    inside = [graph.math("SUBTRACT", axis, graph.math("MULTIPLY", way, 0.5)) for axis, way in zip(spot, normal)]
    return [graph.math("MULTIPLY", graph.math("ADD", graph.math("FLOOR", graph.math("DIVIDE", axis, size)), 0.5), size)
            for axis, size in zip(inside, (BAY, BAY, FLOOR))]


def _shops(graph, cells):
    """1 on a lit shop front, and its colour."""
    along, _, (face, upright), spot = cells
    luck = graph.dice(graph.join(graph.math("FLOOR", graph.math("DIVIDE", along, 3.0)), face, 5.0))
    low = graph.math("MULTIPLY", graph.math("LESS_THAN", spot[2], 3.0), graph.math("GREATER_THAN", spot[2], 0.5))
    front = graph.math("MULTIPLY", graph.math("MULTIPLY", low, upright), graph.math("MULTIPLY", _inside(graph, along, 0.86), graph.math("GREATER_THAN", luck, 0.25)))
    return front, graph.ramp(luck, [(0.0, "#FFC27A"), (0.45, "#FF7A9A"), (0.6, "#FFE2B4"), (0.8, "#7FD8FF"), (0.92, "#B07CE8")])


def material(style):
    """The wall material of a style, cached."""
    wall, pane, share, tints = STYLES[style]
    made, graph = finish.new(wall, f"facade_{style}", rough=0.8)
    if not graph:
        return made
    cells = _cells(graph)
    along, up, (_, upright), spot = cells
    glass = graph.math("MULTIPLY", graph.math("MULTIPLY", _inside(graph, along, pane[0]), _inside(graph, up, pane[1])), upright)
    glass = graph.math("MULTIPLY", glass, graph.math("GREATER_THAN", spot[2], SHOP))
    level, hue = _window_light(graph, cells, (pane, share, tints))
    front, sign = _shops(graph, cells)
    grime = graph.math("ADD", 0.55, graph.math("MULTIPLY", graph.noise(graph.join(*spot), 0.07, 4.0), 0.8))
    tone = _blend(graph, "RGBA", grime, ("#0A0B16", wall))
    graph.tree.links.new(_blend(graph, "RGBA", glass, (tone, "#0B1026")), graph.shader.inputs["Base Color"])
    graph.tree.links.new(_blend(graph, "FLOAT", glass, (0.85, 0.12)), graph.shader.inputs["Roughness"])
    glow = graph.math("MULTIPLY", graph.math("POWER", 2.718, graph.math("DIVIDE", spot[2], -16.0)), graph.math("MULTIPLY", upright, 0.22))
    light = graph.math("ADD", graph.math("MULTIPLY", glass, graph.math("MULTIPLY", level, 1.35)), graph.math("MULTIPLY", front, 3.0))
    window = _pane(graph, spot)
    roof = graph.math("MULTIPLY", _inside(graph, graph.math("DIVIDE", spot[0], 2.0), 0.5), _inside(graph, graph.math("DIVIDE", spot[1], 3.0), 0.5))
    roof = graph.math("MULTIPLY", roof, graph.math("SUBTRACT", 1.0, upright))
    look = graph.math("MULTIPLY", blackout.eyes(graph, window), graph.math("MAXIMUM", graph.math("MAXIMUM", glass, roof), 0.07))
    level = graph.math("MULTIPLY", graph.math("ADD", light, glow), blackout.lit(graph, window[0], window[1]))
    graph.tree.links.new(graph.math("ADD", level, graph.math("MULTIPLY", look, 3.2)), graph.shader.inputs["Emission Strength"])
    tint = _blend(graph, "RGBA", look, (_blend(graph, "RGBA", glass, ("#FFA45E", hue)), "#FFB84A"))
    graph.tree.links.new(_blend(graph, "RGBA", front, (tint, sign)), graph.shader.inputs["Emission Color"])
    sky.hazed(made)
    return made


def set_clock(made, t, how):
    """how: (awake, pulse)."""
    for name, value in (("clock", t), ("awake", how[0]), ("pulse", how[1])):
        node = made.node_tree.nodes.get(name)
        if node:
            node.outputs[0].default_value = value
