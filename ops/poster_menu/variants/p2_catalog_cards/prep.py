"""Prepare sharpened, exactly-sized product images for poster.html.
python3 prep.py  -> img/*.png   (sizes are device pixels at 1600 px poster width)
"""
import json, pathlib
import numpy as np
from PIL import Image, ImageFilter

A = pathlib.Path('/home/user/123/ops/poster_menu/assets')
OUT = pathlib.Path(__file__).resolve().parent / 'img'
OUT.mkdir(exist_ok=True)
BG = 254

# card photo regions (W, H) and inner fit box padding (x, top, bottom)
CARDS = json.loads((pathlib.Path(__file__).resolve().parent / 'cards.json').read_text())


def bbox(mask, min_count=4):
    rows = np.where(mask.sum(axis=1) >= min_count)[0]
    cols = np.where(mask.sum(axis=0) >= min_count)[0]
    return cols.min(), rows.min(), cols.max() + 1, rows.max() + 1


def sharpen(im):
    # gentle local-contrast ("clarity") + fine detail, applied at final size
    im = im.filter(ImageFilter.UnsharpMask(radius=7, percent=16, threshold=0))
    im = im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=85, threshold=2))
    return im


def padded(arr, pad, fade=160.0):
    """edge-replicate then fade to BG so shadows touching the border do not leave seams"""
    h, w, _ = arr.shape
    p = np.pad(arr.astype(np.float32), ((pad, pad), (pad, pad), (0, 0)), mode='edge')
    yy, xx = np.mgrid[0:h + 2 * pad, 0:w + 2 * pad]
    dy = np.maximum(np.maximum(pad - yy, yy - (h + pad - 1)), 0)
    dx = np.maximum(np.maximum(pad - xx, xx - (w + pad - 1)), 0)
    t = np.clip(np.maximum(dx, dy) / fade, 0, 1)[..., None]
    return p * (1 - t) + BG * t


def card(name, spec):
    W, H = spec['w'], spec['h']
    px, pt, pb = spec.get('px', 34), spec.get('pt', 28), spec.get('pb', 14)
    src = np.asarray(Image.open(A / f'p_{name}.png').convert('RGB'))
    x0, y0, x1, y1 = bbox(src.min(axis=2) < spec.get('thr', 236))
    bw, bh = x1 - x0, y1 - y0
    fw, fh = W - 2 * px, H - pt - pb
    s = min(fw / bw, fh / bh) * spec.get('zoom', 1.0)
    # placement of bbox inside region
    ox = (W - bw * s) / 2 + spec.get('dx', 0)
    oy = pt + (fh - bh * s) * spec.get('valign', 0.5) + spec.get('dy', 0)
    sx0, sy0 = x0 - ox / s, y0 - oy / s
    sw, sh = W / s, H / s
    pad = int(max(0, -sx0, -sy0, sx0 + sw - src.shape[1], sy0 + sh - src.shape[0])) + 8
    big = Image.fromarray(np.clip(padded(src, pad, spec.get('fade', 160.0)), 0, 255).astype(np.uint8)) if pad > 8 else Image.fromarray(src)
    off = pad if pad > 8 else 0
    box = (sx0 + off, sy0 + off, sx0 + off + sw, sy0 + off + sh)
    im = big.resize((W, H), Image.LANCZOS, box=box)
    im = sharpen(im)
    im.save(OUT / f'{name}.png', optimize=True)
    return dict(w=W, h=H, prod_w=round(bw * s), prod_h=round(bh * s))


def cutout(name, spec):
    src = Image.open(A / f'c_{name}.png').convert('RGBA')
    a = np.asarray(src)[:, :, 3]
    x0, y0, x1, y1 = bbox(a > 30)
    m = 6
    src = src.crop((x0 - m, y0 - m, x1 + m, y1 + m))
    Ht = spec['h']
    Wt = round(src.width * Ht / src.height)
    pm = src.convert('RGBa').resize((Wt, Ht), Image.LANCZOS).convert('RGBA')
    rgb = sharpen(pm.convert('RGB'))
    rgb.putalpha(pm.getchannel('A'))
    rgb.save(OUT / f'{name}_cut.png', optimize=True)
    return dict(w=Wt, h=Ht)


info = {}
for n, spec in CARDS.items():
    info[n] = cutout(n, spec) if spec.get('cut') else card(n, spec)
print(json.dumps(info))
