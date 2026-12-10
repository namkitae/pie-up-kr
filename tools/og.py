# -*- coding: utf-8 -*-
"""공유 썸네일(1200x630) 생성.
사용법(저장소 루트): python3 tools/og.py          → 썸네일이 없는 가이드 글만 assets/og/{slug}.jpg 생성
                   python3 tools/og.py --all    → og.jpg 포함 전부 다시 생성
필요: pip install playwright && playwright install chromium, 한글 폰트 Noto Sans CJK KR(fonts-noto-cjk).
만든 뒤 python3 tools/build.py 를 다시 실행해야 og:image 가 연결된다."""
import asyncio, sys, os, html, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import ARTICLES
import build
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = '--all' in sys.argv
def b64(n): return 'data:image/webp;base64,' + base64.b64encode(open(f'{R}/assets/photo/{n}.webp','rb').read()).decode()
LOGO = '<svg viewBox="0 0 26 26" width="44" height="44"><circle cx="13" cy="13" r="12" fill="#fff"/><path d="M7.5 16.5l3.6-3.6 2.8 2.8 4.6-5.2" stroke="#111" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHAT = '<svg viewBox="0 0 24 24" width="30" height="30" fill="#191919"><path d="M12 4C7.03 4 3 7.13 3 11c0 2.4 1.56 4.52 3.94 5.78l-.83 3.07c-.08.29.25.52.5.36l3.66-2.42c.57.07 1.14.11 1.73.11 4.97 0 9-3.13 9-7S16.97 4 12 4z"/></svg>'
CSS = '''*{margin:0;box-sizing:border-box}body{width:1200px;height:630px;overflow:hidden;font-family:"Noto Sans CJK KR";color:#fff;word-break:keep-all}
.bg{position:absolute;inset:0;background-size:cover;background-position:center}
.sh{position:absolute;inset:0;background:linear-gradient(0deg,rgba(17,17,17,.86) 0,rgba(17,17,17,.55) 38%,rgba(17,17,17,.08) 72%,rgba(17,17,17,.25) 100%)}
.top{position:absolute;left:64px;top:52px;display:flex;align-items:center;gap:14px;font-weight:900;font-size:34px;letter-spacing:-.02em}
.bot{position:absolute;left:64px;right:64px;bottom:56px}
.eye{font-size:26px;font-weight:500;opacity:.92;margin-bottom:12px}
h1{font-weight:900;letter-spacing:-.03em;line-height:1.12;text-shadow:0 12px 32px rgba(0,0,0,.35)}
.row{display:flex;justify-content:space-between;align-items:flex-end;gap:32px;margin-top:22px}
.sub{font-size:26px;font-weight:500;opacity:.9}
.pill{display:flex;align-items:center;gap:10px;background:#FEE500;color:#191919;border-radius:40px;padding:14px 30px;font-size:26px;font-weight:700;white-space:nowrap}
.tag{display:inline-block;background:#fff;color:#111;border-radius:30px;padding:6px 20px;font-size:24px;font-weight:700;margin-bottom:18px}
.url{font-size:24px;font-weight:500;opacity:.85;white-space:nowrap}'''
def page(inner, photo): return f'<html><head><style>{CSS}</style></head><body><div class="bg" style="background-image:url({b64(photo)})"></div><div class="sh"></div><div class="top">{LOGO}가치멘토팀</div>{inner}</body></html>'
main = page(f'''<div class="bot"><p class="eye">Better Together · 파이업 · 띄부띄부 · 릴픽스</p><h1 style="font-size:84px">부업, 이제<br>혼자 하지 마세요</h1>
<div class="row"><p class="sub">한 명의 멘토가 아닌, 전문 마케팅팀 가치멘토팀</p><span class="pill">{CHAT}카톡 상담하기</span></div></div>''', 'hero-d')
from playwright.async_api import async_playwright
async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1200,'height':630})
        if ALL:
            await pg.set_content(main); await pg.wait_for_timeout(300)
            await pg.screenshot(path=f'{R}/og.jpg', type='jpeg', quality=86)
            import shutil; shutil.copy(f'{R}/og.jpg', f'{R}/assets/og/site-v4.jpg')
        os.makedirs(f'{R}/assets/og', exist_ok=True)
        made = 0
        for a in ARTICLES:
            if not ALL and os.path.exists(f'{R}/assets/og/{a["slug"]}.jpg'):
                continue
            made += 1
            t = html.escape(a['title']); fs = 58 if len(a['title']) <= 30 else 50
            await pg.set_content(page(f'<div class="bot"><span class="tag">{html.escape(a["tag"])}</span><h1 style="font-size:{fs}px">{t}</h1><div class="row"><p class="sub">부업 가이드</p><span class="url">pie-up.kr</span></div></div>', build.photo_of(a['slug'])))
            await pg.wait_for_timeout(100)
            await pg.screenshot(path=f'{R}/assets/og/{a["slug"]}.jpg', type='jpeg', quality=84)
        await b.close()
asyncio.run(run())
print('og done')
