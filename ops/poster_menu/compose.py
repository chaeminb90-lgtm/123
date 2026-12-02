"""하복당 메뉴 포스터 합성: 기존 포스터 상단(로고·과일 12종·헤드라인) + 새 디저트 장면 + 하단 문의 영역.
python3 compose.py <top.png> <showcase.png> <out.png>
"""
import sys, subprocess, json, pathlib
import numpy as np
from PIL import Image

top, show, out = map(pathlib.Path, sys.argv[1:4])
W = 1600
sim = Image.open(show).convert('RGB')
sh = round(sim.height * W / sim.width)
r, g, b = np.array(sim)[-8:].reshape(-1, 3).mean(axis=0).round().astype(int)
th = Image.open(top).height
FH = 450
phone = ('M6.62 10.79c1.44 2.83 3.76 5.14 6.59 6.59l2.2-2.2c.27-.27.67-.36 1.02-.24 1.12.37 2.33.57 3.57.57'
         '.55 0 1 .45 1 1V20c0 .55-.45 1-1 1-9.39 0-17-7.61-17-17 0-.55.45-1 1-1h3.5c.55 0 1 .45 1 1 0 1.25.2 '
         '2.45.57 3.57.11.35.03.74-.25 1.02l-2.2 2.2z')
html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url(file:///home/user/123/ads_meta/fonts/PretendardVariable.ttf);font-weight:100 950}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;background:#fff;font-family:P}}
img{{display:block;width:{W}px}}
.f{{position:relative;height:{FH}px;background:rgb({r},{g},{b})}}
.t{{position:absolute;top:58px;left:0;width:100%;text-align:center;color:#fff;font-weight:600;font-size:66px;letter-spacing:-0.5px}}
.ic{{position:absolute;left:318px;top:186px;width:140px;height:140px}}
.pill{{position:absolute;left:490px;top:178px;width:782px;height:156px;border-radius:78px;background:#fff}}
</style></head><body>
<img src="file://{top.resolve()}"><img src="file://{show.resolve()}" style="height:{sh}px">
<div class="f"><div class="t">단체주문 · 포장 문의</div>
<svg class="ic" viewBox="0 0 24 24"><path fill="#fff" d="{phone}"/></svg><div class="pill"></div></div>
</body></html>'''
hp = out.with_suffix('.html'); hp.write_text(html, encoding='utf-8')
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch({{args:['--allow-file-access-from-files']}});
const p=await b.newPage({{viewport:{{width:{W},height:1000}},deviceScaleFactor:1}});await p.goto('file://{hp.resolve()}',{{waitUntil:'load'}});
await p.evaluate(async()=>{{await document.fonts.load('600 66px P','단체주문 포장 문의');await document.fonts.ready}});
await p.waitForTimeout(300);await p.screenshot({{path:'{out.resolve()}',fullPage:true}});await b.close()}})()'''
subprocess.run(['node', '-e', js], check=True)
print(out, Image.open(out).size, 'footer rgb', (r, g, b))
