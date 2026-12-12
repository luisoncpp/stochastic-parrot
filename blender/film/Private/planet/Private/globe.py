"""The globe: a ball whose own axes are the Earth's (z the north pole, x where the Greenwich meridian meets the equator)."""

import math

import bpy
from mathutils import Vector

from ... import city, kit, nightside, pictures
from ...build import Build
from ...shaders import Graph, set_value

RADIUS = 60.0
FACING = (30.0, 23.0)              # longitude and latitude in the middle of the picture when the wings are whole
SPREAD = 0.00129                   # planet radii for one metre of D2's streets
MIDDLE = 545.0                     # how far up D2's avenue the middle of the wings is
NIGHT = "#0A1230"


def spot(longitude, latitude, height=0.0):
    """The world's point over a place. height: above the ground, in the globe's units."""
    a, b = math.radians(longitude), math.radians(latitude)
    return Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))) * (RADIUS + height)


def _map(graph, place):
    """Red where people live, green land, blue coast, at a point of the unit ball."""
    x, y, z = place
    u = graph.math("ADD", graph.math("DIVIDE", graph.math("ARCTAN2", y, x), 2 * math.pi), 0.5)
    v = graph.math("ADD", graph.math("DIVIDE", graph.math("ARCSINE", z), math.pi), 0.5)
    node = graph.node("ShaderNodeTexImage", Vector=graph.join(u, v))
    node.image = bpy.data.images.load(pictures.path_of("print", "earth.png"), check_existing=True)
    node.image.colorspace_settings.name = "Non-Color"
    apart = graph.tree.nodes.new("ShaderNodeSeparateColor")
    graph.tree.links.new(node.outputs[0], apart.inputs[0])
    return apart.outputs


def _along(graph, place, way):
    return graph.math("ADD", graph.math("ADD", graph.math("MULTIPLY", place[0], way.x), graph.math("MULTIPLY", place[1], way.y)), graph.math("MULTIPLY", place[2], way.z))


def _lit(graph, place):
    """1 where there is still light: D2's picture laid flat over the side of the globe that faces us. 'dark' is its clock."""
    out = spot(*FACING).normalized()
    east = Vector((0, 0, 1)).cross(out).normalized()
    u = graph.math("ADD", graph.math("DIVIDE", _along(graph, place, east), SPREAD), 720.0)
    v = graph.math("ADD", graph.math("DIVIDE", _along(graph, place, out.cross(east)), SPREAD), MIDDLE)
    node = graph.node("ShaderNodeTexImage", Vector=graph.join(graph.math("DIVIDE", u, 1440.0), graph.math("DIVIDE", v, 1080.0)))
    node.image, node.extension, node.interpolation = city.wings(), "EXTEND", "Cubic"
    far = graph.math("MULTIPLY", graph.math("LESS_THAN", _along(graph, place, out), 0.0), 1.5)
    left = graph.math("SUBTRACT", graph.math("MAXIMUM", node.outputs[0], far), graph.value("dark", 0.0))
    return graph.math("MINIMUM", graph.math("MAXIMUM", graph.math("MULTIPLY", left, 22.0), 0.0), 1.0)


def _lights(graph, ball, where):
    """Single lights, thicker where people live and along coasts, in ragged clusters, with roads between."""
    many, land, coast = where
    ragged = nightside._over(graph, graph.noise(nightside._bent(graph, ball, (26.0, 0.03)), 42.0, 7.0), (0.42, 3.2))
    shore = graph.math("MULTIPLY", graph.math("MULTIPLY", coast, 0.7), nightside._over(graph, graph.noise(ball, 30.0, 5.0), (0.46, 3.5)))
    crowd = graph.math("ADD", graph.math("MULTIPLY", graph.math("MULTIPLY", many, 1.5), graph.math("ADD", graph.math("MULTIPLY", ragged, 0.9), graph.math("MULTIPLY", many, 0.5))), shore)
    crowd = graph.math("ADD", crowd, graph.math("MULTIPLY", graph.math("POWER", ragged, 2.0), 0.035))
    fine = nightside._points(graph, ball, (2100.0, 0.55, crowd))
    bright = graph.math("MULTIPLY", nightside._points(graph, ball, (640.0, 0.3, graph.math("MULTIPLY", crowd, 0.5))), 1.5)
    strand = nightside._edge(graph, nightside._bent(graph, ball, (26.0, 0.03)), (34.0, 0.012))
    strand = graph.math("MULTIPLY", graph.math("MULTIPLY", strand, graph.math("MINIMUM", graph.math("MULTIPLY", many, 2.0), 1.0)), 0.22)
    glow = graph.math("MULTIPLY", graph.math("MINIMUM", crowd, 1.0), 0.11)
    inside = graph.math("MAXIMUM", graph.math("GREATER_THAN", land, 0.5), graph.math("MULTIPLY", coast, 0.4))
    return graph.math("MULTIPLY", inside, graph.math("ADD", graph.math("ADD", fine, bright), graph.math("ADD", strand, glow)))


def _ground(graph, ball, look):
    """Sea, land and cloud as moonlight shows them, gone where the dark has come. look: (the map, where there is still light)."""
    where, lit = look
    cloud = graph.math("MULTIPLY", nightside._over(graph, graph.noise(nightside._bent(graph, ball, (3.0, 0.25)), 5.0, 9.0), (0.55, 2.4)), 0.8)
    land = graph.math("MULTIPLY", where[1], 0.34)
    share = graph.math("MINIMUM", graph.math("ADD", land, cloud), 1.0)
    mix = graph.node("ShaderNodeMix")
    mix.data_type = "RGBA"
    graph.feed(mix.inputs[0], share)
    mix.inputs[6].default_value, mix.inputs[7].default_value = (0.012, 0.035, 0.12, 1), (0.2, 0.23, 0.31, 1)
    dim = graph.node("ShaderNodeMix")
    dim.data_type = "RGBA"
    graph.feed(dim.inputs[0], lit)
    dim.inputs[6].default_value = (0.0009, 0.001, 0.002, 1)
    graph.feed(dim.inputs[7], mix.outputs[2])
    graph.feed(graph.shader.inputs["Base Color"], dim.outputs[2])
    graph.shader.inputs["Specular IOR Level"].default_value = 0.15


def _surface():
    material = kit.mat(NIGHT, rough=0.75, key="planet_night")
    graph = Graph(material)
    ball = graph.tree.nodes.new("ShaderNodeTexCoord").outputs["Object"]
    place = graph.split(ball)
    where, lit = _map(graph, place), _lit(graph, place)
    _ground(graph, ball, (where, lit))
    graph.feed(graph.shader.inputs["Emission Strength"], graph.math("MULTIPLY", graph.math("MULTIPLY", _lights(graph, ball, where), 15.0), lit))
    graph.shader.inputs["Emission Color"].default_value = (*kit.rgb("#FFB866"), 1)
    return material


class Earth:
    def __init__(self, s):
        s.air("#060A1C", 1.0)
        self.skin = _surface()
        self.globe = Build().ball((0, 0, 0), (1, 1, 1), self.skin, sides=384).obj("planet")
        rim = Build().ball((0, 0, 0), (1.02,) * 3, nightside._air(), sides=256).obj("planet_air")
        for thing in (self.globe, rim):
            thing.scale = [RADIUS] * 3
        nightside._stars()

    def dark(self, clock):
        """0 all lit, 1 the wings are whole, 1.7 everything is out."""
        set_value(self.skin, "dark", clock)
