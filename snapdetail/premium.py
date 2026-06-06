"""Premium page renderers — the richer template set.

Same contract as ``pages.py`` (each ``premium_*`` takes ``(spec, theme, photo)``
and returns a PIL RGBA canvas of width ``W``), but with the fuller layout
toolkit distilled from the hand-built VENE production builders: comparison
tables, clinical stat cards, survey bars, review cards, certification badges,
a full-ingredient list, FAQ and a spec table. All of these render from data
alone — no model photo required — so the free/offline tier already looks
production-grade. Photo-heavy pages still degrade gracefully to gradients.
"""
from __future__ import annotations
import numpy as np
from PIL import Image, ImageDraw
from .primitives import (noto, gl, work, ital, ctext, lt, spaced, bggrad,
                         spark, card, fill, lighten, darken)

W = 860


def _has_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


def _bg(t, H):
    return bggrad(W, H, t.bg_top, t.bg_bot)


def _wrap(d, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) <= maxw:
            cur += ch
        else:
            lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return lines or [""]


# ── premium toolkit (theme-driven) ───────────────────────
def wmark(d, txt, t, y=140):
    d.text((30, y), txt, font=gl(118), fill=lighten(t.primary, 0.88))


def lhead(d, x, y, eng, line1, line2, sub, t, hi=None, sz=42):
    lt(d, x, y, eng, work(15), t.primary)
    yy = y + 30
    if hi and hi in line1:
        pre, post = line1.split(hi, 1)
        cxp = x
        if pre:
            cxp += lt(d, x, yy + 6, pre, noto(sz, b=True), t.char)
        hw = d.textlength(hi, font=noto(sz, b=True))
        d.rounded_rectangle([cxp - 4, yy + 6, cxp + hw + 10, yy + sz + 14], 8, fill=t.hilite)
        lt(d, cxp + 3, yy + 6, hi, noto(sz, b=True), t.char); cxp += hw + 10
        if post:
            lt(d, cxp + 6, yy + 6, post, noto(sz, b=True), t.char)
    else:
        lt(d, x, yy + 6, line1, noto(sz, b=True), t.char)
    yy += sz + 18
    if line2:
        lt(d, x, yy, line2, noto(sz, b=True), t.char); yy += sz + 14
    if sub:
        for s in sub:
            lt(d, x, yy, s, noto(18), t.soft); yy += 34
    return yy


def numcard(d, y, stats, t, h=210):
    card(d, 60, y, W - 120, h, line=t.cardline)
    bw = (W - 120) // max(1, len(stats))
    for i, s in enumerate(stats):
        bx = 60 + i * bw + bw // 2
        nw = ctext(d, bx, y + 30, s.value, gl(56), t.primary)
        d.text((bx + nw / 2 + 5, y + 44), "%", font=work(17), fill=t.accent)
        d.line([(bx - 48, y + 118), (bx + 48, y + 118)], fill=t.accent, width=1)
        ctext(d, bx, y + 130, s.label, noto(18, b=True), t.char)
        if s.sub:
            ctext(d, bx, y + 162, s.sub, noto(14), t.gray)
        if i < len(stats) - 1:
            d.line([(60 + (i + 1) * bw, y + 28), (60 + (i + 1) * bw, y + 108)],
                   fill=lighten(t.primary, 0.8), width=1)
    return y + h


def benefitlist(d, y, head, items, t):
    n = len(items); ch = 70 + n * 64 + 10
    card(d, 60, y, W - 120, ch, fc=t.light, line=t.cardline)
    lt(d, 96, y + 24, head, noto(18, b=True), t.primary)
    yy = y + 72
    for lead, sub in items:
        spark(d, 108, yy + 11, 9, t.gold)
        lt(d, 134, yy, lead, noto(17, b=True), t.char)
        lt(d, 134, yy + 28, sub, noto(14), t.soft); yy += 64
    return y + ch


