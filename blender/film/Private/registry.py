"""Shot registry. A shot is a function that builds its set on a Stage and returns show(t), t in song seconds."""

from .clock import to_frame

SHOTS = {}


def shot(name, start, end):
    def register(builder):
        SHOTS[name] = (to_frame(start), to_frame(end), builder)
        return builder
    return register
