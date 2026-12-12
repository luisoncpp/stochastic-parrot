"""The song clock: 24 fps film frames. Mirrors video/src/song.ts."""

FPS = 24


def to_frame(seconds):
    return round(seconds * FPS)
