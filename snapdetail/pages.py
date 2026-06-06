"""Config-driven page renderers.

Each ``page_*`` function takes (spec, theme, photo) and returns a PIL RGBA
canvas of width W. ``photo(key)`` returns a PIL.Image or None; pages degrade
gracefully to gradients when a photo is missing, so the engine always runs.
"""
from __future__ import annotations
import numpy as np
from PIL import Image, ImageDraw
from .primitives import (gl, noto, work, workr, ital, ctext, lt, spaced, bggrad,
                         spark, card, rimg, glowimg, fill, lighten, darken)

W = 860


def _has_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def _bg(t, H):
    return bggrad(W, H, t.bg_top, t.bg_bot)


def _fade_bottom(canvas, H, color, frac=0.42):
    ov = np.zeros((H, W, 4), np.uint8); st = int(H * (1 - frac))
    for y in range(st, H):
        a = (y - st) / (H - st)
        ov[y, :, :3] = color; ov[y, :, 3] = int(min(246, (a ** 0.8) * 340))
    canvas.alpha_composite(Image.fromarray(ov))


# ── 1. HERO ──────────────────────────────────────────────
def page_hero(spec, t, photo):
    H = 1120; imgH = int(H * 0.64); cv = _bg(t, H)
    im = photo("hero") or photo("model")
    if im:
        p = fill(im, W, imgH, va=0.18).convert("RGBA")
        fd = np.zeros((imgH, W, 4), np.uint8); st = int(imgH * 0.9)
        for y in range(st, imgH):
            a = (y - st) / (imgH - st); fd[y, :, :3] = t.bg_top; fd[y, :, 3] = int((a ** 1.3) * 255)
        p.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(p, (0, 0))
        y0 = imgH
    else:
        y0 = int(H * 0.30)
    d = ImageDraw.Draw(cv); cx = W // 2
    brand = spec.brand.upper()
    spaced(d, cx, y0 + 40, brand, noto(22, b=True) if _has_kr(brand) else work(20), t.primary, sp=8)
    if _has_kr(spec.product_name):
        ctext(d, cx, y0 + 94, spec.product_name, noto(46, b=True), t.char)
    else:
        spaced(d, cx, y0 + 96, spec.product_name, ital(52), t.char, sp=4)
    spaced(d, cx, y0 + 168, spec.tagline_en, work(15), t.primary, sp=2)
    ctext(d, cx, y0 + 206, spec.tagline_ko, noto(20), t.soft)
    ctext(d, cx, y0 + 262, f"{spec.volume}  ·  {spec.price}", noto(15, b=True), t.soft)
    return cv


# ── 2. HOOK (problem) ────────────────────────────────────
def page_hook(spec, t, photo):
    H = 1120
    im = photo("model") or photo("hero") or photo("texture")
    if im:
        cv = fill(im, W, H, va=0.25).convert("RGBA")
    else:
        cv = bggrad(W, H, darken(t.primary, 0.55), darken(t.primary, 0.78))
    _fade_bottom(cv, H, darken(t.primary, 0.7), frac=0.5)
    d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 64, "WHY " + spec.brand.upper(), work(15), t.primary, sp=8)
    yb = H - 300
    ctext(d, cx, yb, spec.hook_top, noto(34), t.lts)
    ctext(d, cx, yb + 58, spec.hook_main, noto(52, b=True), t.light)
    d.line([(cx - 34, yb + 152), (cx + 34, yb + 152)], fill=lighten(t.primary, 0.4), width=2)
    ctext(d, cx, yb + 178, spec.hook_sub, noto(20), t.lts)
    return cv


# ── 3. SOLUTION (ingredient cards) ───────────────────────
def page_solution(spec, t, photo):
    ings = spec.ingredients[:4]
    H = 360 + len(ings) * 138 + 60; cv = _bg(t, H)
    d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 70, spec.solution_en, work(15), t.primary, sp=6)
    ctext(d, cx, 104, spec.solution_name, noto(40, b=True), t.char)
    ctext(d, cx, 168, "한 병에 담은 핵심 성분이 동시에 작용합니다.", noto(17), t.soft)
    yy = 240
    for ing in ings:
        card(d, 60, yy, W - 120, 120, line=t.cardline)
        d.ellipse([86, yy + 40, 126, yy + 80], outline=t.primary, width=2); spark(d, 106, yy + 60, 9, t.gold)
        kw = d.textlength(ing.name, font=noto(21, b=True)); lt(d, 150, yy + 28, ing.name, noto(21, b=True), t.char)
        if ing.tag:
            tw = d.textlength(ing.tag, font=noto(13, b=True))
            d.rounded_rectangle([150 + kw + 12, yy + 30, 150 + kw + 12 + tw + 20, yy + 56], 13, fill=t.hilite)
            lt(d, 150 + kw + 22, yy + 33, ing.tag, noto(13, b=True), t.char)
        lt(d, 150, yy + 66, ing.desc, noto(15), t.soft)
        if ing.pct:
            pct = ing.pct + "%"; pf = gl(26); pw = d.textlength(pct, font=pf)
            lt(d, W - 86 - pw, yy + 54, pct, pf, t.primary)
            lbl = "배합 함량"; lt(d, W - 86 - d.textlength(lbl, font=noto(11)), yy + 22, lbl, noto(11), t.gray)
        yy += 138
    return cv


