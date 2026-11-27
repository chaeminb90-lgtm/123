"""하복당 건대점 담당 관리자 구인 카드뉴스 3장 (1080x1350, 인스타그램 4:5).
1 표지: 건대 사옥 사진 + 구인 제목 / 2 조건: 월세·관리비 빼고 남는 수익은 관리자 몫 / 3 이유: 본사 소개와 구인 배경
usage: python3 ops/cardnews/make_konkuk.py && node ops/cardnews/render.js
"""
import os
H = os.path.dirname(os.path.abspath(__file__))
R = '/home/user/123'
F = f'file://{R}/ads_meta/fonts'
BLD = f'file://{R}/ads_meta/assets/guui_building.png'
LOGO_W = f'file://{R}/ops/flyer/logo_w_4x.png'
LOGO_O = f'file://{R}/ops/flyer/logo_o_4x.png'
PHONE = '010.7683.1577'

HEAD = f'''<!doctype html><meta charset=utf-8><link rel=stylesheet href="{F}/bhs/400.css"><style>
@font-face{{font-family:PT;src:url('{F}/PretendardVariable.ttf');font-weight:100 950}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{position:relative;font-family:PT,sans-serif;word-break:keep-all;color:#FFF4E6;background:#EE6A16}}
.a{{position:absolute}}
.bh{{font-family:'Black Han Sans';letter-spacing:-.01em;line-height:1.08}}
.sh{{text-shadow:0 6px 0 #8A2F04}}
.page{{right:56px;bottom:44px;font-size:24px;font-weight:700;color:rgba(255,244,230,.9);letter-spacing:.04em}}
:root{{--ink:#3A1705;--deep:#B8430A;--yel:#FFD24A;--cream:#FFF4E6}}
</style>'''

C1 = HEAD + f'''<style>
.photo{{left:0;top:0;width:1080px;height:860px;background:url('{BLD}') 50% 40%/1080px auto no-repeat}}
.fade{{left:0;top:560px;width:1080px;height:320px;background:linear-gradient(rgba(238,106,22,0),#EE6A16 92%)}}
.tag{{left:56px;top:52px;padding:14px 30px;border-radius:50px;background:#EE6A16;color:#fff;font-size:34px;font-weight:900;letter-spacing:-.03em;box-shadow:0 8px 22px rgba(0,0,0,.25)}}
.place{{left:56px;top:132px;padding:10px 24px;border-radius:40px;background:rgba(26,12,5,.78);color:#fff;font-size:26px;font-weight:700;letter-spacing:-.02em}}
.l1{{left:56px;top:842px;font-size:64px;color:var(--cream)}}
.box{{left:48px;top:930px;padding:16px 34px 24px;background:var(--yel);color:var(--ink);font-size:118px;transform:rotate(-1.5deg);box-shadow:10px 12px 0 #8A2F04}}
.sub{{left:56px;top:1134px;font-size:36px;font-weight:700;letter-spacing:-.035em;line-height:1.4}}
.swipe{{left:56px;bottom:44px;font-size:26px;font-weight:800;color:var(--ink);background:var(--cream);padding:10px 24px;border-radius:40px}}
</style>
<div class="a photo"></div><div class="a fade"></div>
<div class="a tag">관리자 모집</div>
<div class="a place">하복당 본사 사옥</div>
<div class="a l1 bh sh">하복당 건대점</div>
<div class="a box bh">담당 관리자 구인</div>
<div class="a sub">매장을 직접 맡아 운영해 보실 분을 찾습니다</div>
<div class="a swipe">옆으로 넘겨 보세요 →</div>
<div class="a page">1 / 3</div>'''

