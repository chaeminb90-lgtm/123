"""Pre-scale the hi-res cut-outs to their exact on-poster size (LANCZOS, premultiplied alpha)
and add a gentle unsharp mask + vibrance so the food reads crisp and real at 1:1.
python3 prep.py  -> writes img/<name>_<size>.png
"""
import pathlib, sys
from PIL import Image, ImageFilter, ImageEnhance

A = pathlib.Path('/home/user/123/ops/poster_menu/assets')
OUT = pathlib.Path(__file__).resolve().parent / 'img'
OUT.mkdir(exist_ok=True)
SIZES = {  # name: on-poster px (square box)
    'hwachae': 900, 'yangzhi': 600, 'mochi': 600, 'sando': 620,
    'cut9': 640, 'cupfruit': 600, 'goguma': 650,
}
if len(sys.argv) > 1:
    for kv in sys.argv[1:]:
        k, v = kv.split('='); SIZES[k] = int(v)

for name, s in SIZES.items():
    im = Image.open(A / f'c_{name}.png').convert('RGBA')
    im = im.resize((s, s), Image.LANCZOS)
    rgb, a = im.convert('RGB'), im.split()[3]
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.1, percent=70, threshold=2))
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    rgb = ImageEnhance.Color(rgb).enhance(1.07)
    out = rgb.convert('RGBA'); out.putalpha(a)
    out.save(OUT / f'{name}.png', optimize=True)
    print(name, s)
