"""시안5(대각선 메뉴보드)를 다른 비율의 출력 사이즈로: 디자인 전체를 세로에 맞춰 균일 축소하고
좌우는 대각선 띠 배경을 연장. 인쇄용 PDF(글자 아웃라인, RGB/CMYK, 도련 3mm) + 미리보기 PNG.
python3 build_p5_size.py 570 1150
"""
import sys, pathlib, subprocess, shutil, re
W_MM, H_MM = float(sys.argv[1]), float(sys.argv[2])
ROOT = pathlib.Path('/home/user/123')
V = ROOT / 'ops/poster_menu/variants/p5_diagonal_board'
OUT = ROOT / 'deliverables/poster_print'
TMP = V / 'print_tmp'; TMP.mkdir(exist_ok=True)
tag = f'{int(W_MM)}x{int(H_MM)}'
DW = 1600                                   # layout width (px)
DH = round(DW * H_MM / W_MM, 2)             # layout height for this ratio
S = DH / 4000                               # uniform scale of the 1600x4000 design
TX = (DW - DW * S) / 2
D = int(TX / S) + 2                         # extra design px of background on each side
M = 90

def adapt(html, printing):
    r = [
        ('html,body{width:1600px;height:4000px;overflow:hidden;background:var(--o)}',
         f'html,body{{width:{DW}px;height:{DH}px;overflow:hidden;background:var(--o)}}'),
        ('#poster{position:relative;width:1600px;height:4000px;overflow:hidden;background:var(--o)}',
         f'#poster{{position:relative;width:1600px;height:4000px;overflow:visible;background:transparent;transform-origin:0 0;transform:translateX({TX:.3f}px) scale({S:.6f})}}'),
        ('#bg{position:absolute;left:0;top:0;width:1600px;height:4000px}',
         f'#bg{{position:absolute;left:-{D}px;top:0;width:{1600+2*D}px;height:4000px}}'),
        ('<svg id="bg" viewBox="0 0 1600 4000"', f'<svg id="bg" viewBox="-{D} 0 {1600+2*D} 4000"'),
        ('return `<polygon points="0,${yAt(u0,0)} ${X},${yAt(u0,X)} ${X},${yAt(u1,X)} 0,${yAt(u1,0)}" fill="${fill}"/>`;',
         f'return `<polygon points="{-D},${{yAt(u0,{-D})}} {1600+D},${{yAt(u0,{1600+D})}} {1600+D},${{yAt(u1,{1600+D})}} {-D},${{yAt(u1,{-D})}}" fill="${{fill}}"/>`;'),
        ('svg += `<rect width="1600" height="4000"', f'svg += `<rect x="{-D}" width="{1600+2*D}" height="4000"'),
        ('points="0,${yAt(E.e2+40,0)} 520,${yAt(E.e2+40,520)} 0,${yAt(E.e2+400,0)}"',
         f'points="{-D},${{yAt(E.e2+40,{-D})}} {520-D},${{yAt(E.e2+40,{520-D})}} {-D},${{yAt(E.e2+400,{-D})}}"'),
        ('points="1600,${yAt(E.e3-40,1600)} 1080,${yAt(E.e3-40,1080)} 1600,${yAt(E.e3-400,1600)}"',
         f'points="{1600+D},${{yAt(E.e3-40,{1600+D})}} {1080+D},${{yAt(E.e3-40,{1080+D})}} {1600+D},${{yAt(E.e3-400,{1600+D})}}"'),
    ]
    if printing:
        r += [("im.className = 'prod'; im.src = 'img_print/' + name + '.png';", "im.className = 'prod'; im.src = 'img_print/' + name + '.png';")]
    for a, b in r:
        assert a in html, a[:60]
        html = html.replace(a, b)
    return html

screen = adapt((V / 'poster.html').read_text(encoding='utf-8'), False)
(V / f'poster_{tag}.html').write_text(screen, encoding='utf-8')
prn = adapt((V / 'poster_print.html').read_text(encoding='utf-8'), True)   # poster_print.html = baked-shadow hi-res version
(V / f'poster_{tag}_print.html').write_text(prn, encoding='utf-8')

