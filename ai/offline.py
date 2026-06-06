"""Offline copy fallback — produces a complete copy dict without any API.

Lets anyone clone the repo and run the full ``--photo`` pipeline (real color
extraction + rendering) with zero API key. The copy is template-based and
category-aware: coherent, clearly a starting point, meant to be replaced by the
GPT path (``copywrite.py``) once a key is available.
"""
from __future__ import annotations

# category -> (signature name, en, ingredient pool, benefit pool, stat labels)
_PRESETS = {
    "세럼": dict(
        sol=("루미 글로우 콤플렉스", "LUMI GLOW COMPLEX"),
        ings=[("나이아신아마이드", "톤업", "멜라닌 억제로 톤을 균일하고 맑게", "5.0"),
              ("비타민C 유도체", "광채", "항산화로 칙칙함을 덜고 빛나는 피부로", "0.5"),
              ("히알루론산", "수분", "속부터 수분을 채워 윤기 있게", "1.2")],
        bens=[("칙칙하던 톤이 한 톤 밝아지게", "멜라닌 생성을 억제해 얼굴이 맑아집니다"),
              ("모공이 눈에 띄게 조여들게", "피지 분비를 조절해 모공이 작아 보입니다"),
              ("화장 없이도 속광이 나게", "각질층을 정돈해 자연스러운 광채가 생깁니다")],
        stats=[("91", "톤 개선"), ("87", "광채 증가"), ("89", "수분 개선")],
        tag=("Tone Up · Radiance", "맑게 빛나는 매일의 피부"),
        hook=("매일 씻고 바르는데", "왜 피부가 칙칙할까?", "멜라닌·각질·산화의 악순환을 먼저 끊어야 합니다."),
    ),
    "크림": dict(
        sol=("베네치아 로즈 콤플렉스", "VENICE ROSE COMPLEX"),
        ings=[("다마스크 로즈워터", "수분", "속부터 끌어올린 수분으로 종일 촉촉하게", "4.8"),
              ("로즈 폴리페놀", "탄력", "항산화로 탄력·생기를 되살려", "1.2"),
              ("세라마이드", "장벽", "얇게 감싸 수분을 가두고 장벽을 단단하게", "0.8")],
        bens=[("처진 볼·턱선이 탄탄하게", "안에서 차오른 탄력이 윤곽을 받쳐줍니다"),
              ("당김 없이 종일 촉촉하게", "채운 수분을 가둬 마르지 않게 지켜줍니다"),
              ("화장이 들뜨지 않고 곱게 밀착", "탄탄해진 피부 위로 메이크업이 매끈하게")],
        stats=[("92", "탄력 개선"), ("88", "수분 보유"), ("85", "장벽 강화")],
        tag=("Collagen · Barrier", "속부터 채우는 탄력 보습"),
        hook=("매일 바르는데", "왜 그대로일까?", "무너진 콜라겐과 장벽부터 다시 채워야 합니다."),
    ),
    "토너": dict(
        sol=("밸런싱 워터 콤플렉스", "BALANCING WATER COMPLEX"),
        ings=[("판테놀", "진정", "예민해진 피부를 부드럽게 가라앉혀", "2.0"),
              ("히알루론산", "수분", "첫 단계부터 속수분을 가볍게 채워", "1.0"),
              ("BHA", "각질", "묵은 각질을 정돈해 결을 매끄럽게", "0.5")],
        bens=[("거칠던 결이 매끄럽게", "각질을 정돈해 다음 단계 흡수를 높입니다"),
              ("당김 없이 산뜻하게", "수분을 채우면서도 가볍게 마무리됩니다"),
              ("진정되는 편안한 피부", "예민해진 피부를 부드럽게 가라앉힙니다")],
        stats=[("90", "결 개선"), ("88", "수분 충전"), ("86", "진정 체감")],
        tag=("Balance · Hydration", "결을 정돈하는 첫 단계"),
        hook=("세안 직후", "왜 금세 당길까?", "씻겨나간 수분과 무너진 균형부터 채워야 합니다."),
    ),
}
_DEFAULT = "크림"


def offline_copy(name: str, category: str = "크림", price: str = "") -> dict:
    p = _PRESETS.get(category, _PRESETS[_DEFAULT])
    sol_ko, sol_en = p["sol"]; tag_en, tag_ko = p["tag"]; h0, h1, h2 = p["hook"]
    return {
        "brand": "BRAND",
        "product_name_en": name,
        "tagline_en": tag_en, "tagline_ko": tag_ko,
        "hook_top": h0, "hook_main": h1, "hook_sub": h2,
        "solution_name": sol_ko, "solution_en": sol_en,
        "ingredients": [dict(name=n, tag=t, desc=d, pct=pc) for n, t, d, pc in p["ings"]],
        "benefits": [dict(lead=l, sub=s) for l, s in p["bens"]],
        "clinical": [dict(value=v, label=l, sub="4주 후") for v, l in p["stats"]],
        "steps": [
            dict(no="01", title="적당량을 덜어내기", desc="필요한 만큼 손끝에 덜어 따뜻하게"),
            dict(no="02", title="안에서 바깥으로", desc="얼굴 안쪽에서 바깥 방향으로 부드럽게"),
            dict(no="03", title="감싸 흡수시키기", desc="손바닥으로 가볍게 감싸 흡수를 도움"),
        ],
        "cta_line": "오늘부터, 더 아름답게 피어나세요",
    }
