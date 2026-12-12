"""Song-clock frames of the drone take (STORYBOARD G3-G4). Word onsets are estimated, not measured."""

from song_clock import to_frame

START = to_frame(125.17)
NIB_SNAPS = to_frame(126.4)
CLIP_SLIDES = to_frame(126.7)
EYE_OPENS = to_frame(127.4)
LIFT_OFF = to_frame(128.60)
ROOFLINE = to_frame(130.3)
LIDS_GATHER = to_frame(131.2)
EYE_LOOKS = to_frame(132.02)
EYE_SHUTS = to_frame(133.74) - 1
END = to_frame(133.74)
