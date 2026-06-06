# Contributing to SnapDetail

Thanks for your interest! SnapDetail aims to make professional e-commerce
detail pages a one-photo, one-click task — especially for solo sellers.

## Ways to help

- **New page templates** — add a `page_*` renderer in `snapdetail/pages.py`
  and register it in `PAGES`. Keep it config-driven (read only from `spec`),
  and make it degrade gracefully when a photo is missing.
- **Category presets** — layout/color presets for serum, cream, device, food…
- **Copy prompts** — improve the Korean copy quality in `ai/copywrite.py`.
- **i18n** — English/Japanese copy output.

## Dev setup

```bash
pip install -r requirements.txt
python cli.py --sample --out output/      # renders offline, no API key
python app.py                             # web demo
```

## Guidelines

- The rendering engine (`snapdetail/`) must run **without** an API key.
  Anything needing OpenAI goes under `ai/`.
- Read text only from `ProductSpec` — no hardcoded brand strings in `pages.py`.
- Korean text must use a Korean-capable font (`noto()`), not the Latin
  `work()` font, or glyphs will break.
- Keep generated clinical numbers / badges clearly labeled as placeholders.

## Reporting issues

Open an issue with the spec JSON (or photo + name) you used and what you
expected vs. what rendered.
