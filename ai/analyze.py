"""Photo analysis: brand palette (local, free) + product description (Vision)."""
from __future__ import annotations
import base64, io, json
from PIL import Image


def extract_palette(photo_path: str) -> tuple[tuple, tuple]:
    """Derive a (primary, accent) RGB pair from the photo, locally — no API.

    Picks the most saturated, mid-bright cluster as the brand primary so the
    detail page echoes the product's own color, then a lighter accent.
    """
    im = Image.open(photo_path).convert("RGB").resize((160, 160))
    q = im.quantize(colors=12, method=Image.Quantize.FASTOCTREE).convert("RGB")
    counts = q.getcolors(160 * 160) or []
    scored = []
    for cnt, (r, g, b) in counts:
        mx, mn = max(r, g, b), min(r, g, b)
        sat = (mx - mn) / (mx + 1)
        bright = mx / 255
        # favor vivid, not-too-dark, not-blown-out, weighted by frequency
        if bright < 0.12 or bright > 0.97:
            continue
        score = sat * (0.5 + cnt / (160 * 160)) * (1 - abs(bright - 0.55))
        scored.append((score, (r, g, b)))
    if not scored:
        return (208, 96, 112), (232, 150, 140)
    scored.sort(reverse=True)
    primary = scored[0][1]
    accent = tuple(min(255, int(v + (255 - v) * 0.28)) for v in primary)
    return primary, accent


def _b64(photo_path: str) -> str:
    im = Image.open(photo_path).convert("RGB")
    im.thumbnail((768, 768))
    buf = io.BytesIO(); im.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def describe_photo(client, photo_path: str, model: str = "gpt-4o") -> dict:
    """Ask Vision to characterize the product. Returns {} on any failure."""
    try:
        b64 = _b64(photo_path)
        resp = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": [
                {"type": "text", "text":
                    "이 제품 사진을 분석해 JSON으로만 답하세요. "
                    '{"category":"제품 종류(예: 크림/세럼/토너/클렌저/마스크)",'
                    '"mood":"분위기 형용사 2-3개",'
                    '"key_visual":"사진의 핵심 비주얼 한 줄",'
                    '"target":"예상 타깃 고객"}'},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
            ]}],
            response_format={"type": "json_object"},
            max_tokens=300,
        )
        return json.loads(resp.choices[0].message.content)
    except Exception as e:
        return {"_error": str(e)}
