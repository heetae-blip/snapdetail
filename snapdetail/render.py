"""Orchestrator: ProductSpec -> numbered PNG pages on disk."""
from __future__ import annotations
import os
from PIL import Image
from .spec import ProductSpec
from .theme import Theme
from .pages import PAGES


def _photo_loader(spec: ProductSpec, base_dir: str = "."):
    cache = {}
    def load(key):
        path = spec.photos.get(key)
        if not path:
            return None
        full = path if os.path.isabs(path) else os.path.join(base_dir, path)
        if full in cache:
            return cache[full]
        try:
            im = Image.open(full).convert("RGB")
        except Exception:
            im = None
        cache[full] = im
        return im
    return load


def render_all(spec: ProductSpec, out_dir: str, base_dir: str = ".",
               only: list[str] | None = None) -> list[str]:
    """Render every page in PAGES (or just ``only``) to ``out_dir``.

    Returns the list of written file paths.
    """
    os.makedirs(out_dir, exist_ok=True)
    theme = Theme(spec.primary, spec.accent)
    photo = _photo_loader(spec, base_dir)
    written = []
    idx = 0
    for key, fn in PAGES:
        if only and key not in only:
            continue
        idx += 1
        cv = fn(spec, theme, photo)
        fname = os.path.join(out_dir, f"{idx:02d}_{key}.png")
        cv.convert("RGB").save(fname)
        written.append(fname)
    return written
