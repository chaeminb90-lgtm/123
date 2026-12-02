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
FOOT = 3604            # footer top
ORANGE, DEEP, LIGHT, CREAM, INK, YEL = '#FD5D01', '#E04E00', '#FF7A2B', '#FFF4E6', '#3A1705', '#FFD24A'
AXL, AXR = 720, 880    # label axis: right-aligned labels end at AXL, left-aligned labels start at AXR
CXL, CXR = 430, 1170   # product centres for left / right items

ITEMS = [  # name, label, size (content px), nominal height used for the zig-zag rhythm
    ('yangzhi', '양쯔깐누', dict(h=600)),
    ('mochi', '수제 모찌', dict(w=540)),
    ('sando', '과일 산도', dict(w=640)),
    ('cut9', '9구 커팅과일', dict(w=680)),
    ('cupfruit', '컵과일', dict(w=580)),
    ('goguma', '군고구마', dict(w=690)),
]
HN = 520               # nominal product band height
LB = 140               # label block height (number row + name row)
GAP = 22
P = HN // 2 + LB // 2 + GAP

els = []


def glow(cx, cy, w, h, a=.9):
    els.append(f'<div class="glow" style="left:{round(cx - w / 2)}px;top:{round(cy - h / 2)}px;width:{round(w)}px;height:{round(h)}px;'
               f'background:radial-gradient(ellipse closest-side,rgba(255,255,255,{a}) 0%,rgba(255,255,255,{a * .55:.2f}) 45%,rgba(255,255,255,0) 100%)"></div>')


def put(name, size, cx, shelf):
    w, h = process(name, **size)
    x, y = round(cx - w / 2), shelf - h + 6        # sit 6px into the line so the base covers it
    glow(cx, shelf - h * .5, w * 1.35, h * 1.15)
    sw = round(w * 0.82)
    els.append(f'<div class="cs" style="left:{round(cx - sw / 2)}px;top:{shelf - 20}px;width:{sw}px;height:38px"></div>')
    els.append(f'<img class="pr" src="img/{name}.png" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">')
    return x, y, w, h


def line(x0, x1, y, dot_at):
    els.append(f'<div class="line" style="left:{x0}px;top:{y}px;width:{x1 - x0}px"></div>')
    els.append(f'<div class="dot" style="left:{dot_at - 5}px;top:{y - 4}px"></div>')


def label(n, text, cy, side, hero=False):
    """side='L' -> label sits left of centre, right-aligned at AXL; 'R' -> left-aligned at AXR"""
    cls = 'lab hero' if hero else 'lab'
    if side == 'L':
        pos = f'right:{W - (AXL - (80 if hero else 0))}px;align-items:flex-end'
        row = f'<div class="r1"><span class="dash"></span><span class="no">{n:02d}</span></div>'
    else:
        pos = f'left:{AXR}px;align-items:flex-start'
        row = f'<div class="r1"><span class="no">{n:02d}</span><span class="dash"></span></div>'
    hh = 190 if hero else LB
    els.append(f'<div class="{cls}" style="{pos};top:{round(cy - hh / 2)}px;height:{hh}px">{row}<div class="nm">{text}</div></div>')
    return round(cy - hh / 2), round(cy + hh / 2)


# hero: right side, label left
HT, HH = 644, 800
hero_shelf = HT + HH
glow(1060, 1040, 1250, 980, .95)
hx, hy, hw, hh = put('hwachae', dict(h=HH), 1095, hero_shelf)
line(640, W - 80, hero_shelf, 640)
c1 = HT + HH // 2 + 10
l1 = label(1, '과일화채', c1, 'L', hero=True)
print('hero', hx, hy, hw, hh, 'label01', l1)

