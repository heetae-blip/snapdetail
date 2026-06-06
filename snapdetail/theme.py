"""Theme — derives a full palette from the spec's primary/accent colors."""
from __future__ import annotations
from .primitives import lighten, darken


class Theme:
    def __init__(self, primary, accent):
        self.primary = tuple(primary)        # 메인 포인트 (로즈/앰버 등)
        self.accent = tuple(accent)          # 보조 포인트
        self.char = (46, 40, 44)             # 본문 진한 글자
        self.soft = (96, 84, 86)             # 부연 글자
        self.gray = (150, 135, 138)          # 흐린 글자
        self.white = (255, 255, 255)
        self.light = (255, 250, 249)
        self.lts = (255, 232, 233)
        self.hilite = lighten(primary, 0.78)         # 형광 강조 배경
        self.cardline = lighten(primary, 0.82)
        self.bg_top = lighten(primary, 0.93)         # 그라데이션 상단
        self.bg_bot = lighten(primary, 0.70)         # 그라데이션 하단
        self.dark = (38, 30, 34)
        self.darkp = lighten(primary, 0.45)
        self.gold = (190, 130, 86)
