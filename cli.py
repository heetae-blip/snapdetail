#!/usr/bin/env python
"""SnapDetail CLI.

Render from a spec file:
    py cli.py --spec myproduct.json --out output/

Render the built-in sample (no API key needed):
    py cli.py --sample --out output/

Generate a spec from a photo with AI, then render:
    py cli.py --photo product.jpg --name "로즈 크림" --price "62,000원" --out output/
"""
from __future__ import annotations
import argparse, os, sys, json
from snapdetail.spec import ProductSpec, SAMPLE_SPEC
from snapdetail.render import render_all


def main():
    ap = argparse.ArgumentParser(prog="snapdetail")
    ap.add_argument("--spec", help="path to a ProductSpec JSON file")
    ap.add_argument("--sample", action="store_true", help="use the built-in sample spec")
    ap.add_argument("--photo", help="product photo -> AI generates the spec")
    ap.add_argument("--name", help="product name (with --photo)")
    ap.add_argument("--price", default="", help="price (with --photo)")
    ap.add_argument("--category", default="cosmetic", help="product category (with --photo)")
    ap.add_argument("--out", default="output", help="output directory")
    ap.add_argument("--base", default=".", help="base dir for resolving photo paths")
    ap.add_argument("--save-spec", help="also write the resolved spec to this JSON path")
    args = ap.parse_args()

    if args.sample:
        spec = SAMPLE_SPEC
        base = args.base
    elif args.spec:
        spec = ProductSpec.from_json(args.spec)
        base = args.base if args.base != "." else os.path.dirname(os.path.abspath(args.spec))
    elif args.photo:
        if not args.name:
            ap.error("--photo requires --name")
        from ai.pipeline import spec_from_photo
        spec = spec_from_photo(args.photo, args.name, args.price, args.category)
        spec.photos.setdefault("hero", os.path.abspath(args.photo))
        base = args.base
    else:
        ap.error("one of --spec / --sample / --photo is required")

    if args.save_spec:
        spec.to_json(args.save_spec)
        print(f"spec  -> {args.save_spec}")

    files = render_all(spec, args.out, base_dir=base)
    for f in files:
        print(f"page  -> {f}")
    print(f"done. {len(files)} pages in {args.out}/")


if __name__ == "__main__":
    main()
