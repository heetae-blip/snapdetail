# SnapDetail

**One product photo → a complete e-commerce detail page — copy and color by AI, pages rendered by a Python engine.**

<p align="center">
  <img src="assets/showcase_cream28.png" width="100%"/>
</p>

<p align="center"><em>A complete 28-page e-commerce detail page, designed and built with SnapDetail (VENE Rose Cream).<br/>
The cream &amp; serum builders live in <a href="examples/vene">examples/vene/</a>.</em></p>

<p align="center"><strong>A closer look</strong> — hero, radiance mechanism, clinical data, key ingredients:</p>

<p align="center">
  <img src="assets/showcase_vene.png" width="100%"/>
</p>

---

## From a single new photo — automatically

The config-driven engine generalizes those layouts. Give it **one product photo
plus a name and price**, and it auto-builds a **13-page premium detail set** —
comparison table, clinical stats, customer survey, reviews, certifications,
full-ingredient list, FAQ and a spec table — no designer, and no API key
required (free offline mode):

<p align="center">
  <img src="assets/demo_strip.png" width="100%"/>
</p>

<p align="center"><strong>Same engine, a different product</strong> — a serum, from one photo:</p>

<p align="center">
  <img src="assets/serum_hero.png" width="24%"/>
  <img src="assets/serum_solution.png" width="24%"/>
  <img src="assets/serum_cta.png" width="24%"/>
</p>

---

## Why

To sell a product on Korean marketplaces (Naver SmartStore, Coupang, etc.) you
need a long, image-based **detail page** (상세페이지). Sellers usually pay a
designer **per page**, and every edit costs more time and money. For solo
sellers and small businesses this is both a barrier to entry and a recurring
cost.

SnapDetail removes it. Give it **one product photo plus a name and price**, and
AI ① pulls the brand color from the photo, ② writes the marketing copy
(OpenAI Vision + GPT), and ③ a PIL engine renders a multi-page detail page set
as PNGs. No designer, no Photoshop.

> The generated copy is **Korean** because the target market is Korean
> e-commerce — that is the point of the tool, not a limitation.

---

## How it works

```
   ┌─ one product photo + name + price
   │
   ├─►  1. color extraction (local, PIL)   derive the brand palette from the photo
   ├─►  2. OpenAI Vision                    classify product type, mood, target
   ├─►  3. GPT (structured JSON)            write Korean copy: ingredients, benefits,
   │                                        clinical, how-to, CTA
   │
   └─►  4. rendering engine (PIL/numpy)     ProductSpec -> multi-page detail PNGs
```

A single `ProductSpec` is the contract between AI and the renderer. AI fills the
spec; the engine only reads the spec. That means **the engine also runs with a
hand-written JSON and no AI at all** — and even without an API key it falls back
to an offline, template-based copy so anyone can try it for free.

---

## Quickstart

```bash
pip install -r requirements.txt

# 1) No API key — render the built-in sample to see the engine output
python cli.py --sample --out output/

# 2) Web demo (upload a photo -> click -> result)
python app.py            # http://127.0.0.1:5000

# 3) From a photo. With an OPENAI_API_KEY in .env it uses Vision+GPT;
#    without one it automatically uses the free offline copy.
python cli.py --photo product.jpg --name "로즈 글로우 세럼" --price "52,000원" \
              --category 세럼 --brand VENE --out output/
```

Configure the key:

```bash
cp .env.example .env      # then put your OPENAI_API_KEY in it
```

---

## Project layout

```
snapdetail/
├── snapdetail/          # rendering engine (no AI required, runs standalone)
│   ├── spec.py          #   ProductSpec — the data contract between AI and engine
│   ├── primitives.py    #   fonts / shapes / image drawing (system-font fallback)
│   ├── theme.py         #   derives a full palette from primary/accent colors
│   ├── pages.py         #   per-page renderers (hero/hook/solution/clinical/...)
│   └── render.py        #   ProductSpec -> numbered PNGs
├── ai/                  # OpenAI layer
│   ├── analyze.py       #   color extraction + Vision product analysis
│   ├── copywrite.py     #   GPT Korean copy generation (structured JSON)
│   ├── offline.py       #   free, no-API fallback copy
│   └── pipeline.py      #   photo + name + price -> ProductSpec
├── app.py               # Flask web demo
├── cli.py               # command line
└── examples/vene/       # full 28-page sets built for a real brand (VENE)
```

---

## Design notes

- **Font fallback** — if bundled fonts are absent, the engine falls back to
  system fonts (NotoSerifKR, Arial, …) so it runs anywhere. Drop fonts into
  `snapdetail/fonts/` for reproducible output.
- **Color extraction is free** — the brand color is taken from the photo locally
  with PIL quantization; the API is used only for copy.
- **Engine is decoupled from AI** — it only needs a `ProductSpec`, so you can
  turn AI off and edit the JSON by hand and get identical behavior.

---

## Roadmap

- [ ] Fold the full 28-page VENE templates into the config-driven engine
      (ingredients table, comparison, reviews, certifications, FAQ, …)
- [ ] Learn layout style from example detail pages (GPT few-shot) — reproduce
      a new design from sample pages instead of hand-coding each layout
- [ ] Category layout presets (cream / serum / device / food)
- [ ] Multilingual copy output (EN / JP)
- [ ] Merge to a single long image + marketplace upload guide
- [ ] Automatic photo cleanup / background tidy

---

## ⚠️ Disclaimer

Generated clinical numbers, certification badges, and reviews are **layout
placeholders**. Replace them with real, verified data before any commercial use.
Cosmetics labeling and advertising must comply with the applicable laws.

---

## License

MIT — see [LICENSE](LICENSE).