def surveyrow(d, x, y, w, label, pct, t):
    lt(d, x, y, label, noto(18, b=True), t.char)
    pn = f"{pct}%"; pw = d.textlength(pn, font=gl(24))
    lt(d, x + w - pw, y - 4, pn, gl(24), t.primary)
    by = y + 34
    d.rounded_rectangle([x, by, x + w, by + 16], 8, fill=lighten(t.primary, 0.82))
    fw = int(w * pct / 100)
    d.rounded_rectangle([x, by, x + fw, by + 16], 8, fill=t.primary)
    d.ellipse([x + fw - 8, by, x + fw + 8, by + 16], fill=t.accent)


def reviewcard(d, x, y, w, h, name, skin, lines, t):
    card(d, x, y, w, h, line=t.cardline)
    for i in range(5):
        spark(d, x + 32 + i * 26, y + 32, 10, t.gold)
    lt(d, x + 22, y + 54, name, noto(17, b=True), t.char)
    lt(d, x + 22 + d.textlength(name, font=noto(17, b=True)) + 12, y + 58, skin, noto(13), t.gray)
    yy = y + 92
    for ln in lines:
        lt(d, x + 22, yy, ln, noto(15), t.soft); yy += 30


def certbadge(d, cx, cy, r, eng, kor, t):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=t.primary, width=2, fill=t.light)
    d.ellipse([cx - r + 11, cy - r + 11, cx + r - 11, cy + r - 11], outline=lighten(t.primary, 0.6), width=1)
    spark(d, cx, cy - 34, 9, t.gold)
    ctext(d, cx, cy - 12, eng, work(12), t.primary)
    ctext(d, cx, cy + 14, kor, noto(15, b=True), t.char)
    d.line([(cx - 30, cy + 44), (cx + 30, cy + 44)], fill=lighten(t.gold, 0.3), width=1)


def _fade(canvas, H, color, frac=0.5):
    ov = np.zeros((H, W, 4), np.uint8); st = int(H * (1 - frac))
    for y in range(st, H):
        a = (y - st) / (H - st); ov[y, :, :3] = color; ov[y, :, 3] = int(min(246, (a ** 0.8) * 340))
    canvas.alpha_composite(Image.fromarray(ov))


# ── premium pages ────────────────────────────────────────
def premium_hero(spec, t, photo):
    H = 1120; imgH = int(H * 0.60); cv = _bg(t, H)
    im = photo("hero") or photo("model")
    if im:
        p = fill(im, W, imgH, va=0.2).convert("RGBA")
        fd = np.zeros((imgH, W, 4), np.uint8); st = int(imgH * 0.88)
        for y in range(st, imgH):
            a = (y - st) / (imgH - st); fd[y, :, :3] = t.bg_top; fd[y, :, 3] = int((a ** 1.3) * 255)
        p.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(p, (0, 0))
        y0 = imgH
    else:
        y0 = int(H * 0.32)
    d = ImageDraw.Draw(cv); cx = W // 2
    brand = spec.brand.upper()
    spaced(d, cx, y0 + 30, brand, noto(22, b=True) if _has_kr(brand) else work(20), t.primary, sp=8)
    if _has_kr(spec.product_name):
        ctext(d, cx, y0 + 84, spec.product_name, noto(46, b=True), t.char)
    else:
        spaced(d, cx, y0 + 86, spec.product_name, ital(52), t.char, sp=4)
    d.line([(cx - 30, y0 + 162), (cx + 30, y0 + 162)], fill=t.accent, width=2)
    spaced(d, cx, y0 + 182, spec.tagline_en, work(14), t.primary, sp=2)
    ctext(d, cx, y0 + 218, spec.tagline_ko, noto(20), t.soft)
    ctext(d, cx, y0 + 276, f"{spec.volume}  ·  {spec.price}", noto(15, b=True), t.soft)
    return cv


