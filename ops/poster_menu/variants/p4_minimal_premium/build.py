"""p4 minimal premium: preprocess cut-outs (crop, clean alpha, Lanczos resize to exact display size, sharpen)
and write poster.html with every product bottom-aligned on its shelf line.
python3 build.py   (then: node ../../render.js .)"""
import json, pathlib
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

HERE = pathlib.Path(__file__).resolve().parent
A = pathlib.Path('/home/user/123/ops/poster_menu/assets')
IMG = HERE / 'img'; IMG.mkdir(exist_ok=True)
F = 'file:///home/user/123/ads_meta/fonts/'

ALPHA_THR = {'goguma': 48}


def blur(ch, r):
    return np.asarray(Image.fromarray(np.clip(ch, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)


def process(name, w=None, h=None):
    src = np.asarray(Image.open(A / f'c_{name}.png').convert('RGBA')).astype(np.float32)
    thr = ALPHA_THR.get(name, 22)
    a = np.clip((src[..., 3] - thr) * 255 / (242 - thr), 0, 255)
    ys, xs = np.nonzero(a > 0)
    pad = 8
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, a.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, a.shape[1])
    rgb = src[y0:y1, x0:x1, :3]; a = a[y0:y1, x0:x1]
    # bleed opaque colour outward so resize + sharpen never pull in the (light/grey) transparent colour
    wgt = a / 255.0
    fill = rgb.copy()
    for r in (3, 10, 30):
        bw = blur(wgt * 255, r)
        bl = np.stack([blur(rgb[..., c] * wgt, r) for c in range(3)], -1) / np.maximum(bw[..., None], 1e-3) * 1.0
        bl = bl * 1.0
        m = (bw > 2)[..., None]
        fill = np.where((wgt[..., None] < 0.98) & m, wgt[..., None] * rgb + (1 - wgt[..., None]) * bl, fill)
    ch, cw = a.shape
    if w is None:
        w = round(h * cw / ch)
    h = round(w * ch / cw)
    im = Image.fromarray(np.clip(fill, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)
    al = Image.fromarray(a.astype(np.uint8)).resize((w, h), Image.LANCZOS)
    # detail: fine unsharp + mid "clarity" + gentle colour/contrast
    im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=85, threshold=1))
    im = im.filter(ImageFilter.UnsharpMask(radius=7, percent=22, threshold=0))
    im = ImageEnhance.Color(im).enhance(1.07)
    im = ImageEnhance.Contrast(im).enhance(1.03)
    out = im.convert('RGBA'); out.putalpha(al)
    out.save(IMG / f'{name}.png', optimize=False)
    return w, h


# ---------------- layout ----------------
W, H = 1600, 4000
FOOT = 3590            # footer top
ORANGE, DEEP, LIGHT, CREAM, INK, YEL = '#FD5D01', '#E04E00', '#FF7A2B', '#FFF4E6', '#3A1705', '#FFD24A'

HERO = ('hwachae', '과일화채', dict(h=800))
ROWS = [
    [('yangzhi', '양쯔깐누', dict(h=560)), ('mochi', '수제 모찌', dict(w=560))],
    [('sando', '과일 산도', dict(w=630)), ('cut9', '9구 커팅과일', dict(w=670))],
    [('cupfruit', '컵과일', dict(w=580)), ('goguma', '군고구마', dict(w=670))],
]
COLX = [420, 1180]

els = []
num = 1


DIM = {}


def product(name, label, size, cx, shelf, n, hero=False):
    w, h = DIM[name] if name in DIM else process(name, **size)
    x, y = round(cx - w / 2), shelf - h + 6        # sit 6px into the line so the base covers it
    sw = round(w * 0.80)
    els.append(f'<div class="cs" style="left:{round(cx - sw / 2)}px;top:{shelf - 22}px;width:{sw}px;height:40px"></div>')
    els.append(f'<img class="pr{" hero" if hero else ""}" src="img/{name}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">')
    cls = 'lab hero-lab' if hero else 'lab'
    els.append(f'<div class="{cls}" style="left:{cx - 400}px;top:{shelf + (26 if hero else 22)}px">'
               f'<span class="no">{n:02d}</span><span class="dash"></span><span class="nm">{label}</span></div>')
    return w, h


# hero
HERO_SHELF = 1488
els.append(f'<div class="line" style="top:{HERO_SHELF}px"></div>')
product(*HERO, cx=800, shelf=HERO_SHELF, n=1, hero=True)

top = HERO_SHELF + 26 + 80 + 46
n = 2
for row in ROWS:
    # place: shelf = top + tallest
    dims = [process(nm, **sz) for nm, lb, sz in row]
    DIM.update({nm: d for (nm, lb, sz), d in zip(row, dims)})
    shelf = top + max(d[1] for d in dims)
    els.append(f'<div class="line" style="top:{shelf}px"></div>')
    for (nm, lb, sz), cx in zip(row, COLX):
        product(nm, lb, sz, cx, shelf, n); n += 1
    top = shelf + 22 + 74 + 42
