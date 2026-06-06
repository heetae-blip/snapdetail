"""End-to-end: photo + name + price  ->  ready-to-render ProductSpec."""
from __future__ import annotations
import os
from snapdetail.spec import (ProductSpec, Ingredient, Benefit, Stat, Step,
                             Compare, Review, Cert, Faq)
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
                    category: str = "cosmetic", model: str | None = None,
                    brand: str | None = None, offline: bool = False) -> ProductSpec:
    """Build a ProductSpec from a photo.

    Uses OpenAI (Vision + GPT) when a key is available; otherwise falls back to
    a free, offline, template-based copy so the pipeline always runs. Color
    extraction is always real and local (no API).
    """
    _load_env()
    model = model or os.environ.get("SNAPDETAIL_MODEL", "gpt-4o")
    primary, accent = extract_palette(photo_path)      # local, free — always real

    use_api = not offline and bool(os.environ.get("OPENAI_API_KEY"))
    if use_api:
        from openai import OpenAI
        client = OpenAI()
        desc = describe_photo(client, photo_path, model)      # Vision
        if isinstance(desc, dict) and desc.get("category"):
            category = desc["category"]
        copy = write_copy(client, name, price, category, desc, model)  # GPT
        copy["_mode"] = "openai"
    else:
        from .offline import offline_copy
        copy = offline_copy(name, category, price)            # free template
        copy["_mode"] = "offline"

    spec = ProductSpec(
        brand=brand or copy.get("brand") or "BRAND",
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
        brand_story=copy.get("brand_story", []),
        compare=[Compare(**_pick(x, Compare)) for x in copy.get("compare", [])],
        survey=[Stat(**_pick(x, Stat)) for x in copy.get("survey", [])],
        reviews=[Review(**_pick(x, Review)) for x in copy.get("reviews", [])],
        certs=[Cert(**_pick(x, Cert)) for x in copy.get("certs", [])],
        faqs=[Faq(**_pick(x, Faq)) for x in copy.get("faqs", [])],
        ingredients_full=[Ingredient(**_pick(x, Ingredient)) for x in copy.get("ingredients_full", [])],
        spec_rows=copy.get("spec_rows", []),
        photos={"hero": os.path.abspath(photo_path)},
    )
    return spec


def _pick(d: dict, cls) -> dict:
    import dataclasses
    fields = {f.name for f in dataclasses.fields(cls)}
    return {k: v for k, v in d.items() if k in fields}