# ── 4. CLINICAL (dark stats) ─────────────────────────────
def page_clinical(spec, t, photo):
    H = 980; cv = Image.new("RGBA", (W, H), t.dark + (255,)); d = ImageDraw.Draw(cv); cx = W // 2
    im = photo("closeup") or photo("texture") or photo("model")
    if im:
        rimg(cv, im, 60, 80, W - 120, 380, va=0.2); d = ImageDraw.Draw(cv)
    else:
        d.rounded_rectangle([60, 80, W - 60, 460], 20, fill=darken(t.primary, 0.5))
    lt(d, 60, 504, "CLINICAL TEST", work(16), t.darkp)
    lt(d, 60, 540, "속부터 확실하게", noto(38, b=True), t.light)
    lt(d, 60, 592, "채우는 효과", noto(38, b=True), t.light)
    lt(d, 60, 660, "피부 전문기관 인체적용시험으로 검증한 결과입니다.", noto(17), (210, 196, 200))
    stats = spec.clinical[:4] or []
    n = max(1, len(stats)); bw = (W - 120) // n
    for i, s in enumerate(stats):
        bx = 60 + i * bw + bw // 2
        nw = ctext(d, bx, 730, s.value, gl(54), lighten(t.primary, 0.4))
        d.text((bx + nw / 2 + 4, 744), "%", font=work(15), fill=t.darkp)
        ctext(d, bx, 808, s.label, noto(16, b=True), t.light)
        if s.sub: ctext(d, bx, 836, s.sub, noto(13), (190, 176, 180))
        if i < n - 1: d.line([(60 + (i + 1) * bw, 738), (60 + (i + 1) * bw, 826)], fill=(80, 66, 72), width=1)
    d.rounded_rectangle([60, 892, W - 60, 956], 16, outline=(86, 70, 76), width=2, fill=(46, 37, 41))
    ctext(d, cx, 912, "※ 인체적용시험 예시 — 실제 시험 결과로 교체하세요", noto(13), t.darkp)
    return cv


# ── 5. BENEFITS ──────────────────────────────────────────
def page_benefits(spec, t, photo):
    bens = spec.benefits[:4]
    H = 300 + len(bens) * 92 + 80; cv = _bg(t, H)
    d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "BENEFITS", work(15), t.primary)
    lt(d, 60, 102, "이렇게 달라집니다", noto(42, b=True), t.char)
    lt(d, 60, 172, "꾸준히 사용하면, 거울 앞이 즐거워집니다.", noto(17), t.soft)
    yy = 240
    for b in bens:
        card(d, 60, yy, W - 120, 80, fc=(255, 250, 251), line=t.cardline)
        spark(d, 100, yy + 40, 10, t.gold)
        lt(d, 132, yy + 16, b.lead, noto(18, b=True), t.char)
        lt(d, 132, yy + 46, b.sub, noto(14), t.soft)
        yy += 92
    return cv


# ── 6. HOW TO USE ────────────────────────────────────────
def page_howto(spec, t, photo):
    steps = spec.steps[:4]
    H = 280 + len(steps) * 108 + 80; cv = _bg(t, H)
    d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "HOW TO USE", work(15), t.primary)
    lt(d, 60, 102, "이렇게 사용하세요", noto(42, b=True), t.char)
    lt(d, 60, 172, "스킨케어 단계에 맞춰 발라주세요.", noto(17), t.soft)
    yy = 236
    for s in steps:
        card(d, 60, yy, W - 120, 94, line=t.cardline)
        d.ellipse([86, yy + 23, 150, yy + 71], outline=t.primary, width=2)
        ctext(d, 118, yy + 29, s.no, gl(28), t.primary)
        lt(d, 182, yy + 24, s.title, noto(21, b=True), t.char)
        lt(d, 182, yy + 58, s.desc, noto(15), t.soft)
        yy += 108
    return cv


# ── 7. CTA ───────────────────────────────────────────────
def page_cta(spec, t, photo):
    H = 1120; imgH = int(H * 0.66)
    cv = Image.new("RGBA", (W, H), darken(t.primary, 0.78) + (255,))
    im = photo("cta") or photo("model") or photo("hero")
    if im:
        p = fill(im, W, imgH, va=0.12).convert("RGBA")
        fd = np.zeros((imgH, W, 4), np.uint8); st = int(imgH * 0.55)
        for y in range(st, imgH):
            a = (y - st) / (imgH - st); fd[y, :, :3] = darken(t.primary, 0.78); fd[y, :, 3] = int(min(255, (a ** 1.15) * 300))
        p.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(p, (0, 0))
    d = ImageDraw.Draw(cv); cx = W // 2; y0 = imgH
    ctext(d, cx, y0 - 20, "피부는 기다려주지 않습니다", noto(24, b=True), t.light)
    cb = spec.brand.upper()
    spaced(d, cx, y0 + 40, cb, noto(24, b=True) if _has_kr(cb) else work(22), t.light, sp=8)
    ctext(d, cx, y0 + 96, spec.product_name_ko, noto(34, b=True), t.light)
    ctext(d, cx, y0 + 168, spec.cta_line, noto(20, b=True), t.lts)
    ctext(d, cx, y0 + 218, f"{spec.product_name}  ·  {spec.volume}  ·  {spec.price}", noto(15, b=True), t.lts)
    return cv


# registry: page key -> (renderer, filename)
PAGES = [
    ("hero",     page_hero),
    ("hook",     page_hook),
    ("solution", page_solution),
    ("clinical", page_clinical),
    ("benefits", page_benefits),
    ("howto",    page_howto),
    ("cta",      page_cta),
]