def premium_problem(spec, t, photo):
    H = 1120
    im = photo("model") or photo("hero")
    if im:
        cv = fill(im, W, H, va=0.25).convert("RGBA")
    else:
        cv = bggrad(W, H, darken(t.primary, 0.55), darken(t.primary, 0.78))
    _fade(cv, H, darken(t.primary, 0.7), frac=0.55)
    d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 64, "WHY " + spec.brand.upper(), work(15), lighten(t.primary, 0.4), sp=8)
    yb = H - 300
    ctext(d, cx, yb, spec.hook_top, noto(34), t.lts)
    ctext(d, cx, yb + 58, spec.hook_main, noto(52, b=True), t.light)
    d.line([(cx - 34, yb + 152), (cx + 34, yb + 152)], fill=lighten(t.primary, 0.4), width=2)
    ctext(d, cx, yb + 178, spec.hook_sub, noto(20), t.lts)
    return cv


def premium_solution(spec, t, photo):
    ings = spec.ingredients[:4]
    H = 300 + len(ings) * 138 + 60; cv = _bg(t, H)
    d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 72, spec.solution_en, work(15), t.primary, sp=6)
    ctext(d, cx, 106, spec.solution_name, noto(40, b=True), t.char)
    ctext(d, cx, 170, "한 병에 담은 핵심 성분이 동시에 작용합니다.", noto(17), t.soft)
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
            pct = ing.pct + "%"; pw = d.textlength(pct, font=gl(26))
            lt(d, W - 86 - pw, yy + 54, pct, gl(26), t.primary)
            lbl = "배합 함량"; lt(d, W - 86 - d.textlength(lbl, font=noto(11)), yy + 22, lbl, noto(11), t.gray)
        yy += 138
    return cv


def premium_clinical(spec, t, photo):
    stats = spec.clinical[:4]
    bens = [(b.lead, b.sub) for b in spec.benefits[:3]]
    H = 320 + 210 + (70 + len(bens) * 64 + 10) + 80
    cv = _bg(t, H); d = ImageDraw.Draw(cv); cx = W // 2
    wmark(d, "CLINICAL", t, y=150)
    spaced(d, cx, 72, "CLINICAL TEST", work(15), t.primary, sp=4)
    ctext(d, cx, 106, "속부터 확실하게 채우는 효과", noto(36, b=True), t.char)
    ctext(d, cx, 166, "피부 전문기관 인체적용시험으로 검증한 결과입니다.", noto(16), t.soft)
    ny = numcard(d, 230, stats, t)
    ctext(d, cx, ny + 14, "※ 인체적용시험 예시 — 실제 시험 결과로 교체하세요", noto(12), t.gray)
    if bens:
        benefitlist(d, ny + 48, "이렇게 달라집니다", bens, t)
    return cv