print('last row label bottom', top - 42, 'footer', FOOT)

phone = ('M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57'
         '.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 '
         '2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z')

html = f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>하복당 메뉴 포스터</title>
<link rel="stylesheet" href="{F}playfair-display/400.css"><link rel="stylesheet" href="{F}playfair-display/400-italic.css">
<link rel="stylesheet" href="{F}playfair-display/500-italic.css"><link rel="stylesheet" href="{F}playfair-display/600.css">
<link rel="stylesheet" href="{F}gowun-batang/400.css"><link rel="stylesheet" href="{F}gowun-batang/700.css">
<style>
@font-face{{font-family:'Pretendard';src:url({F}PretendardVariable.ttf);font-weight:100 950}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;background:{CREAM}}}
body{{position:relative;font-family:'Gowun Batang',serif;color:{INK}}}
.abs,.line,.cs,.pr,.lab{{position:absolute}}
.wash{{position:absolute;left:0;top:0;width:{W}px;height:{FOOT}px;
  background:radial-gradient(ellipse 760px 560px at 800px 1110px,#fff 0%,rgba(255,255,255,.85) 38%,rgba(255,255,255,0) 100%)}}
.logo{{position:absolute;left:{800 - 100}px;top:62px;width:200px;height:{round(200 * 840 / 1080)}px}}
.hair{{position:absolute;height:2px;background:{ORANGE}}}
.dot{{position:absolute;width:10px;height:10px;border-radius:50%;background:{ORANGE}}}
.en{{position:absolute;left:0;width:{W}px;top:238px;text-align:center;font-family:'Playfair Display',serif;font-style:italic;
  font-weight:400;font-size:104px;line-height:1;color:{ORANGE};letter-spacing:.5px}}
.kr{{position:absolute;left:0;width:{W}px;top:350px;text-align:center;font-weight:700;font-size:150px;line-height:1.1;letter-spacing:-2px;color:{INK}}}
.sub{{position:absolute;left:0;width:{W}px;top:566px;display:flex;justify-content:center;align-items:center;gap:30px}}
.sub span.t{{font-weight:700;font-size:46px;line-height:1;letter-spacing:.34em;margin-right:-.34em;color:{INK}}}
.sub span.d{{display:block;width:64px;height:2px;background:{ORANGE}}}
.line{{left:80px;width:{W - 160}px;height:2px;background:{ORANGE}}}
.cs{{border-radius:50%;background:radial-gradient(ellipse at center,rgba(58,23,5,.34) 0%,rgba(58,23,5,.14) 45%,rgba(58,23,5,0) 72%)}}
.pr{{display:block;filter:drop-shadow(0 16px 20px rgba(90,38,8,.18)) drop-shadow(0 4px 5px rgba(90,38,8,.16))}}
.lab{{width:800px;display:flex;justify-content:center;align-items:center;gap:18px;height:74px}}
.lab .no{{font-family:'Playfair Display',serif;font-style:italic;font-weight:500;font-size:46px;line-height:1;color:{ORANGE};padding-top:4px}}
.lab .dash{{display:block;width:40px;height:2px;background:{ORANGE}}}
.lab .nm{{font-weight:700;font-size:58px;line-height:1;letter-spacing:-.5px;color:{INK}}}
.hero-lab .nm{{font-size:68px}} .hero-lab .no{{font-size:52px}} .hero-lab .dash{{width:52px}}
.foot{{position:absolute;left:0;top:{FOOT}px;width:{W}px;height:{H - FOOT}px;background:{ORANGE}}}
.foot .t{{position:absolute;left:0;width:{W}px;top:64px;text-align:center;font-weight:700;font-size:66px;line-height:1;color:#fff;letter-spacing:1px}}
.foot .ic{{position:absolute;left:{800 - 455}px;top:{H - FOOT - 70 - 150 + 15}px;width:120px;height:120px}}
.foot .pill{{position:absolute;left:{800 - 455 + 150}px;top:{H - FOOT - 70 - 150}px;width:760px;height:150px;border-radius:75px;background:{CREAM}}}
</style></head><body>
<div class="wash"></div>
<div class="hair" style="left:80px;top:139px;width:{800 - 100 - 40 - 80}px"></div>
<div class="hair" style="left:{800 + 100 + 40}px;top:139px;width:{W - 80 - 940}px"></div>
<img class="logo" src="file://{A}/logo_o_4x.png">
<div class="en">FRUIT &amp; DESSERT</div>
<div class="kr">오늘도 과일은?</div>
<div class="sub"><span class="d"></span><span class="t">생과일 디저트 전문점</span><span class="d"></span></div>
{chr(10).join(els)}
<div class="foot"><div class="t">단체주문 · 포장 문의</div>
<svg class="ic" viewBox="0 0 24 24"><path fill="#fff" d="{phone}"/></svg><div class="pill"></div></div>
</body></html>'''
(HERE / 'poster.html').write_text(html, encoding='utf-8')
print('ok')
