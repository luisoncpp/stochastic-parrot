"""The institute's front at night, for the drone take: the Chief's study behind a balcony, the panel's room three floors up, the roof.

Its face is y = 0, the rooms are toward +Y, the study's floor is z = 0, the street is z = GROUND.
"""

from .Private import balcony, front, meeting_room, study

__all__ = ["GROUND", "SEAT", "PARAPET", "ROOF", "PANEL", "Study", "build"]

GROUND, ROOF = front.GROUND, front.ROOF
PARAPET = balcony.TOP        # (x, y, z) of the spot on the balcony's parapet where a drone can stand
PANEL = meeting_room.FLOOR   # the floor of the panel's room
Study, SEAT = study.Study, study.SEAT


def build():
    """Everything but the people's acts. Returns (the study, the panel's five people)."""
    front.build()
    balcony.build()
    return Study(), meeting_room.build()
