#!/usr/bin/env python3
"""Build the site's logo/favicon SVGs from the brand source.
Usage: python3 make_assets.py <site_dir> <brand_source_dir>
Writes <site>/assets/*.svg and <site>/tools/_html/*.html (rendered to PNG by render.sh)."""
import os, sys
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SITE, BRAND_SRC = sys.argv[1], sys.argv[2]
ASSETS = os.path.join(SITE, "assets")
HTML = os.path.join(SITE, "tools", "_html")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(HTML, exist_ok=True)

sys.argv = [sys.argv[0], os.path.join(SITE, "tools", "_scratch")]
sys.path.insert(0, BRAND_SRC)
import gen2  # noqa: E402

FAST_T = next(c for c in gen2.CONCEPTS if c["key"] == "fast-t")
INK, ACC = gen2.INK, FAST_T["acc"]


def mark_inner(ink, dark):
    return gen2.icon_fast_t(ink, ACC, None, dark)


# ---- wordmark "tensamo" as outlines (Avenir Next Demi Bold Italic), em = 100 units
font = TTCollection("/System/Library/Fonts/Avenir Next.ttc").fonts[3]
gs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm
hmtx = font["hmtx"]
scale = 100.0 / upm
tracking = -0.02 * upm
x = 0.0
d_parts = []
for ch in "tensamo":
    gname = cmap[ord(ch)]
    pen = SVGPathPen(gs)
    gs[gname].draw(TransformPen(pen, (scale, 0, 0, -scale, x * scale, 0)))
    d_parts.append(pen.getCommands())
    x += hmtx[gname][0] + tracking
word_w = (x - tracking) * scale
asc = 70.0  # cap/ascender height used for layout (units of the 100-em)
WORD_D = " ".join(d_parts)
from fontTools.pens.boundsPen import BoundsPen
_bp = BoundsPen(gs)
_x = 0.0
for ch in "tensamo":
    gname = cmap[ord(ch)]
    gs[gname].draw(TransformPen(_bp, (scale, 0, 0, -scale, _x * scale, 0)))
    _x += hmtx[gname][0] + tracking
WORD_Y = (_bp.bounds[1], _bp.bounds[3])

# the mark's drawn box inside its 100x100 frame (fit() centres it with a 4-unit margin)
import re as _re
_m = _re.match(r'<g transform="translate\(([-\d.]+),([-\d.]+)\) scale\(([\d.]+)\)">', gen2.icon_fast_t(INK, ACC, None))
_k = float(_m.group(3))
# icon_fast_t's raw tiles span y 20..75 and fit() centres them vertically in the 100 box
MARK_Y = (50 - (75 - 20) * _k / 2, 50 + (75 - 20) * _k / 2)
MARK_X0 = 4.0  # the mark is width-limited, so it starts at fit()'s 4-unit margin


def lockup_svg(ink, dark):
    """Mark (in its 100 box) + wordmark; wordmark baseline aligned so x-height sits with the T."""
    mark_size = 100.0
    gap = 14.0
    wx = mark_size + gap
    # wordmark is drawn at 100 units per em; scale so it is ~62% of the mark box tall
    ws = 0.78
    base_y = 74.0
    total_w = wx + word_w * ws
    # tight vertical bounds: union of the mark's box and the wordmark's glyph box
    m_y0, m_y1 = MARK_Y
    top = min(m_y0, base_y + WORD_Y[0] * ws) - 1.5
    bot = max(m_y1, base_y + WORD_Y[1] * ws) + 1.5
    left = MARK_X0 - 1.5
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left:.1f} {top:.1f} {total_w-left+1.5:.1f} {bot-top:.1f}" role="img" aria-label="Tensamo">'
            f'<title>Tensamo</title>{mark_inner(ink, dark)}'
            f'<path transform="translate({wx:.1f},{base_y}) scale({ws})" d="{WORD_D}" fill="{ink}"/></svg>')


def mark_svg(ink, dark, bg=None, rx=0):
    bgr = f'<rect width="100" height="100" rx="{rx}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">{bgr}{mark_inner(ink, dark)}</svg>'


def favicon_svg():
    # mark at ~78% on an ink rounded square: readable on light and dark tabs
    inner = mark_inner("#FFFFFF", True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="{INK}"/>'
            f'<g transform="translate(11,11) scale(0.78)">{inner}</g></svg>')


open(os.path.join(ASSETS, "tensamo-lockup-white.svg"), "w").write(lockup_svg("#FFFFFF", True))
open(os.path.join(ASSETS, "tensamo-lockup.svg"), "w").write(lockup_svg(INK, False))
open(os.path.join(ASSETS, "tensamo-mark-white.svg"), "w").write(mark_svg("#FFFFFF", True))
open(os.path.join(ASSETS, "favicon.svg"), "w").write(favicon_svg())

# ---- raster sources (rendered by headless Chrome)
def page(body, w, h, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>*{{margin:0;padding:0}}html,body{{width:{w}px;height:{h}px;'
            f'background:{bg};overflow:hidden}}</style></head><body>{body}</body></html>')

fav = favicon_svg().replace("<svg ", '<svg width="{s}" height="{s}" ', 1)
for px in (16, 32, 48):
    open(os.path.join(HTML, f"icon-{px}.html"), "w").write(page(fav.format(s=px), px, px, "transparent"))
# apple-touch-icon: full-bleed square (iOS rounds the corners itself)
touch = (f'<svg width="180" height="180" viewBox="0 0 100 100"><rect width="100" height="100" fill="{INK}"/>'
         f'<g transform="translate(14,14) scale(0.72)">{mark_inner("#FFFFFF", True)}</g></svg>')
open(os.path.join(HTML, "apple-touch-icon.html"), "w").write(page(touch, 180, 180, INK))

# social card 1200x630
F = gen2.FONT
streak = (gen2.streak_bars(560, 1060, 470, 14, ACC, 1.0) + gen2.streak_bars(700, 1040, 430, 10, ACC, 0.5, n=6)
          + gen2.streak_bars(780, 1030, 508, 10, ACC, 0.35, n=5))
grid = "".join(f'<rect x="{c*30}" y="{r*30}" width="21" height="21" rx="5" fill="none" stroke="#fff" stroke-opacity="0.05"/>'
               for r in range(22) for c in range(41))
lock = lockup_svg("#FFFFFF", True).replace("<svg ", '<svg height="92" ', 1)
og = f'''<div style="position:relative;width:1200px;height:630px;overflow:hidden;background:radial-gradient(ellipse at 85% 75%, {ACC}50 0%, transparent 55%), {INK}">
<svg width="1200" height="630" style="position:absolute;left:0;top:0">{grid}{streak}</svg>
<div style="position:absolute;left:80px;top:84px">{lock}</div>
<div style="position:absolute;left:80px;top:250px;font:italic 600 92px {F};color:#fff;letter-spacing:-0.015em">Tensors in motion</div>
<div style="position:absolute;left:84px;top:372px;font:500 34px {F};color:#ffffffBF;line-height:1.35">Perception · Planning · Policy<br><b style="color:{ACC};font-weight:600">accelerated on silicon</b></div>
</div>'''
open(os.path.join(HTML, "og.html"), "w").write(page(og, 1200, 630, INK))
print(f"assets ok, wordmark width {word_w:.1f}")
