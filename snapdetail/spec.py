"""ProductSpec — the data contract between AI and the rendering engine.

The AI layer (``ai/``) produces one of these from a photo + product name + price.
The rendering engine (``snapdetail/pages.py``) turns it into PNG pages.
Everything a human or an LLM needs to fill is here, and nothing else.
"""
from __future__ import annotations
import json, dataclasses
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Tuple, Optional


@dataclass
class Ingredient:
    name: str            # ingredient name (Korean)
    tag: str             # short benefit tag, e.g. "수분" (hydration)
    desc: str            # one-line description
    pct: str = ""        # blend percentage, e.g. "4.8"


@dataclass
class Benefit:
    lead: str            # bold headline
    sub: str             # supporting line


@dataclass
class Stat:
    value: str           # number, e.g. "92"
    label: str           # label, e.g. "탄력 개선" (firmness)
    sub: str = ""        # sub, e.g. "4주 후" (after 4 weeks)


@dataclass
class Step:
    no: str              # "01"
    title: str
    desc: str


@dataclass
class ProductSpec:
    # ── identity ──
    brand: str = "BRAND"
    product_name: str = "Product"          # product name shown in the hero title
    product_name_ko: str = "제품"           # Korean product name
    category: str = "cosmetic"             # cream / serum / ...
    volume: str = "50ml"
    price: str = "0원"

    # ── theme (RGB) — extracted from the photo by AI ──
    primary: Tuple[int, int, int] = (208, 96, 112)
    accent: Tuple[int, int, int] = (232, 150, 140)

    # ── copy (filled by AI) ──
    tagline_en: str = "Tone Up · Radiance"           # hero English subcopy
    tagline_ko: str = "매일이 다른 피부"                # hero Korean subcopy
    hook_top: str = "매일 바르는데"                     # hook: top line
    hook_main: str = "왜 그대로일까?"                   # hook: main line
    hook_sub: str = "근본 원인부터 다시 채워야 합니다."   # hook: bottom line
    solution_name: str = "시그니처 콤플렉스"             # signature complex name
    solution_en: str = "SIGNATURE COMPLEX"

    ingredients: List[Ingredient] = field(default_factory=list)
    benefits: List[Benefit] = field(default_factory=list)
    clinical: List[Stat] = field(default_factory=list)
    steps: List[Step] = field(default_factory=list)

    cta_line: str = "오늘부터, 더 아름답게"

    # ── photos (file paths) ──
    photos: Dict[str, str] = field(default_factory=dict)
    # keys: hero, model, texture, closeup, cta  (falls back to hero)

    # ── meta ──
    notice: Dict[str, str] = field(default_factory=dict)

    # ---- serialization ----
    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, path: str):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, ensure_ascii=False, indent=2)

    @classmethod
    def from_dict(cls, d: dict) -> "ProductSpec":
        d = dict(d)
        d["ingredients"] = [Ingredient(**x) for x in d.get("ingredients", [])]
        d["benefits"] = [Benefit(**x) for x in d.get("benefits", [])]
        d["clinical"] = [Stat(**x) for x in d.get("clinical", [])]
        d["steps"] = [Step(**x) for x in d.get("steps", [])]
        for k in ("primary", "accent"):
            if k in d and d[k] is not None:
                d[k] = tuple(d[k])
        fields = {f.name for f in dataclasses.fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in fields})

    @classmethod
    def from_json(cls, path: str) -> "ProductSpec":
        with open(path, "r", encoding="utf-8") as f:
            return cls.from_dict(json.load(f))


# A self-contained sample so the engine runs offline (no API key needed).
SAMPLE_SPEC = ProductSpec(
    brand="LUMINA",
    product_name="Glow Serum",
    product_name_ko="글로우 세럼",
    category="serum",
    volume="30ml",
    price="52,000원",
    primary=(208, 96, 112),
    accent=(232, 150, 140),
    tagline_en="Tone Up · Radiance Boost",
    tagline_ko="맑게 빛나는 매일의 피부",
    hook_top="매일 씻고 바르는데",
    hook_main="왜 피부가 칙칙할까?",
    hook_sub="멜라닌·각질·산화의 악순환을 먼저 끊어야 합니다.",
    solution_name="루미 글로우 콤플렉스",
    solution_en="LUMI GLOW COMPLEX",
    ingredients=[
        Ingredient("나이아신아마이드", "톤업", "멜라닌 억제로 톤을 균일하고 맑게", "5.0"),
        Ingredient("비타민C 유도체", "광채", "항산화로 칙칙함을 덜고 빛나는 피부로", "0.5"),
        Ingredient("글로우 펩타이드", "탄력", "탄력을 더해 윤이 흐르는 피부로", "0.3"),
    ],
    benefits=[
        Benefit("칙칙하던 톤이 한 톤 밝아지게", "멜라닌 생성을 억제해 얼굴 전체가 맑아집니다"),
        Benefit("모공이 눈에 띄게 조여들게", "피지 분비를 조절해 모공이 작아 보입니다"),
        Benefit("화장 없이도 속광이 나게", "각질층을 정돈해 자연스러운 광채가 생깁니다"),
    ],
    clinical=[
        Stat("91", "톤 개선", "4주 후"),
        Stat("87", "광채 증가", "4주 후"),
        Stat("89", "수분 개선", "4주 후"),
    ],
    steps=[
        Step("01", "적당량을 펌핑", "손등에 1~2펌프 (약 1ml) 덜어내기"),
        Step("02", "안에서 바깥으로", "얼굴 안쪽에서 바깥 방향으로 부드럽게"),
        Step("03", "완전히 흡수시키기", "손바닥으로 가볍게 눌러 흡수를 도움"),
    ],
    cta_line="오늘부터, 더 맑게 빛나세요",
    photos={},
)
