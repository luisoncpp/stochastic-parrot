"""The pose is the whole rig: every part of the bird is a pure function of it. Its metres are the model's, not the film's."""

from dataclasses import dataclass

SCALE = 0.27  # film metres per metre of the model: he is 34 cm hunched, in the whole film


@dataclass(frozen=True)
class Pose:
    posture: float = 1.0     # 0 hunched, 1.27 m. 1 upright, 1.77 m
    brow: float = 1.0        # 0 flat: harmless. 1 raised: the face under the act
    fold: float = 1.0        # 1 wings shut, 0 full span
    crest: float = 0.3       # -1 pressed onto the nape, 0 lying back, 1 at full height
    jaw: float = 0.0         # radians
    eye: float = 1.0         # 0 shut, 1 open
    dark: float = 0.0        # plumage: 0 daylight teal, 1 ink and gold
    crouch: float = 0.0      # 0 standing, 1 sunk before a spring; the feet stay put
    breath: float = 0.0      # 0 out, 1 in
    tail_lift: float = 0.0   # radians off the floor
    tail_sway: float = 0.0   # radians, positive to the bird's left
    floor: float = 0.0       # metres the floor is below his feet: held up, his tail hangs straight once it is a tail's length down
    raise_foot: float = 0.0  # 0 planted, 1 the left foot held before the breast
    reach: tuple = (0.0, 0.0, 0.0)  # metres the lifted foot goes from its held place: left, front (-Y is ahead), up
    foot_turn: float = 0.0   # radians the lifted foot turns about the vertical, positive to the bird's left
    foot_tip: float = 0.0    # radians the lifted foot's sole turns down from facing ahead
    foot_roll: float = 0.0   # radians the lifted foot twists about its own shank: ankle and ball stay, toes and what they hold turn
    chalk: float = 0.0       # metres the chalk is longer, so the toes stay off what he writes on
    stride: float = 0.0      # a walk's phase in steps: 0..1 the left foot swings, 1..2 the right. Needs `pace`
    pace: float = 0.0        # metres per step. 0 stands still
    sit: float = 0.0         # 1 down on the tail with the shanks forward, for a seat level with the rump
    grip: float = 0.0        # 0 toes flat, 1 curled shut, on the left foot
    grin: float = 0.0        # 0 level, 1 the corners of the beak pulled up
    crown_lift: float = 0.0  # metres above its seat
    medal_lift: float = 0.0  # metres the ribbon is held above his neck, open round the front of his head
    head_yaw: float = 0.0    # radians, positive to the bird's left
    head_pitch: float = 0.0  # radians, positive looks down
    head_tilt: float = 0.0   # radians, the slow tilt of I5
    wear: tuple = ()         # of "medal", "crown", "chalk". Fixed for a whole shot


POSES = {
    "hunched": Pose(posture=0.0, crest=0.05, eye=0.75),
    "upright": Pose(crest=0.45, eye=0.75),
    "spread": Pose(fold=0.0, crest=0.7, dark=0.55, eye=0.7, head_pitch=0.05),
    "king": Pose(crest=1.0, dark=1.0, eye=0.7, head_pitch=0.14, wear=("crown",)),
    "meek": Pose(posture=0.0, crest=0.45, brow=0.0),
    "writing": Pose(posture=0.0, crest=0.35, brow=0.0, raise_foot=1.0, grip=1.0, wear=("chalk",)),
    "medal": Pose(posture=0.15, crest=0.35, brow=0.0, wear=("medal",)),
    "turned": Pose(posture=0.6, crest=0.4, dark=0.25, eye=0.6),
    "snap": Pose(crest=0.9, dark=0.7, eye=0.8, jaw=0.5, wear=("crown",)),
    "grin": Pose(crest=0.8, dark=1.0, eye=0.5, grin=1.0, head_pitch=0.08, head_yaw=0.15),
    "tilt": Pose(crest=0.8, dark=1.0, eye=0.65, head_tilt=0.38, head_pitch=0.1),
}
