# Example — VENE (real brand)

These are the **original production scripts** that SnapDetail's engine was
generalized from. They build the full **28-page** detail page sets for a real
cosmetics brand (VENE), one for a Rose Cream and one for a Glow Serum.

- `build_cream.py` — VENE Rose Cream, 28 pages
- `build_serum.py` — VENE Glow Serum, 28 pages

They are kept here as a reference of the engine's full capability (ingredient
cards, clinical layouts, before/after, survey bars, certification badges,
ingredient lists, product-notice tables, FAQ, CTA, …).

> ⚠️ These scripts reference local brand assets (photos, fonts) that are **not
> included** in the repo, so they will not run as-is. The reusable, runnable
> engine lives in [`../../snapdetail/`](../../snapdetail) and works from a
> `ProductSpec` with graceful font/photo fallbacks.

The roadmap item "page templates 28종 엔진화" is about folding these layouts
into the config-driven engine so any brand can produce them from a single spec.
