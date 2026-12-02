"""시안5(대각선 메뉴보드) 인쇄용 PDF 만들기.
- 상품 사진: 2160px 원본 누끼에 화면용과 같은 보정 + 그림자를 이미지에 직접 굽기(CSS filter는 PDF에서 저해상도로 래스터화되므로 제거)
- 글자·배경: 벡터 그대로 PDF로 출력 → Ghostscript로 글자 아웃라인(곡선화), CMYK 변환
python3 build_p5_print.py
"""
import pathlib, subprocess, shutil
from PIL import Image, ImageFilter, ImageEnhance, ImageChops

ROOT = pathlib.Path('/home/user/123')
V = ROOT / 'ops/poster_menu/variants/p5_diagonal_board'
A = ROOT / 'ops/poster_menu/assets'
OUT = ROOT / 'deliverables/poster_print'
TMP = V / 'print_tmp'; TMP.mkdir(exist_ok=True)
IMGP = V / 'img_print'; IMGP.mkdir(exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
M = 90  # design-px margin around each product for the baked shadow

SIZE = {'hwachae': 900, 'yangzhi': 600, 'mochi': 600, 'sando': 620, 'cut9': 640, 'cupfruit': 600, 'goguma': 650}
CLS = {'hwachae': 'b', 'yangzhi': 'c', 'mochi': 'c', 'sando': 'o', 'cut9': 'o', 'cupfruit': 'b', 'goguma': 'b'}
SH = {  # (dy, blur, rgb, alpha) x2, same as poster.html .sh-*
    'o': [(34, 26, (70, 20, 0), .55), (8, 8, (70, 20, 0), .35)],
    'b': [(34, 30, (0, 0, 0), .60), (8, 8, (0, 0, 0), .40)],
    'c': [(30, 26, (90, 40, 10), .38), (8, 8, (90, 40, 10), .25)],
}

for name, s in SIZE.items():
    src = Image.open(A / f'c_{name}.png').convert('RGBA')
    k = src.width / s                      # image px per design px
    rgb, a = src.convert('RGB'), src.split()[3]
    # 누끼 가장자리 흰 번짐 제거: 알파 꼬리 자르고 경계 살짝 선명하게 + 흰 배경색 섞임 제거(decontaminate)
    a = a.point(lambda v: 0 if v < 20 else min(255, int((v - 20) * 255 / 215)))
    import numpy as np
    c = np.asarray(rgb).astype(np.float32); al = np.asarray(src.split()[3]).astype(np.float32)[..., None] / 255
    m = (al > 0.05) & (al < 0.98)
    fg = np.clip((c - (1 - al) * 255) / np.maximum(al, 1e-3), 0, 255)
    c = np.where(m, fg, c)
    rgb = Image.fromarray(c.astype(np.uint8))
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.1 * k, percent=70, threshold=2))
    rgb = ImageEnhance.Contrast(rgb).enhance(1.04)
    rgb = ImageEnhance.Color(rgb).enhance(1.07)
    prod = rgb.convert('RGBA'); prod.putalpha(a)
    W = round((s + 2 * M) * k); off = round(M * k)
    canvas = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    for dy, blur, col, op in SH[CLS[name]]:
        sa = Image.new('L', (W, W), 0); sa.paste(a, (off, off + round(dy * k)))
        sa = sa.filter(ImageFilter.GaussianBlur(blur / 2 * k)).point(lambda v, op=op: int(v * op))
        layer = Image.new('RGBA', (W, W), col + (0,)); layer.putalpha(sa)
        canvas = Image.alpha_composite(canvas, layer)
    canvas.alpha_composite(prod, (off, off))
    canvas.save(IMGP / f'{name}.png')
    print(name, 'print image', canvas.size, f'{k:.2f}px/design-px')

html = (V / 'poster.html').read_text(encoding='utf-8')
html = html.replace("im.className = 'prod ' + shadow; im.src = 'img/' + name + '.png';",
                    "im.className = 'prod'; im.src = 'img_print/' + name + '.png';")
html = html.replace("im.style.cssText = `left:${left}px;top:${top}px;width:${s}px;height:${s}px`;",
                    f"im.style.cssText = `left:${{left-{M}}}px;top:${{top-{M}}}px;width:${{s+{2*M}}}px;height:${{s+{2*M}}}px`;")
assert 'img_print/' in html and f'left-{M}' in html
(V / 'poster_print.html').write_text(html, encoding='utf-8')

MMPX = 96 / 25.4
def pdf(path, wmm, hmm, extra_css):
    scale = wmm * MMPX / 1600
    js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch({{args:['--allow-file-access-from-files']}});
const p=await b.newPage({{viewport:{{width:1600,height:4000}}}});await p.goto('file://{V}/poster_print.html',{{waitUntil:'load'}});
await p.addStyleTag({{content:`{extra_css}`}});
await p.evaluate(async()=>{{for(const w of ['500','800','850','900']){{try{{await document.fonts.load(w+' 60px Pretendard','하복당 오늘도 과일은 FRUIT DESSERT 0123')}}catch(e){{}}}}await document.fonts.ready;
await Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{{i.onload=r;i.onerror=r}})))}});
await p.waitForTimeout(500);
await p.pdf({{path:'{path}',width:'{wmm}mm',height:'{hmm}mm',scale:{scale:.6f},printBackground:true,pageRanges:'1',margin:{{top:0,right:0,bottom:0,left:0}}}});await b.close()}})()'''
    subprocess.run(['node', '-e', js], check=True)

# 1) trim size 800x2000 mm (no bleed)
pdf(TMP / 'trim.pdf', 800, 2000, 'html{margin:0}')
# 2) with 3 mm bleed: 806x2006 mm; uniform scale to the width, centre vertically
visible_h = 2006 * MMPX / (806 * MMPX / 1600)
shift = (4000 - visible_h) / 2
pdf(TMP / 'bleed.pdf', 806, 2006, f'html,body{{height:{visible_h:.2f}px !important}} #poster{{margin-top:-{shift:.2f}px}}')

GS = ['gs', '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.6',
      '-dNoOutputFonts', '-dAutoFilterColorImages=false', '-dColorImageFilter=/DCTEncode', '-dAutoFilterGrayImages=false', '-dGrayImageFilter=/FlateEncode',
      '-dDownsampleColorImages=false', '-dDownsampleGrayImages=false', '-dDownsampleMonoImages=false']
base = '하복당_메뉴포스터_시안5'
jobs = {
    f'{base}_RGB_재단800x2000mm.pdf': (TMP / 'trim.pdf', []),
    f'{base}_RGB_도련3mm_806x2006mm.pdf': (TMP / 'bleed.pdf', []),
    f'{base}_CMYK_도련3mm_806x2006mm.pdf': (TMP / 'bleed.pdf', ['-sColorConversionStrategy=CMYK', '-sProcessColorModel=DeviceCMYK']),
}
for out, (src, extra) in jobs.items():
    q = ['-c', '<< /ColorImageDict << /QFactor 0.15 /Blend 1 /HSamples [1 1 1 1] /VSamples [1 1 1 1] >> >> setdistillerparams', '-f']
    subprocess.run(GS + extra + [f'-sOutputFile={OUT / out}'] + q + [str(src)], check=True)
    print('wrote', OUT / out)
shutil.copyfile(OUT / f'{base}_CMYK_도련3mm_806x2006mm.pdf', OUT / f'{base}_CMYK_도련3mm_806x2006mm.ai')
print('wrote .ai copy')
