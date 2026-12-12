"""Plumage colours as sRGB hex: (daylight, ink). The storyboard's teal and indigo-to-ink anchor them."""

TONES = {
    "back": ("#1F7C9E", "#242245"),
    "ruff": ("#1A6584", "#1E1C3C"),
    "bib": ("#3192B0", "#2A2B5C"),
    "breast": ("#48A6BF", "#31336A"),
    "belly": ("#73BBCD", "#2B2A55"),
    "trouser": ("#227C9D", "#26264C"),
    "head": ("#2D92B3", "#2B2B5C"),
    "cheek": ("#EAD9A8", "#3C3A6E"),
    "mask": ("#15494F", "#17142A"),
    "shoulder": ("#2D91B1", "#2F3C7A"),
    "covert": ("#20759E", "#28305F"),
    "flight": ("#185383", "#2B2233"),
    "inner": ("#1C5987", "#272347"),
    "under": ("#4B9AAE", "#3A4286"),
    "tail": ("#1A618C", "#231D38"),
    "crest": ("#3EA6BF", "#2F3C7A"),
    "crest_mid": ("#E8AA38", "#E8B93C"),
}
SOLIDS = {
    "beak": "#E8AA38", "beak_low": "#7E5320", "cere": "#5E6A6C",
    "eye": "#F1D487", "lid": "#120F18", "leg": "#8C7A78", "claw": "#1E1A22",
    "mouth": "#8E3038", "tongue": "#6E4A52", "gold": "#E8B93C",
    "ribbon": "#2F3C7A", "chalk": "#FFF5E2",
}
SKIN = ("#17484F", "#14122A")  # under the feathers: daylight, ink
EDGE = "#A1D5E2"               # pale daylight edges of the breast
GOLD = "#E8B93C"


def linear(code):
    """sRGB hex to linear rgb."""
    values = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values)