def premium_compare(spec, t, photo):
    rows = spec.compare[:7]
    if not rows:
        return None
    rh = 92; top = 250; box_h = len(rows) * rh + 64
    H = top + box_h + 70; cv = _bg(t, H); d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 70, "WHY " + spec.brand.upper(), work(14), t.primary, sp=6)
    ctext(d, cx, 104, "무엇이 다를까요?", noto(40, b=True), t.char)
    ctext(d, cx, 168, f"일반 제품과 {spec.brand} {spec.product_name_ko}을 비교했습니다", noto(16), t.soft)
    bx0, bx1 = 300, 560; ours_cx = (bx0 + bx1) // 2; theirs_cx = 700
    d.rounded_rectangle([bx0, top, bx1, top + box_h], 18, fill=lighten(t.primary, 0.9), outline=t.primary, width=2)
    ctext(d, ours_cx, top + 18, f"{spec.brand}", noto(15, b=True), t.primary)
    ctext(d, theirs_cx, top + 20, "일반 제품", noto(14), t.gray)
    yy = top + 64
    for c in rows:
        lt(d, 60, yy + rh // 2 - 12, c.label, noto(16, b=True), t.char)
        for ln_i, ln in enumerate(_wrap(d, c.ours, noto(15, b=True), bx1 - bx0 - 28)[:2]):
            ctext(d, ours_cx, yy + rh // 2 - 12 + ln_i * 24, ln, noto(15, b=True), t.char)
        for ln_i, ln in enumerate(_wrap(d, c.theirs, noto(14), 180)[:2]):
            ctext(d, theirs_cx, yy + rh // 2 - 10 + ln_i * 22, ln, noto(14), t.gray)
        if c is not rows[-1]:
            d.line([(80, yy + rh), (W - 80, yy + rh)], fill=lighten(t.primary, 0.86), width=1)
        yy += rh
    return cv


def premium_survey(spec, t, photo):
    rows = spec.survey[:6]
    if not rows:
        return None
    H = 240 + len(rows) * 80 + 60; cv = _bg(t, H); d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "CUSTOMER SURVEY", work(15), t.primary)
    lt(d, 60, 102, "써본 사람들이 답했습니다", noto(40, b=True), t.char)
    lt(d, 60, 172, "실사용 고객 만족도 설문 결과입니다.", noto(16), t.soft)
    yy = 236
    for s in rows:
        try:
            pct = int(float(s.value))
        except ValueError:
            pct = 0
        surveyrow(d, 60, yy, W - 120, s.label, pct, t)
        yy += 80
    return cv


def premium_reviews(spec, t, photo):
    rv = spec.reviews[:4]
    if not rv:
        return None
    heights = [92 + len(r.lines) * 30 + 16 for r in rv]
    H = 230 + sum(heights) + (len(rv) - 1) * 16 + 60
    cv = _bg(t, H); d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "REAL REVIEWS", work(15), t.primary)
    lt(d, 60, 102, "먼저 써본 분들의 이야기", noto(40, b=True), t.char)
    yy = 196
    for r, h in zip(rv, heights):
        reviewcard(d, 60, yy, W - 120, h, r.name, r.skin, r.lines, t)
        yy += h + 16
    return cv


def premium_cert(spec, t, photo):
    cs = spec.certs[:4]
    if not cs:
        return None
    H = 520; cv = _bg(t, H); d = ImageDraw.Draw(cv); cx = W // 2
    spaced(d, cx, 78, "CERTIFICATIONS", work(15), t.primary, sp=4)
    ctext(d, cx, 112, "믿을 수 있는 검증", noto(38, b=True), t.char)
    ctext(d, cx, 172, "까다로운 기준을 통과했습니다.", noto(16), t.soft)
    n = len(cs); gap = (W - 120) // n
    for i, c in enumerate(cs):
        bx = 60 + i * gap + gap // 2
        certbadge(d, bx, 330, 70, c.eng, c.kor, t)
    return cv


def premium_howto(spec, t, photo):
    steps = spec.steps[:4]
    H = 280 + len(steps) * 108 + 80; cv = _bg(t, H); d = ImageDraw.Draw(cv)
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


def premium_ingredients(spec, t, photo):
    ings = spec.ingredients_full[:8] or spec.ingredients[:8]
    H = 240 + len(ings) * 74 + 60; cv = _bg(t, H); d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "FULL INGREDIENTS", work(15), t.primary)
    lt(d, 60, 102, "전성분 공개", noto(40, b=True), t.char)
    lt(d, 60, 172, "무엇이 들었는지 투명하게 공개합니다.", noto(16), t.soft)
    yy = 236
    for ing in ings:
        nw = lt(d, 60, yy + 8, ing.name, noto(18, b=True), t.char)
        if ing.tag:
            tw = d.textlength(ing.tag, font=noto(12, b=True))
            d.rounded_rectangle([60 + nw + 12, yy + 9, 60 + nw + 12 + tw + 18, yy + 33], 12, fill=t.hilite)
            lt(d, 60 + nw + 21, yy + 11, ing.tag, noto(12, b=True), t.char)
        if ing.desc:
            lt(d, 60, yy + 40, ing.desc, noto(13), t.gray)
        if ing.pct:
            pct = ing.pct + "%"; pw = d.textlength(pct, font=gl(22))
            lt(d, W - 60 - pw, yy + 12, pct, gl(22), t.primary)
        d.line([(60, yy + 60), (W - 60, yy + 60)], fill=lighten(t.primary, 0.85), width=1)
        yy += 74
    return cv


