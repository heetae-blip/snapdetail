# SnapDetail

**One product photo → a full e-commerce detail page, written and designed by AI.**
**사진 한 장이면, AI가 카피를 쓰고 디자인까지 끝낸 상세페이지가 나옵니다.**

<p align="center">
  <img src="assets/sample_hero.png" width="30%"/>
  <img src="assets/sample_solution.png" width="30%"/>
  <img src="assets/sample_cta.png" width="30%"/>
</p>

---

## Why / 왜 만들었나

한국에서 스마트스토어·쿠팡 같은 곳에 제품 하나를 팔려면 **상세페이지(detail page)** 가 필수입니다.
보통 디자이너에게 **장당 수만~수십만 원**을 주고 외주를 맡기고, 수정마다 또 비용과 시간이 듭니다.
1인 셀러·소상공인에게는 이게 진입장벽이자 반복 비용입니다.

SnapDetail은 이 과정을 자동화합니다. **제품 사진 한 장과 이름·가격만 있으면**,
AI가 ① 사진에서 브랜드 색을 뽑고 ② 한국어 마케팅 카피를 쓰고 ③ 렌더링 엔진이 여러 페이지짜리
상세페이지를 PNG로 만들어 줍니다. 디자이너도, 포토샵도 필요 없습니다.

> Selling anything on Korean marketplaces requires a long, image-based **detail page**.
> Sellers usually pay a designer per page. SnapDetail removes that cost: give it one photo
> plus a name and price, and AI handles color, copy, and layout end-to-end.

---

## How it works / 작동 방식

```
   ┌─ 제품 사진 1장 + 제품명 + 가격
   │
   ├─►  ① 색상 추출 (로컬, PIL)        사진에서 브랜드 컬러 팔레트 도출
   ├─►  ② OpenAI Vision               제품 종류·분위기·타깃 분석
   ├─►  ③ GPT (구조화 JSON)            한국어 카피·성분·효능·임상·사용법 생성
   │
   └─►  ④ 렌더링 엔진 (PIL/numpy)      ProductSpec → 다중 페이지 상세페이지 PNG
```

`ProductSpec` 하나가 AI와 렌더링 엔진 사이의 계약입니다. AI는 이 스펙을 채우고,
엔진은 스펙만 보고 그림을 그립니다. 덕분에 **AI 없이 JSON만 손으로 써도** 똑같이 동작합니다.

---

## Quickstart / 빠른 시작

```bash
pip install -r requirements.txt

# 1) API 키 없이 — 내장 샘플로 엔진 결과 먼저 보기
python cli.py --sample --out output/

# 2) 웹 데모 (사진 업로드 → 클릭 → 결과)
python app.py            # http://127.0.0.1:5000

# 3) AI로 사진에서 생성 (.env 에 OPENAI_API_KEY 필요)
python cli.py --photo product.jpg --name "로즈 글로우 세럼" --price "52,000원" \
              --category 세럼 --out output/ --save-spec spec.json
```

`.env` 설정:

```bash
cp .env.example .env      # 그리고 OPENAI_API_KEY 입력
```

---

## Project layout / 구조

```
snapdetail/
├── snapdetail/          # 렌더링 엔진 (AI 불필요, 단독 동작)
│   ├── spec.py          #   ProductSpec — AI와 엔진 사이의 데이터 계약
│   ├── primitives.py    #   폰트·도형·이미지 드로잉 (시스템 폰트 폴백 내장)
│   ├── theme.py         #   primary/accent 색에서 전체 팔레트 파생
│   ├── pages.py         #   페이지별 렌더러 (hero/hook/solution/clinical/…)
│   └── render.py        #   ProductSpec → 번호 매긴 PNG들
├── ai/                  # OpenAI 레이어
│   ├── analyze.py       #   색상 추출 + Vision 제품 분석
│   ├── copywrite.py     #   GPT 한국어 카피 생성 (구조화 JSON)
│   └── pipeline.py      #   사진+이름+가격 → ProductSpec
├── app.py               # Flask 웹 데모
├── cli.py               # 커맨드라인
└── examples/vene/       # 실제 브랜드(VENE)로 만든 28페이지 풀 세트 예시
```

---

## Design notes / 설계 메모

- **폰트 폴백** — 번들 폰트가 없으면 시스템 폰트(NotoSerifKR, Arial 등)로 자동 대체해 어디서나 실행됩니다. 재현성을 위해 `snapdetail/fonts/`에 폰트를 넣는 것을 권장합니다.
- **색상 추출은 무료** — 브랜드 컬러는 API 없이 PIL 양자화로 사진에서 직접 뽑습니다. API는 카피 생성에만 사용됩니다.
- **엔진은 AI와 분리** — `ProductSpec`만 있으면 되므로, AI를 끄고 JSON을 직접 편집해도 동일하게 동작합니다.

---

## Roadmap / 로드맵

- [ ] 페이지 템플릿 확장 (전성분·비교표·후기·인증·FAQ 등 28종 → 엔진화)
- [ ] 카테고리별 레이아웃 프리셋 (크림/세럼/디바이스/식품)
- [ ] 다국어 카피 (EN/JP) 출력
- [ ] 한 장의 긴 이미지로 병합 export + 마켓플레이스 업로드 가이드
- [ ] 사진 자동 보정/배경 정리

---

## ⚠️ 면책 / Disclaimer

생성되는 임상 수치·인증 마크·후기는 **레이아웃 예시(placeholder)** 입니다.
실제 판매에 사용하기 전 반드시 **실측 데이터·실제 인증·법정 표기**로 교체하세요.
화장품 표시·광고는 관련 법규(약사법·화장품법)를 준수해야 합니다.

> Generated clinical numbers, badges, and reviews are layout placeholders.
> Replace them with real, verified data before any commercial use.

---

## License

MIT — see [LICENSE](LICENSE).
