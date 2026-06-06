"""End-to-end: photo + name + price  ->  ready-to-render ProductSpec."""
from __future__ import annotations
import os
from snapdetail.spec import ProductSpec, Ingredient, Benefit, Stat, Step
from .analyze import extract_palette, describe_photo
from .copywrite import write_copy


def _load_env(path=".env"):
    """Tiny .env loader so OPENAI_API_KEY can live in a file (no extra dep)."""
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def spec_from_photo(photo_path: str, name: str, price: str = "",
                    category: str = "cosmetic", model: str | None = None) -> ProductSpec:
    _load_env()
    model = model or os.environ.get("SNAPDETAIL_MODEL", "gpt-4o")
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError(
            "OPENAI_API_KEY가 없습니다. .env 파일이나 환경변수에 키를 설정하세요.")
    from openai import OpenAI
    client = OpenAI()

    primary, accent = extract_palette(photo_path)      # local, free
    desc = describe_photo(client, photo_path, model)   # Vision
    if isinstance(desc, dict) and desc.get("category"):
        category = desc["category"]
    copy = write_copy(client, name, price, category, desc, model)  # GPT

    spec = ProductSpec(
        brand=copy.get("brand", "BRAND"),
        product_name=copy.get("product_name_en", name),
        product_name_ko=name,
        category=category,
        price=price or "",
        primary=primary, accent=accent,
        tagline_en=copy.get("tagline_en", ""),
        tagline_ko=copy.get("tagline_ko", ""),
        hook_top=copy.get("hook_top", ""),
        hook_main=copy.get("hook_main", ""),
        hook_sub=copy.get("hook_sub", ""),
        solution_name=copy.get("solution_name", ""),
        solution_en=copy.get("solution_en", ""),
        ingredients=[Ingredient(**_pick(x, Ingredient)) for x in copy.get("ingredients", [])],
        benefits=[Benefit(**_pick(x, Benefit)) for x in copy.get("benefits", [])],
        clinical=[Stat(**_pick(x, Stat)) for x in copy.get("clinical", [])],
        steps=[Step(**_pick(x, Step)) for x in copy.get("steps", [])],
        cta_line=copy.get("cta_line", ""),
        photos={"hero": os.path.abspath(photo_path)},
    )
    return spec


def _pick(d: dict, cls) -> dict:
    import dataclasses
    fields = {f.name for f in dataclasses.fields(cls)}
    return {k: v for k, v in d.items() if k in fields}
