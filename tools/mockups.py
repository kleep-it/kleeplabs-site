#!/usr/bin/env python3
"""Mock-up images for design pages (panel round 3, item J).

Shirt designs: the artwork on a plain dark T-shirt. Travel designs: the artwork framed on a wall.
Output: img/m/<slug>.webp (480 x 560). Rebuilt only when the source image changes (hash in img/m/index.json).
Call make(slug, kind) from design_pages.py; kind = 'shirt' or 'travel'.
"""
import hashlib, json, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'img', 'm')
W, H = 480, 560
SHIRT = (29, 28, 31)
_idx = None
_tpl = {}


def _index():
    global _idx
    if _idx is None:
        p = os.path.join(OUT, 'index.json')
        _idx = json.load(open(p)) if os.path.exists(p) else {}
    return _idx


def save_index():
    if _idx is not None:
        os.makedirs(OUT, exist_ok=True)
        json.dump(_idx, open(os.path.join(OUT, 'index.json'), 'w'), sort_keys=True)


def _shirt_template():
    if 'shirt' in _tpl: return _tpl['shirt']
    S = 3
    bg = Image.new('RGB', (W * S, H * S), (238, 231, 219))
    d = ImageDraw.Draw(bg)
    # soft floor shadow
    sh = Image.new('L', (W * S, H * S), 0); ds = ImageDraw.Draw(sh)
    ds.ellipse([70 * S, 505 * S, 410 * S, 545 * S], fill=90)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * S))
    bg.paste((200, 190, 175), mask=sh)
    pts = [(170, 40), (205, 58), (240, 64), (275, 58), (310, 40),   # collar line
           (395, 78), (452, 160), (398, 196), (372, 170),            # right sleeve
           (372, 520), (108, 520),                                    # body
           (108, 170), (82, 196), (28, 160), (85, 78)]                # left sleeve
    d.polygon([(x * S, y * S) for x, y in pts], fill=SHIRT)
    d.arc([200 * S, 18 * S, 280 * S, 82 * S], 20, 160, fill=(48, 46, 50), width=5 * S)   # collar rib
    d.line([(372 * S, 172 * S), (372 * S, 516 * S)], fill=(22, 21, 24), width=2 * S)
    d.line([(108 * S, 172 * S), (108 * S, 516 * S)], fill=(22, 21, 24), width=2 * S)
    _tpl['shirt'] = bg.resize((W, H), Image.LANCZOS)
    return _tpl['shirt']


def _wall_template():
    if 'wall' in _tpl: return _tpl['wall']
    bg = Image.new('RGB', (W, H), (226, 218, 204))
    d = ImageDraw.Draw(bg)
    for y in range(H):   # gentle light from above
        c = int(236 - 18 * y / H)
        d.line([(0, y), (W, y)], fill=(c, c - 8, c - 22))
    d.rectangle([0, 470, W, H], fill=(150, 112, 78))   # sideboard
    d.rectangle([0, 466, W, 472], fill=(120, 88, 60))
    _tpl['wall'] = bg
    return _tpl['wall']


def make(slug, kind):
    src = os.path.join(ROOT, 'img', 'd', slug + '.webp')
    if not os.path.exists(src): return None
    h = hashlib.md5(open(src, 'rb').read()).hexdigest()[:10] + kind + '2'
    out = os.path.join(OUT, slug + '.webp')
    if _index().get(slug) == h and os.path.exists(out): return h[:10]
    art = Image.open(src).convert('RGB')
    if kind == 'shirt':
        im = _shirt_template().copy()
        a = art.resize((196, 248), Image.LANCZOS)
        # print only the ink: pixels close to the card's dark background become the shirt
        px = a.load(); m = Image.new('L', a.size, 0); mp = m.load()
        for y in range(a.size[1]):
            for x in range(a.size[0]):
                r, g, b = px[x, y]
                dd = abs(r - 27) + abs(g - 26) + abs(b - 29)
                mp[x, y] = 0 if dd < 18 else (255 if dd > 40 else int((dd - 18) * 255 / 22))
        im.paste(a, (142, 104), m)
    else:
        im = _wall_template().copy()
        a = art.resize((228, 289), Image.LANCZOS)
        fx, fy = 126, 70
        sh = Image.new('L', (W, H), 0)
        ImageDraw.Draw(sh).rectangle([fx - 8, fy + 2, fx + 228 + 36 + 8, fy + 289 + 36 + 14], fill=120)
        im.paste((150, 140, 125), mask=sh.filter(ImageFilter.GaussianBlur(10)))
        d = ImageDraw.Draw(im)
        d.rectangle([fx, fy, fx + 228 + 36, fy + 289 + 36], fill=(58, 42, 30))          # frame
        d.rectangle([fx + 8, fy + 8, fx + 228 + 28, fy + 289 + 28], fill=(246, 242, 234))  # mat
        im.paste(a, (fx + 18, fy + 18))
    os.makedirs(OUT, exist_ok=True)
    im.save(out, 'WEBP', quality=72)
    _index()[slug] = h
    return h[:10]
