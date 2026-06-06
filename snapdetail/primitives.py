"""Low-level drawing primitives shared by all page renderers.

Fonts resolve in this order so the engine runs anywhere:
  1. bundled  snapdetail/fonts/*.ttf   (recommended for reproducible output)
  2. system fonts (Windows / macOS / Linux common paths)
  3. PIL default (last resort)
"""
from __future__ import annotations
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

_HERE = os.path.dirname(__file__)
_BUNDLED = os.path.join(_HERE, "fonts")
_SYS_DIRS = [
    r"C:\Windows\Fonts",
    "/usr/share/fonts", "/usr/local/share/fonts",
    os.path.expanduser("~/Library/Fonts"), "/Library/Fonts", "/System/Library/Fonts",
]

# Candidate filenames per logical font role.
_SERIF_KR = ["NotoSerifKR-VF.ttf", "NotoSerifKR.ttf", "NotoSerifCJKkr-Regular.otf",
             "NotoSerifCJK-Regular.ttc", "NotoSerifCJKkr-Regular.ttf",
             "malgun.ttf", "AppleSDGothicNeo.ttc", "NanumMyeongjo.ttf",
             "NotoSansKR-Regular.ttf", "NotoSansCJK-Regular.ttc", "NanumGothic.ttf"]
_SANS = ["WorkSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf",
         "Helvetica.ttc", "segoeuib.ttf"]
_SANS_R = ["WorkSans-Regular.ttf", "arial.ttf", "Arial.ttf", "DejaVuSans.ttf",
           "Helvetica.ttc", "segoeui.ttf"]
_DISPLAY = ["Italiana-Regular.ttf", "PlayfairDisplay-Regular.ttf",
            "GeorgiaItalic.ttf", "georgia.ttf", "DejaVuSerif.ttf"]


_SYS_INDEX = None


def _index_sys_dirs():
    """Build a filename -> path index once, recursing into system font dirs.

    Linux installs Noto CJK under nested dirs (e.g. .../opentype/noto/), so a
    flat lookup misses them; walking the tree makes the engine find fonts on
    Windows, macOS and Linux containers alike.
    """
    global _SYS_INDEX
    if _SYS_INDEX is None:
        _SYS_INDEX = {}
        for d in _SYS_DIRS:
            if not os.path.isdir(d):
                continue
            for root, _dirs, files in os.walk(d):
                for fn in files:
                    _SYS_INDEX.setdefault(fn, os.path.join(root, fn))
    return _SYS_INDEX


def _find(candidates):
    for name in candidates:
        p = os.path.join(_BUNDLED, name)
        if os.path.exists(p):
            return p
    idx = _index_sys_dirs()
    for name in candidates:
        if name in idx:
            return idx[name]
    return None


_SERIF_PATH = _find(_SERIF_KR)
_SANS_PATH = _find(_SANS)
_SANSR_PATH = _find(_SANS_R)
_DISP_PATH = _find(_DISPLAY) or _SERIF_PATH


def _ttf(path, size):
    if path is None:
        return ImageFont.load_default()
    return ImageFont.truetype(path, size)


def noto(s, b=False):
    f = _ttf(_SERIF_PATH, s)
    if b:
        try: f.set_variation_by_name("SemiBold")
        except Exception: pass
    return f


def gl(s):
    """Bold serif for numbers / statistics."""
    f = _ttf(_SERIF_PATH, s)
    try: f.set_variation_by_name("Bold")
    except Exception: pass
    return f


def work(s):  return _ttf(_SANS_PATH, s)
def workr(s): return _ttf(_SANSR_PATH, s)
def ital(s):  return _ttf(_DISP_PATH, s)


# ── geometry / text helpers ──
def fill(im, w, h, va=0.5):
    r = max(w / im.width, h / im.height)
    nw, nh = int(im.width * r + 1), int(im.height * r + 1)
    im = im.resize((nw, nh))
    x = (nw - w) // 2; y = int((nh - h) * va)
    return im.crop((x, y, x + w, y + h))


def ctext(d, cx, y, t, f, c):
    w = d.textlength(t, font=f); d.text((cx - w / 2, y), t, font=f, fill=c); return w


def lt(d, x, y, t, f, c):
    d.text((x, y), t, font=f, fill=c); return d.textlength(t, font=f)


def spaced(d, cx, y, t, f, c, sp=0, left=None):
    ws = [d.textlength(ch, font=f) for ch in t]
    tot = sum(ws) + sp * (len(t) - 1)
    x = left if left is not None else cx - tot / 2
    for ch, w in zip(t, ws):
        d.text((x, y), ch, font=f, fill=c); x += w + sp
    return tot


def bggrad(W, H, top, bot):
    bg = np.zeros((H, W, 3), np.uint8)
    for y in range(H):
        t = (y / H) ** 0.85
        for k in range(3):
            bg[y, :, k] = int(top[k] * (1 - t) + bot[k] * t)
    return Image.fromarray(bg).convert("RGBA")


def spark(d, x, y, s, c):
    d.polygon([(x, y - s), (x + s * .28, y - s * .28), (x + s, y), (x + s * .28, y + s * .28),
               (x, y + s), (x - s * .28, y + s * .28), (x - s, y), (x - s * .28, y - s * .28)], fill=c)


def card(d, x, y, w, h, fc=(255, 255, 255), line=(247, 222, 228)):
    d.rounded_rectangle([x, y, x + w, y + h], 20, fill=fc, outline=line, width=2)


def rimg(cv, im, x, y, w, h, va=0.5, rad=24):
    im = fill(im, w, h, va)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], rad, fill=255)
    cv.paste(im, (x, y), m)


def glowimg(cv, im, x, y, w, h, va=0.5, rad=24, glow=(255, 180, 200, 120)):
    g = Image.new("RGBA", cv.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle([x - 12, y - 12, x + w + 12, y + h + 12], rad + 6, fill=glow)
    cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(26)))
    rimg(cv, im, x, y, w, h, va, rad)


def lighten(c, f):
    return tuple(min(255, int(v + (255 - v) * f)) for v in c)


def darken(c, f):
    return tuple(max(0, int(v * (1 - f))) for v in c)
