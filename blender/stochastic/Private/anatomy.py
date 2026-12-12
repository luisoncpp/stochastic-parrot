"""Assembles the whole bird for a pose."""

from . import beak, medal, tail, wear
from .body import Body
from .head import Head
from .legs import Leg
from .parts import both_sides
from .wing import Wing


def chalk_tip(pose):
    """Where the chalk's writing end is, in the bird's own space."""
    return wear.chalk_tip(Leg(pose, Body(pose), may_lift=True), pose.chalk)


def grasp(pose):
    """Where the lifted claw holds a thing, and the way a stick in it points, in the bird's own space."""
    return Leg(pose, Body(pose), may_lift=True).held()


def pinch(pose):
    """The middle of what the lifted claw's four tips close on, in the bird's own space. They close at a grip of 0.8."""
    return Leg(pose, Body(pose), may_lift=True).tips().mean(axis=0)


def ribbon_spot(pose, share=medal.HELD):
    """A point of the ribbon's left half and the way its face looks, in the bird's own space. By default, where a hand holds it."""
    body = Body(pose)
    return medal.spot(body, Head(pose, body), (pose.medal_lift, share))


def assemble(pose):
    """({group: feathers}, solids)"""
    body = Body(pose)
    head, wing = Head(pose, body), Wing(pose, body)
    left, right = Leg(pose, body, may_lift=True), Leg(pose, body, may_lift=False)
    feathers = {
        "body": body.feathers(), "head": head.feathers(), "tail": tail.feathers(body, pose),
        "wings": both_sides(wing.feathers()), "scapulars": both_sides(body.scapulars()),
        "trousers": [*left.feathers(), *(f.mirrored() for f in right.feathers())],
    }
    solids = body.solids() + head.solids() + beak.solids(head, pose)
    solids += both_sides(wing.solids()) + left.solids() + [part.mirrored() for part in right.solids()]
    return feathers, solids + wear.solids(pose, wear.Wearer(body, head, left))