t = max(l1[1] + 34, hero_shelf + 2 + 26 + LB // 2 - HN // 2)
t += 20
log = []
for i, (name, text, size) in enumerate(ITEMS):
    n = i + 2
    side_prod = 'L' if n % 2 == 0 else 'R'
    shelf = t + HN
    if side_prod == 'L':
        x, y, w, h = put(name, size, CXL, shelf)
        line(80, 780, shelf, 780)
        lb = label(n, text, t + HN // 2 + 6, 'R')
    else:
        x, y, w, h = put(name, size, CXR, shelf)
        line(820, W - 80, shelf, 820)
        lb = label(n, text, t + HN // 2 + 6, 'L')
    log.append((n, name, side_prod, 'img', x, y, w, h, 'shelf', shelf, 'label', lb))
    t += P
for r in log:
    print(*r)
print('last shelf', log[-1][9], 'footer', FOOT)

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
.abs,.line,.cs,.pr,.lab,.glow,.dot{{position:absolute}}
.wash{{position:absolute;left:0;top:0;width:{W}px;height:{FOOT}px;
  background:radial-gradient(ellipse 760px 560px at 800px 1110px,#fff 0%,rgba(255,255,255,.85) 38%,rgba(255,255,255,0) 100%)}}
.logo{{position:absolute;left:{800 - 100}px;top:54px;width:200px;height:{round(200 * 840 / 1080)}px}}
.hair{{position:absolute;height:2px;background:{ORANGE}}}
.dot{{position:absolute;width:10px;height:10px;border-radius:50%;background:{ORANGE}}}
.en{{position:absolute;left:0;width:{W}px;top:232px;text-align:center;font-family:'Playfair Display',serif;font-style:italic;
  font-weight:400;font-size:104px;line-height:1;color:{ORANGE};letter-spacing:.5px}}
.kr{{position:absolute;left:0;width:{W}px;top:338px;text-align:center;font-weight:700;font-size:150px;line-height:1.1;letter-spacing:-2px;color:{INK}}}
.sub{{position:absolute;left:0;width:{W}px;top:550px;display:flex;justify-content:center;align-items:center;gap:30px}}
.sub span.t{{font-weight:700;font-size:46px;line-height:1;letter-spacing:.34em;margin-right:-.34em;color:{INK}}}
.sub span.d{{display:block;width:64px;height:2px;background:{ORANGE}}}
.line{{height:2px;background:{ORANGE}}}
.dot{{width:10px;height:10px;border-radius:50%;background:{ORANGE}}}
.cs{{border-radius:50%;background:radial-gradient(ellipse closest-side,rgba(58,23,5,.36) 0%,rgba(58,23,5,.15) 50%,rgba(58,23,5,0) 100%)}}
.pr{{display:block;filter:drop-shadow(0 18px 22px rgba(90,38,8,.17)) drop-shadow(0 4px 5px rgba(90,38,8,.15))}}
.lab{{display:flex;flex-direction:column;justify-content:center;gap:14px;white-space:nowrap}}
.lab .r1{{display:flex;align-items:center;gap:18px}}
.lab .no{{font-family:'Playfair Display',serif;font-style:italic;font-weight:500;font-size:58px;line-height:1;color:{ORANGE};font-variant-numeric:lining-nums;font-feature-settings:'lnum' 1}}
.lab .dash{{display:block;width:56px;height:2px;background:{ORANGE}}}
.lab .nm{{font-weight:700;font-size:66px;line-height:1.05;letter-spacing:-1px;color:{INK}}}
.lab.hero .no{{font-size:76px}} .lab.hero .dash{{width:80px}} .lab.hero .nm{{font-size:88px}}
.foot{{position:absolute;left:0;top:{FOOT}px;width:{W}px;height:{H - FOOT}px;background:{ORANGE}}}
.foot .t{{position:absolute;left:0;width:{W}px;top:64px;text-align:center;font-weight:700;font-size:66px;line-height:1;color:#fff;letter-spacing:1px}}
.foot .ic{{position:absolute;left:{800 - 455}px;top:{H - FOOT - 70 - 150 + 15}px;width:120px;height:120px}}
.foot .pill{{position:absolute;left:{800 - 455 + 150}px;top:{H - FOOT - 70 - 150}px;width:760px;height:150px;border-radius:75px;background:{CREAM}}}
</style></head><body>
<div class="hair" style="left:80px;top:131px;width:{800 - 100 - 40 - 80}px"></div>
<div class="hair" style="left:{800 + 100 + 40}px;top:131px;width:{W - 80 - 940}px"></div>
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
