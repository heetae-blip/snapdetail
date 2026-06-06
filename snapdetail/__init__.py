"""SnapDetail — one photo, one click, a full e-commerce detail page.

AI analyzes a single product photo, GPT writes the marketing copy,
and a PIL rendering engine composes a complete Korean detail page set.
"""
__version__ = "0.1.0"

from .spec import ProductSpec, SAMPLE_SPEC
from .render import render_all

__all__ = ["ProductSpec", "SAMPLE_SPEC", "render_all", "__version__"]
