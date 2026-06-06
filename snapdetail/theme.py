"""Theme — derives a full palette from the spec's primary/accent colors."""
from __future__ import annotations
from .primitives import lighten, darken


class Theme:
    def __init__(self, primary, accent):
        self.primary = tuple(primary)        # main point color (rose/amber, etc.)
        self.accent = tuple(accent)          # secondary point color
        self.char = (46, 40, 44)             # dark body text
        self.soft = (96, 84, 86)             # supporting text
        self.gray = (150, 135, 138)          # muted text
        self.white = (255, 255, 255)
        self.light = (255, 250, 249)
        self.lts = (255, 232, 233)
        self.hilite = lighten(primary, 0.78)         # highlighter background
        self.cardline = lighten(primary, 0.82)
        self.bg_top = lighten(primary, 0.93)         # gradient top
        self.bg_bot = lighten(primary, 0.70)         # gradient bottom
        self.dark = (38, 30, 34)
        self.darkp = lighten(primary, 0.45)
        self.gold = (190, 130, 86)
