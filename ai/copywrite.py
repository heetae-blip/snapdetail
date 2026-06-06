"""GPT writes the Korean marketing copy as a single structured JSON object."""
from __future__ import annotations
import json

_SCHEMA = """다음 JSON 형식으로만 답하세요. 모든 문구는 한국어, 화장품 상세페이지 톤(과장 없이 신뢰감 있게):
{
 "tagline_en": "영문 한 줄 서브카피 (예: Tone Up · Radiance)",
 "tagline_ko": "히어로 한글 서브 한 줄",
 "hook_top": "문제 제기 상단 짧은 줄",
 "hook_main": "문제 제기 핵심 굵은 한 줄 (물음표 가능)",
 "hook_sub": "문제의 근본 원인을 짚는 한 줄",
 "solution_name": "핵심 성분 묶음의 시그니처 한글 이름",
 "solution_en": "그 영문 표기 (대문자)",
 "ingredients": [
   {"name":"성분 한글명","tag":"2-4자 효능 태그","desc":"효능 한 줄 설명","pct":"배합 함량 숫자 문자열(예: 4.8)"}
 ],
 "benefits": [{"lead":"굵은 결과 한 줄","sub":"부연 설명 한 줄"}],
 "clinical": [{"value":"두자리 숫자 문자열","label":"개선 항목","sub":"4주 후"}],
 "steps": [{"no":"01","title":"단계 제목","desc":"사용법 한 줄"}],
 "cta_line": "마지막 구매 유도 한 줄"
}
ingredients 3개, benefits 3개, clinical 3개, steps 3개를 채우세요.
clinical 수치는 임상 '예시'이며 과장하지 말 것."""


def write_copy(client, name: str, price: str, category: str,
               description: dict | None = None, model: str = "gpt-4o") -> dict:
    desc_txt = ""
    if description and "_error" not in description:
        desc_txt = "\n사진 분석 결과: " + json.dumps(description, ensure_ascii=False)
    prompt = (f"제품명: {name}\n가격: {price}\n카테고리: {category}{desc_txt}\n\n"
              f"이 화장품의 상세페이지 카피를 작성하세요.\n{_SCHEMA}")
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content":
                "당신은 한국 화장품 브랜드의 카피라이터입니다. "
                "약사법을 의식해 의학적 단정·과대광고를 피하고, 감성적이되 신뢰감 있게 씁니다."},
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.8,
        max_tokens=1400,
    )
    return json.loads(resp.choices[0].message.content)
