"""The cage's numbers, in its own space: floor z = 0, door toward -Y. No bpy."""

import math

RADIUS, HEIGHT, SPRING = 1.2, 3.4, 2.38        # SPRING: where the dome starts
BAR, RING = 0.018, 0.026                       # radii of a bar and of a ring
COUNT, GAP = 32, 2                             # places for bars round the circle; GAP places from the door's middle stand its posts
BELT, LINTEL = 0.95, 1.885                     # heights of the rings the door interrupts
BASE = ((1.1, 1.25), (0.0, 0.07))              # the bottom ring: radii, heights
HANG = (0.0, 0.0, 3.7)                         # where the top ring hangs from its hook

_STEP = 2 * math.pi / COUNT
POST_ANGLE = GAP * _STEP                       # of a door's post, from -Y
POST = (RADIUS * math.sin(POST_ANGLE), -RADIUS * math.cos(POST_ANGLE))   # the right one; the left one has -x

PIN = (-POST[0] + 0.052, POST[1] - 0.042)      # the hinges' axis
WIDE, LOW, TOP, STILE = 0.82, 0.15, 1.838, 0.016    # the door: between stiles' middles, rails' middles, radius. LOW clears the posts' foot collars (z 0.06-0.128)
FIRST = 0.022                                  # from the axis to the first stile's middle
HINGES = (0.32, 0.97, 1.62)
PLY = 0.008                                    # the pane's thickness
PANE = (FIRST + WIDE / 2, 0.0, (LOW + TOP) / 2)  # its middle, from the hinge's axis

LOCK = (FIRST + WIDE - 0.11, -0.05)            # the padlock's middle, from the hinge's axis
BODY = (0.09, 0.038, 0.082)                    # its width, depth, height
SOLE = 1.82                                    # z of its body's underside
BAIL, LEG, RISE, SWING = 0.007, 0.027, 0.046, 1.75   # shackle: radius, legs' half distance, how far it lifts, how far it turns
STAPLE = SOLE + BODY[2] + 0.014                # z of the staple's eye, which the short leg goes through


def angle(place):
    """Of a place for a bar, from +X. Place 0 is the middle of the door, places run counterclockwise seen from above."""
    return -math.pi / 2 + place * _STEP


def round_at(radius, around, z):
    return (radius * math.cos(around), radius * math.sin(around), z)


def places():
    """Places of the bars that reach the floor: 0 is the door's right post, the last its left one."""
    return range(GAP, COUNT - GAP + 1)


def dome(around, z0=SPRING):
    """Points of a bar's bent part, up to the crown."""
    return [round_at(RADIUS * max(math.cos(k * math.pi / 32), 0.03), around, z0 + (HEIGHT - z0) * math.sin(k * math.pi / 32)) for k in range(0, 17)]