def premium_faq(spec, t, photo):
    fs = spec.faqs[:6]
    if not fs:
        return None
    blocks = []
    for f in fs:
        from .primitives import noto as _n
        alines = _wrap(ImageDraw.Draw(Image.new("RGB", (10, 10))), f.a, noto(14), W - 200)[:3]
        blocks.append((f.q, alines, 60 + len(alines) * 26 + 24))
    H = 200 + sum(b[2] + 14 for b in blocks) + 50; cv = _bg(t, H); d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "FAQ", work(15), t.primary)
    lt(d, 60, 102, "자주 묻는 질문", noto(40, b=True), t.char)
    yy = 192
    for q, alines, bh in blocks:
        card(d, 60, yy, W - 120, bh, fc=t.light, line=t.cardline)
        d.ellipse([84, yy + 22, 120, yy + 58], fill=t.primary)
        ctext(d, 102, yy + 29, "Q", noto(18, b=True), t.white)
        lt(d, 140, yy + 24, q, noto(17, b=True), t.char)
        ay = yy + 60
        for ln in alines:
            lt(d, 140, ay, ln, noto(14), t.soft); ay += 26
        yy += bh + 14
    return cv


def premium_spec(spec, t, photo):
    rows = spec.spec_rows[:8]
    if not rows:
        return None
    th = len(rows) * 64 + 24; H = 220 + th + 70; cv = _bg(t, H); d = ImageDraw.Draw(cv)
    lt(d, 60, 72, "PRODUCT INFO", work(15), t.primary)
    lt(d, 60, 102, "제품 정보", noto(40, b=True), t.char)
    yy = 190; card(d, 60, yy, W - 120, th, fc=t.white, line=t.cardline); yy += 18
    for row in rows:
        label = row[0] if len(row) > 0 else ""
        value = row[1] if len(row) > 1 else ""
        lt(d, 96, yy + 8, label, noto(15, b=True), t.gray)
        vw = d.textlength(value, font=noto(15)); lt(d, W - 96 - vw, yy + 8, value, noto(15), t.char)
        if row is not rows[-1]:
            d.line([(96, yy + 48), (W - 96, yy + 48)], fill=lighten(t.primary, 0.88), width=1)
        yy += 64
    return cv


def premium_cta(spec, t, photo):
    H = 1120; imgH = int(H * 0.64)
    cv = Image.new("RGBA", (W, H), darken(t.primary, 0.78) + (255,))
    im = photo("cta") or photo("model") or photo("hero")
    if im:
        p = fill(im, W, imgH, va=0.12).convert("RGBA")
        fd = np.zeros((imgH, W, 4), np.uint8); st = int(imgH * 0.55)
        for y in range(st, imgH):
            a = (y - st) / (imgH - st); fd[y, :, :3] = darken(t.primary, 0.78); fd[y, :, 3] = int(min(255, (a ** 1.15) * 300))
        p.alpha_composite(Image.fromarray(fd)); cv.alpha_composite(p, (0, 0))
    d = ImageDraw.Draw(cv); cx = W // 2; y0 = imgH
    ctext(d, cx, y0 - 16, "오늘의 선택이, 내일의 피부", noto(22, b=True), t.light)
    cb = spec.brand.upper()
    spaced(d, cx, y0 + 44, cb, noto(24, b=True) if _has_kr(cb) else work(22), t.light, sp=8)
    ctext(d, cx, y0 + 100, spec.product_name_ko, noto(34, b=True), t.light)
    ctext(d, cx, y0 + 170, spec.cta_line, noto(20, b=True), t.lts)
    ctext(d, cx, y0 + 220, f"{spec.volume}  ·  {spec.price}", noto(15, b=True), t.lts)
    return cv


PREMIUM_PAGES = [
    ("hero",        premium_hero),
    ("problem",     premium_problem),
    ("solution",    premium_solution),
    ("clinical",    premium_clinical),
    ("compare",     premium_compare),
    ("survey",      premium_survey),
    ("reviews",     premium_reviews),
    ("cert",        premium_cert),
    ("howto",       premium_howto),
    ("ingredients", premium_ingredients),
    ("faq",         premium_faq),
    ("spec",        premium_spec),
    ("cta",         premium_cta),
]