C2 = HEAD + f'''<style>
.kick{{left:0;right:0;top:110px;text-align:center;font-size:40px;font-weight:800;letter-spacing:-.03em;color:#FFE2C4}}
.t1{{left:0;right:0;top:176px;text-align:center;font-size:104px}}
.t1 .y{{color:var(--yel)}}
.cost{{top:420px;width:440px;height:230px;border-radius:32px;background:rgba(58,23,5,.28);border:4px solid rgba(255,244,230,.55);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px}}
.cost .k{{font-size:38px;font-weight:800;letter-spacing:-.03em}}
.cost .v{{font-family:'Black Han Sans';font-size:96px;line-height:1}}
.cost .x{{font-size:30px;font-weight:700;color:#FFE2C4}}
.minus{{left:510px;top:500px;width:60px;text-align:center;font-family:'Black Han Sans';font-size:80px;line-height:1}}
.arrow{{left:500px;top:690px;width:80px;height:90px}}
.rest{{left:70px;top:800px;width:940px;height:300px;border-radius:40px;background:var(--cream);color:var(--ink);box-shadow:0 14px 0 #8A2F04;
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px}}
.rest .k{{font-size:42px;font-weight:800;letter-spacing:-.03em;color:#7A4A2A}}
.rest .v{{font-family:'Black Han Sans';font-size:112px;line-height:1;color:var(--deep)}}
.note{{left:0;right:0;top:1150px;text-align:center;font-size:34px;font-weight:700;letter-spacing:-.03em}}
</style>
<div class="a kick">운영 조건</div>
<div class="a t1 bh sh">남는 수익은<br><span class="y">전부 관리자 몫</span></div>
<div class="a cost" style="left:70px"><span class="k">월세</span><span class="v">200만원</span><span class="x">제외</span></div>
<div class="a minus">+</div>
<div class="a cost" style="left:570px"><span class="k">관리비</span><span class="v">50만원</span><span class="x">제외</span></div>
<svg class="a arrow" viewBox="0 0 80 90"><path d="M40 4V70" stroke="#FFF4E6" stroke-width="12" stroke-linecap="round"/><path d="M12 50L40 82L68 50" stroke="#FFF4E6" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div class="a rest"><span class="k">월세·관리비를 뺀 나머지 수익</span><span class="v">100% 관리자</span></div>
<div class="a note">월세·관리비만 내고, 남는 만큼 가져가세요</div>
<div class="a page">2 / 3</div>'''

C3 = HEAD + f'''<style>
.kick{{left:0;right:0;top:78px;text-align:center;font-size:38px;font-weight:800;letter-spacing:-.03em;color:#FFE2C4}}
.t1{{left:0;right:0;top:134px;text-align:center;font-size:84px}}
.card{{left:70px;top:340px;width:940px;height:740px;border-radius:40px;background:var(--cream);color:#2B140A;padding:52px 54px 0;
  font-size:34px;font-weight:600;line-height:1.52;letter-spacing:-.035em;text-align:center}}
.card p{{margin-bottom:20px}}
.card b{{font-weight:900;color:var(--deep)}}
.stats{{display:flex;gap:14px;margin:4px 0 24px}}
.stat{{flex:1;height:118px;border-radius:22px;background:#FFE7CF;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px}}
.stat .k{{font-size:25px;font-weight:700;color:#7A4A2A;line-height:1.2}}
.stat .v{{font-family:'Black Han Sans';font-size:44px;line-height:1.05;color:var(--ink)}}
.stat.hot{{background:var(--deep)}}
.stat.hot .k{{color:#FFE2C4}} .stat.hot .v{{color:#fff}}
.zero{{display:inline-block;margin:2px 0 14px;padding:8px 28px 12px;border-radius:16px;background:var(--yel);color:var(--ink);font-family:'Black Han Sans';font-size:52px;font-weight:400;line-height:1.15}}
.zero em{{font-style:normal;color:#C2410A}}
.data{{font-size:27px;font-weight:700;color:#7A4A2A}}
.cta{{left:0;right:0;top:1140px;display:flex;justify-content:center;align-items:center;gap:22px}}
.cta .p{{padding:16px 30px;border-radius:18px;background:var(--yel);color:var(--ink);font-family:'Black Han Sans';font-size:40px;white-space:nowrap}}
.cta .n{{font-family:'Black Han Sans';font-size:76px;line-height:1;text-shadow:0 6px 0 #8A2F04;white-space:nowrap}}
</style>
<img class="a" src="{LOGO_W}" style="left:56px;top:36px;width:112px">
<div class="a kick">왜 이런 조건이냐고요?</div>
<div class="a t1 bh sh">하복당을 만든 회사가<br>직접 말씀드립니다</div>
<div class="a card">
 <p>하복당 본사 <b>에프앤케이솔루션</b>은<br>프랜차이즈 전문 솔루션 회사입니다.<br>
 <b>하복당은 저희가 직접 만든 컷팅과일 배달전문점</b>으로,<br>이미 <b>20호점</b>까지 있는 브랜드입니다.</p>
 <div class="stats">
  <div class="stat"><span class="k">현재 운영 인원</span><span class="v">알바 5인</span></div>
  <div class="stat"><span class="k">영업</span><span class="v">한 달 내내</span></div>
  <div class="stat hot"><span class="k">월 순수익</span><span class="v">약 550만원</span></div>
 </div>
 <p>그런데 너무 바빠져서 매장 관리가 힘들어졌습니다.<br>그래서 찾습니다.</p>
 <span class="zero">0원으로 운영해 볼 관리자, <em>딱 1분</em></span>
 <div class="data">정확한 매출 데이터는 면접 때 공개합니다</div>
</div>
<div class="a cta"><span class="p">지원 문의</span><span class="n">{PHONE}</span></div>
<div class="a page">3 / 3</div>'''

for n, html in (('card1', C1), ('card2', C2), ('card3', C3)):
    open(os.path.join(H, f'{n}.html'), 'w').write(html)
print('ok')
