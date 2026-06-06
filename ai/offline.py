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
    extra = [("판테놀", "진정", "예민해진 피부를 부드럽게 진정", "0.7"),
             ("마데카소사이드", "장벽", "피부 장벽을 단단하게 강화", "0.2"),
             ("알란토인", "보호", "외부 자극으로부터 피부를 보호", "0.3")]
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
        "compare": [
            dict(label="핵심 성분", ours=sol_ko, theirs="단일 보습 성분"),
            dict(label="효능 설계", ours="다중 복합 처방", theirs="단일 기능 위주"),
            dict(label="자극", ours="저자극 처방", theirs="제품마다 상이"),
            dict(label="마무리감", ours="산뜻한 마무리", theirs="끈적이거나 무거움"),
            dict(label="성분 공개", ours="전성분 투명 공개", theirs="일부만 표기"),
        ],
        "survey": [
            dict(value="96", label="다시 구매하고 싶다"),
            dict(value="93", label="효과를 체감했다"),
            dict(value="91", label="자극 없이 순했다"),
            dict(value="89", label="지인에게 추천하겠다"),
        ],
        "reviews": [
            dict(name="김O O", skin="지성 피부, 28세", lines=["며칠 써봤는데 확실히 결이 달라졌어요.", "다음 단계 흡수도 잘 됩니다."]),
            dict(name="이O O", skin="복합성 피부, 34세", lines=["하나로 끝나서 간편하고 산뜻해요.", "아침에 발라도 부담 없어요."]),
            dict(name="박O O", skin="건성 피부, 41세", lines=["속당김 없이 촉촉하게 유지돼요.", "재구매 의사 100%입니다."]),
        ],
        "certs": [
            dict(eng="DERMATEST", kor="피부 임상 완료"),
            dict(eng="CRUELTY FREE", kor="동물실험 무함"),
            dict(eng="EWG GREEN", kor="안심 성분 등급"),
            dict(eng="VEGAN", kor="비건 처방"),
        ],
        "faqs": [
            dict(q="어떤 피부 타입에 맞나요?", a="모든 피부 타입에 사용할 수 있도록 설계했습니다."),
            dict(q="언제 사용하나요?", a="기초 단계에 맞춰 아침·저녁으로 사용하세요."),
            dict(q="자극이 있진 않나요?", a="저자극 처방이지만 첫 사용 전 패치 테스트를 권장합니다."),
            dict(q="효과는 언제부터 보이나요?", a="개인차가 있으나 보통 4주 전후로 변화를 느낍니다."),
        ],
        "ingredients_full": [dict(name=n, tag=tg, desc=d, pct=pc) for n, tg, d, pc in (list(p["ings"]) + extra)],
        "spec_rows": [
            ["제형", category + " 타입"],
            ["사용 시점", "아침·저녁"],
            ["피부 타입", "모든 피부"],
            ["주요 성분", p["ings"][0][0]],
            ["제조국", "대한민국"],
        ],
    }