MMPX = 96 / 25.4
LOAD = '''await p.evaluate(async()=>{for(const w of ['500','800','850','900']){try{await document.fonts.load(w+' 60px Pretendard','하복당 오늘도 과일은 FRUIT DESSERT 0123')}catch(e){}}await document.fonts.ready;
await Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=r;i.onerror=r})))});await p.waitForTimeout(500);'''
def node(js): subprocess.run(['node', '-e', js], check=True)

# preview PNG (screen version)
prev = OUT / f'하복당_메뉴포스터_시안5_{tag}mm_미리보기.jpg'
node(f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch({{args:['--allow-file-access-from-files']}});
const p=await b.newPage({{viewport:{{width:{DW},height:{int(DH)}}}}});await p.goto('file://{V}/poster_{tag}.html',{{waitUntil:'load'}});{LOAD}
await p.screenshot({{path:'{TMP}/prev_{tag}.png',clip:{{x:0,y:0,width:{DW},height:{int(DH)}}}}});await b.close()}})()''')

def pdf(path, wmm, hmm, css):
    scale = wmm * MMPX / DW
    node(f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch({{args:['--allow-file-access-from-files']}});
const p=await b.newPage({{viewport:{{width:{DW},height:{int(DH)}}}}});await p.goto('file://{V}/poster_{tag}_print.html',{{waitUntil:'load'}});
await p.addStyleTag({{content:`{css}`}});{LOAD}
await p.pdf({{path:'{path}',width:'{wmm}mm',height:'{hmm}mm',scale:{scale:.6f},printBackground:true,pageRanges:'1',margin:{{top:0,right:0,bottom:0,left:0}}}});await b.close()}})()''')

pdf(TMP / f'trim_{tag}.pdf', W_MM, H_MM, 'html{margin:0}')
bw, bh = W_MM + 6, H_MM + 6
vis = bh * MMPX / (bw * MMPX / DW)
shift = (DH - vis) / 2
pdf(TMP / f'bleed_{tag}.pdf', bw, bh, f'html,body{{height:{vis:.2f}px !important}} #poster{{margin-top:-{shift:.2f}px}}')

GS = ['gs', '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.6', '-dNoOutputFonts',
      '-dAutoFilterColorImages=false', '-dColorImageFilter=/DCTEncode', '-dAutoFilterGrayImages=false', '-dGrayImageFilter=/FlateEncode',
      '-dDownsampleColorImages=false', '-dDownsampleGrayImages=false', '-dDownsampleMonoImages=false']
Q = ['-c', '<< /ColorImageDict << /QFactor 0.15 /Blend 1 /HSamples [1 1 1 1] /VSamples [1 1 1 1] >> >> setdistillerparams', '-f']
base = f'하복당_메뉴포스터_시안5_{tag}mm'
jobs = {f'{base}_RGB_재단.pdf': (TMP / f'trim_{tag}.pdf', []),
        f'{base}_RGB_도련3mm.pdf': (TMP / f'bleed_{tag}.pdf', []),
        f'{base}_CMYK_도련3mm.pdf': (TMP / f'bleed_{tag}.pdf', ['-sColorConversionStrategy=CMYK', '-sProcessColorModel=DeviceCMYK'])}
for out, (src, extra) in jobs.items():
    subprocess.run(GS + extra + [f'-sOutputFile={OUT / out}'] + Q + [str(src)], check=True); print('wrote', out)
shutil.copyfile(OUT / f'{base}_CMYK_도련3mm.pdf', OUT / f'{base}_CMYK_도련3mm.ai'); print('wrote .ai')
from PIL import Image
Image.open(TMP / f'prev_{tag}.png').convert('RGB').save(prev, quality=90); print('preview', prev)
print(f'layout {DW}x{DH}px, scale {S:.4f}, side extension {D}px')
