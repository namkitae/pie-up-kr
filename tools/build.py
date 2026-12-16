# -*- coding: utf-8 -*-
"""pie-up.kr 정적 사이트 생성기 (기업형 라이트 디자인).

사용법: python3 tools/build.py  (저장소 루트에서 실행)
- 페이지 본문은 아래 PAGES, 자주 묻는 질문·가이드 글은 tools/content.py 에서 고친다.
- 실행하면 각 경로의 index.html, sitemap.xml, llms.txt, 404.html 을 다시 만든다.
"""
import json, os, html, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import F, faqs, ARTICLES, GROUPS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://pie-up.kr'
BRAND = '가치멘토팀'
KAKAO = 'https://pf.kakao.com/_ysTeX/chat'
REF_PIEUP = 'https://pie-up.com/?ref=5KKFMDFC'
TODAY = '2026-12-10'
NAVER_VERIFY = '4964edc75914bca8c649562c11ec01dbb58bbfb2'  # 네이버 서치어드바이저 HTML 태그 content 값
GOOGLE_VERIFY = ''  # 구글은 DNS TXT로 확인 (필요 시 meta content 값)
V = '20261216a'
DISCLAIMER = '본 사이트는 파이업 공식 사이트가 아니며, 가치멘토팀이 운영합니다.'

NAV = [('/mentor/', '가치멘토팀'), ('/benefit/', '멘티 혜택'), ('/pieup/', '파이업'), ('/ddbu/', '띄부띄부'),
       ('/reelfix/', '릴픽스'), ('/bundle/', '통합 패키지'), ('/guide/', '부업 가이드'),
       ('/pieup-edu/', '파이업 공식 교육센터'), ('/ddbu-edu/', '띄부띄부 공식 교육센터'), ('/reelfix-edu/', '릴픽스 공식 교육센터')]

CHAT = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 4C7.03 4 3 7.13 3 11c0 2.4 1.56 4.52 3.94 5.78l-.83 3.07c-.08.29.25.52.5.36l3.66-2.42c.57.07 1.14.11 1.73.11 4.97 0 9-3.13 9-7S16.97 4 12 4z"/></svg>')


def cta(cls='pri', label='카톡 상담하기'):
    return f'<a class="btn {cls} kakao" href="{KAKAO}" target="_blank" rel="noopener">{CHAT}<span>{label}</span></a>'


def vid(name, label=''):
    al = f' aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<video src="/assets/m/{name}" muted loop playsinline preload="metadata"{al}></video>'


# 사진 이름 → 움직이는 영상(힉스필드). 파일이 assets/v/ 에 있으면 사진 대신 영상으로 보여준다.
MOTION = {}


def _vsrc(name):
    if os.path.exists(os.path.join(ROOT, 'assets', 'v', name + '.mp4')):
        return f'/assets/v/{name}.mp4'
    return MOTION.get(name)


HERO_V = {'d': None, 'm': None}  # 대문 영상 (assets/v/hero-d.mp4, hero-m.mp4 또는 힉스필드 주소)


def hero_video():
    out = ''
    for k, cls in (('d', 'cine-v d'), ('m', 'cine-v m')):
        v = _vsrc('hero-' + k) or HERO_V[k]
        if v:
            out += f'<video class="{cls}" src="{v}"{' poster="/assets/photo/hero-d.webp"' if k == 'd' and os.path.exists(os.path.join(ROOT, 'assets', 'photo', 'hero-d.webp')) else ''} autoplay muted loop playsinline preload="auto" aria-hidden="true"></video>'
    return out


def photo(name, alt, cls='ph', eager=False):
    ld = 'fetchpriority="high"' if eager else 'loading="lazy"'
    v = _vsrc(name)
    if v:
        return (f'<div class="{cls}"><video src="{v}" poster="/assets/photo/{name}.webp" muted loop playsinline '
                f'preload="{"auto" if eager else "none"}" aria-label="{alt}"></video></div>')
    return f'<div class="{cls}"><img src="/assets/photo/{name}.webp" alt="{alt}" {ld}></div>'


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).replace('&amp;', '&')


def faq_html(items, title='자주 묻는 질문', gray=False):
    qs = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{a}</p></details>' for q, a in items)
    return (f'<section class="sec{" gray" if gray else ""}"><div class="wrap narrow"><div class="rv"><div class="label">FAQ</div>'
            f'<h2 class="h2">{title}</h2></div><div class="faq rv">{qs}</div></div></section>')


def band(title='혼자 고민하지 말고<br>팀에게 물어보세요', sub='파이업으로 시작할지, 띄부띄부 · 릴픽스로 넓힐지 내 상황에 맞춰 함께 정해요.'):
    return (f'<section class="sec tight"><div class="wrap"><div class="band rv"><h2 class="h2">{title}</h2>'
            f'<p class="lead">{sub}</p><div class="btns" style="justify-content:center">{cta("pri lg")}</div></div></div></section>')


def table(head, rows, hi=()):
    th = ''.join(f'<th{" class=n" if h.startswith("#") else ""}>{h.lstrip("#")}</th>' for h in head)
    tr = ''
    for i, r in enumerate(rows):
        tds = ''.join(f'<td{" class=n" if head[j].startswith("#") else ""}>{c}</td>' for j, c in enumerate(r))
        tr += f'<tr{" class=hi" if i in hi else ""}>{tds}</tr>'
    return f'<div class="tw"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


REFER = '''
<div class="grid g3">
  <div class="card"><small>띄부띄부 449만 원 패키지 소개</small><b>실적 1건당 최대 325만 원</b><p>12개월 할부 가능, 등급 변경 불가</p></div>
  <div class="card" style="background:var(--accs)"><small>통합 패키지 549만 원 소개</small><b>실적 1건당 최대 400만 원</b><p>띄부띄부 + 릴픽스를 함께 소개할 때</p></div>
  <div class="card"><small>릴픽스 449만 원 패키지 소개</small><b>실적 1건당 최대 325만 원</b><p>12개월 할부 가능, 등급 변경 불가</p></div>
</div>
<p class="note">소개 수수료는 본사 기준에 따른 실적 1건당 최대 금액이에요. 소개받은 분이 환불하면 소개 수수료는 미지급되거나 환수돼요. 실제 지급액과 시점은 상담에서 최신 기준으로 안내해요.</p>'''

# 가이드 카드 표지 사진 (사이트 연출 사진 9장, 같은 분류 안에서는 겹치지 않게)
GPHOTO = {
    'what-is-gachibuup': 'team-plan', 'ai-side-job': 'home-laptop', 'work-from-home': 'hero-d', 'office-worker-side-job': 'worker-phone',
    'mom-side-job': 'call-sofa', 'blog-side-job': 'writing-sofa', 'small-capital-startup': 'senior-tablet',
    'what-is-pieup': 'worker-phone', 'pieup-free-cosmetics': 'call-sofa', 'pieup-basic-limit': 'senior-tablet', 'pieup-reward-calc': 'home-laptop',
    'pieup-set-guide': 'skincare', 'pieup-grade': 'team-plan',
    'what-is-ddbu': 'writing-sofa', 'what-is-reelfix': 'video-cafe', 'ddbu-vs-reelfix': 'home-laptop', 'shortform-side-job': 'worker-phone',
    'pieup-mlm': 'senior-tablet', 'mlm-check': 'call-sofa', 'vs-expensive-course': 'home-laptop', 'how-to-choose-mentor': 'team-plan',
}


def photo_of(slug):
    if slug in GPHOTO:
        return GPHOTO[slug]
    for a in ARTICLES:
        if a['slug'] == slug and a.get('photo') and os.path.exists(os.path.join(ROOT, 'assets', 'photo', a['photo'] + '.webp')):
            return a['photo']
    return 'team-plan'


def gimg(slug):
    return f'<span class="gimg"><img src="/assets/photo/{photo_of(slug)}.webp" alt="" loading="lazy"></span>'


def _gcard(a):
    dt = f'<em class="gdate">{a["date"].replace("-", ".")}</em>' if a.get('date') else ''
    return f'<a href="/guide/{a["slug"]}/">{gimg(a["slug"])}<small>{a["tag"]}{dt}</small><b>{a["title"]}</b><p>{a["desc"]}</p><span class="tlink">읽어 보기</span></a>'



# ───────────────────────── 홈 ─────────────────────────
HOME = f'''
<section class="cine" aria-label="가치멘토팀 대문">
  <div class="cine-media">{hero_video()}<div class="cine-shade" aria-hidden="true"></div>
  <div class="wrap cine-in">
    <p class="cine-eye">Better Together · 가치멘토팀</p>
    <h1 class="cine-h">부업, 이제<br>멘토 한 명에게 배우지 마세요</h1>
    <p class="cine-s">한 명의 멘토가 아닌 전문 마케팅팀이 광고부터 홈페이지, 고객 응대까지 함께 실행해요.</p>
    <div class="btns">{cta("pri lg")}<a class="btn line lg" href="/mentor/">가치멘토팀 소개</a></div>
  </div></div>
  <nav class="cine-items wrap" aria-label="시작할 수 있는 부업">
    <a href="/pieup/"><small>01 · 제품 크리에이터</small><b>파이업</b></a>
    <a href="/ddbu/"><small>02 · AI 원고</small><b>띄부띄부</b></a>
    <a href="/reelfix/"><small>03 · AI 영상</small><b>릴픽스</b></a>
  </nav>
</section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">Vision</div></div>
    <div>
      <h2 class="h2">부업을 소개하는 데서 끝나지 않고,<br>문의가 들어오는 구조까지 만들어요</h2>
      <p class="lead mt24">본사 교육과 공동체 활동은 그대로 함께해요. 그 위에 유료광고, 랜딩페이지, 잠재고객 육성처럼 혼자서는 어려운 마케팅 실행을 팀이 더해 드려요.</p>
      <a class="tlink mt24" href="/mentor/">가치멘토팀 소개</a>
    </div>
  </div>
  {photo("team-plan", "테이블 위 노트북과 퍼널 도표를 함께 보며 계획하는 팀", cls="wide mt64 rv")}
</div></section>

<section class="sec"><div class="wrap">
  <div class="rv"><div class="label">Service</div><h2 class="h2">제품도, 글도, 영상도<br>원하는 방식으로 시작해요</h2></div>
  <div class="svc rail rv">
    <a href="/pieup/"><div class="ph"><img src="https://pie-up.com/static/products/pick-33/card.jpg" alt="파이업 룰루뷰 홈케어 화장품 제품 모음" loading="lazy"></div><small>파이업 · 제품 크리에이터</small><h3 class="h3">써 보고 알리는 화장품 부업</h3><p>크리에이터 세트 365,000원. 화장품과 AI 프로그램 2종을 받고 바로 베이직 등급이 돼요.</p><span class="tlink">파이업 보기</span></a>
    <a href="/ddbu/">{photo("writing-sofa", "소파에서 노트북으로 글을 쓰는 여성")}<small>띄부띄부 · AI 원고</small><h3 class="h3">원하는 시간에 하는 글 일감</h3><p>AI 원고 도구로 업체 홍보글을 쓰고 검수해요. 일반회원 건당 4,000~18,000원.</p><span class="tlink">띄부띄부 보기</span></a>
    <a href="/reelfix/">{photo("video-cafe", "카페에서 휴대폰으로 세로 영상을 편집하는 남성")}<small>릴픽스 · AI 영상</small><h3 class="h3">대본만 넣으면 완성되는 영상</h3><p>숏폼 · 가로 영상을 AI로 만들고, 원하면 영상 일감까지 받아요.</p><span class="tlink">릴픽스 보기</span></a>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="split">
    <div class="rv">
      <div class="label">Start</div>
      <h2 class="h2">시작 비용,<br>월 <span class="hl" id="cMonth">30,417</span>원부터</h2>
      <div class="seg" role="tablist" aria-label="시작 단계 선택" id="tiers">
        <button role="tab" class="on" data-p="365000" data-i="베이직 1세트 · 제품 + AI 프로그램 2종">베이직</button>
        <button role="tab" data-p="1460000" data-i="크리에이터 세트(1세트) + 스타터 세트(3.3세트) 추가 구매 · 실적 4.3세트로 스타터 등급">스타터</button>
        <button role="tab" data-p="10950000" data-i="라이징 30세트 · 퍼널 복제 세팅 포함 (광고비 본인 부담)">30세트</button>
        <button role="tab" data-p="5490000" data-i="띄부띄부 + 릴픽스 통합 패키지 (본사 공식가)">통합 패키지</button>
      </div>
      <div class="calc-meta"><span id="cInc">베이직 1세트 · 제품 + AI 프로그램 2종</span></div>
      <div class="calc-meta"><span>총 <b id="cTotal">365,000원</b></span><span>하루 약 <b id="cDay">1,000원</b></span></div>
      <p class="note">12개월 무이자 할부 가정 단순 계산이에요. 카드사별 조건이 다르고 유이자 시 수수료가 추가돼요.</p>
      <p class="lead" style="margin-top:14px">베이직 장려금(1인 누적 35만 원 한도)과 기여 장려금, 소개 적립으로 실제 부담이 거의 없는 구조예요. </p>
      <div class="btns mt32">{cta("ink")}<a class="btn line" href="/benefit/">단계별 혜택 보기</a></div>
    </div>
    <div class="rv">{photo("call-sofa", "소파에 앉아 웃으며 통화하는 여성")}</div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="rv"><div class="label">How</div><h2 class="h2">작게 시작해서<br>팀과 함께 넓혀가요</h2></div>
  <div class="steps rv">
    <div><b class="n">01</b><h3>파이업 크리에이터로 시작</h3><p>처음부터 큰 비용을 쓰지 않고 제품과 AI 프로그램을 경험해요.<span class="pr">베이직 365,000원 · 스타터 1,460,000원(크리에이터 세트 + 스타터 세트)</span></p></div>
    <div><b class="n">02</b><h3>교육과 함께 등급 올리기</h3><p>본사 1~3강과 멘티 단톡방 피드백으로 콘텐츠와 문의 응대를 익히고, 30세트로 마케팅 시스템을 갖춰요.<span class="pr">라이징 30세트 · 퍼널 복제 세팅</span></p></div>
    <div><b class="n">03</b><h3>글 · 영상 일감으로 확장</h3><p>사업을 넓히고 싶을 때 띄부띄부 · 릴픽스로 일감과 소개 수익을 더해요.<span class="pr">통합 패키지 549만 원 (본사 공식가)</span></p></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="rv" style="display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap"><div><div class="label">Guide</div><h2 class="h2">시작 전에 읽어 보세요</h2></div><a class="tlink" href="/guide/">부업 가이드 전체 보기</a></div>
  <div class="glist rv">''' + ''.join(
    _gcard(a) for a in ARTICLES[:3]) + '''</div>
</div></section>
'''

# ───────────────────────── 가치멘토팀 (토스 팀형) ─────────────────────────
_UNUSED_VIDS = [('베이직 1강 · 수익', '세트 · 링크 수익, 장려금, 출금', 'f13FCt_EU-4'), ('베이직 2강 · 제품', '제품 특성과 세트 선택', 'zBolJCHVnJk'),
        ('베이직 3강 · 홍보 기본편', '지인 소개, 온라인 홍보', 'beUwb7w8P2Y'), ('베이직 3강 · 블로그편', '노출 공식, 소통 타깃팅', 'lEUncaZ4IAg'),
        ('베이직 3강 · 인스타편', '후킹 · CTA, 광고 표기', 'FnViGPO4mPY'), ('베이직 3강 · 기타편', '홍보글 재활용, 하루 루틴', '3M6Tq6wMBUw'),
        ('파이업방 룰', '공유 · 피드백 문화', 'MVUbiK9JsL8'), ('레버리지의 마법', '하루 홍보물 1개 + 연락 1명', 'rz5PexKa0TQ')]

MENTOR = f'''
<section class="hero"><div class="wrap">
  <div class="rv">
    <p class="display">Better Together</p>
    <h1 class="h3 mt24" style="font-size:clamp(22px,2.4vw,30px)">한 명의 멘토가 아닌, 전문 마케팅팀 가치멘토팀</h1>
  </div>
  <hr class="hr mt64">
  <div class="row2 mt48 rv">
    <div><div class="label">Vision</div></div>
    <div><h2 class="h3">부업을 소개하는 사람이 아니라, 문의가 들어오는 구조를 함께 만드는 팀</h2>
    <p class="body">가치멘토팀은 가치창업가들이 운영하는 부업 전문 마케팅팀이에요. 퍼널 마케팅, 유료광고, 랜딩페이지, 고객 육성 자동화처럼 혼자서는 막히기 쉬운 실행을 역할을 나눠 함께 맡아요. 본사 교육과 공동체 활동은 대신하지 않고, 그 위에 더해요.</p></div>
  </div>
</div></section>

<section class="sec tight"><div class="wrap">
  <div class="photos3 rail rv">
    {photo("worker-phone", "퇴근 후 소파에서 휴대폰을 보는 직장인")}
    {photo("home-laptop", "집에서 노트북으로 일하는 여성")}
    {photo("senior-tablet", "창가에서 태블릿을 들고 웃는 중년 여성")}
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">Way of work</div></div>
    <div><h2 class="h2">가치멘토팀이 지키는 네 가지</h2></div>
  </div>
  <div class="steps rv">
    <div><b class="n">01</b><h3>말보다 세팅</h3><p>설명으로 끝내지 않고 랜딩페이지 · 메시지 · 홈페이지를 직접 만들어 드려요.</p></div>
    <div><b class="n">02</b><h3>숫자는 기준일과 함께</h3><p>가격 · 단가 · 사례에는 출처와 날짜를 붙여요.</p></div>
    <div><b class="n">03</b><h3>한 명에게 묻지 않게</h3><p>퍼널 · 광고 · 콘텐츠 · 상담을 나눠 맡아, 막히는 지점마다 담당이 있어요.</p></div>
    <div><b class="n">04</b><h3>본사 교육은 그대로</h3><p>공동체 활동을 대신하지 않고, 본사 교육이 다루지 않는 마케팅 실행을 더해요.</p></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">Team</div></div>
    <div><h2 class="h2">역할을 나눈 팀이<br>함께해요</h2></div>
  </div>
  <div class="grid g4 rv">
    <div class="card"><small>총괄 · 전략</small><b>사업 설계</b><p>부업 아이템 사업화, 단계별 시작 설계, 웨비나 · 설명회 운영</p></div>
    <div class="card"><small>퍼널 · 랜딩</small><b>문의가 들어오는 구조</b><p>랜딩페이지 기획 · 제작, 잠재고객 육성 메시지 설계</p></div>
    <div class="card"><small>광고 · SNS</small><b>내 글이 보이게</b><p>유료광고 운영, 블로그 · 인스타 마케팅, 콘텐츠 제작</p></div>
    <div class="card"><small>교육 · 상담</small><b>막힐 때 바로</b><p>AI 활용 교육, 문의 응대 · 구매 전환 피드백</p></div>
  </div>
  {photo("team-plan", "테이블 위 노트북과 퍼널 도표를 함께 보며 계획하는 팀", cls="wide mt48 rv")}
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">Difference</div></div>
    <div><h2 class="h2">본사 교육 위에,<br>마케팅 실행을 더해요</h2><p class="lead mt24">본사 교육은 무료 홍보 루틴까지 다뤄요. 유료 광고는 "궁금하면 찾아보라"로 끝나죠. 가치멘토팀이 채우는 자리가 바로 그 다음이에요.</p></div>
  </div>
  <div class="vs rv">
    <div class="a"><b>본사 교육 · 공동체</b><ul><li>수익 · 제품 · 홍보 1~3강</li><li>블로그 · 인스타 홍보 방법</li><li>파이업방 공유 · 피드백 문화</li><li>하루 30분 활동 루틴</li></ul></div>
    <div class="b"><b>+ 가치멘토팀</b><ul><li>유료광고 → 랜딩페이지 → 잠재고객 DB</li><li>카카오톡 · CRM 자동 육성 메시지</li><li>콜드 DM 없이 문의가 들어오는 구조</li><li>전용 홈페이지 · 콘텐츠 제작 지원</li></ul></div>
  </div>
  {table(["비교", "멘토 1명", "가치멘토팀"], [["도움받는 범위", "멘토 개인의 경험과 시간 안에서", "퍼널 · 광고 · 콘텐츠 · 상담 역할을 나눠서"], ["고객 확보", "지인 소개 · 무료 홍보 위주", "무료 홍보 + 유료광고 · 랜딩페이지 · 자동 육성"], ["멘토가 바쁠 때", "답변이 늦어질 수 있어요", "멘티 단톡방에서 팀이 함께 봐요"], ["내 홍보 자산", "각자 만들어야 해요", "구매 단계별 전용 홈페이지 · 프로그램"]], hi=(3,))}
  <p class="note">멘토를 고르는 기준은 <a href="/guide/how-to-choose-mentor/">부업 멘토 고르는 법</a>에 더 자세히 정리했어요.</p>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">Education</div></div>
    <div><h2 class="h2">결제 후 함께 듣는<br>본사 교육 과정</h2><p class="lead mt16">크리에이터 세트를 구매하면 본사 교육을 순서대로 들을 수 있어요. 가치멘토팀은 강의 내용을 실제 홍보로 옮기도록 단톡방에서 함께 점검해요.</p></div>
  </div>
  <div class="steps rv">
    <div><b class="n">1강</b><h3>수익 구조 배우기</h3><p>세트 · 링크 수익, 등급 · 기여 장려금, 출금과 정산 일정</p></div>
    <div><b class="n">2강</b><h3>제품 배우기</h3><p>룰루뷰 제품 특성, 피부 고민별 세트 선택</p></div>
    <div><b class="n">3강</b><h3>홍보 방법 배우기</h3><p>지인 소개 · 블로그 · 인스타 · 기타 채널 홍보와 하루 활동 루틴</p></div>
    <div><b class="n">+</b><h3>공동체 · 레버리지</h3><p>파이업방 공유 · 피드백 문화, 꾸준히 이어가는 활동 방법</p></div>
  </div>
  <p class="note">교육 영상은 구매 후 제공돼요. 인스타 홍보 시 첫 줄에 #광고 또는 #파이업크리에이터 표기가 필수예요.</p>
</div></section>
'''

# ───────────────────────── 멘티 혜택 (에어비앤비 호스트형) ─────────────────────────
ICON = lambda p: f'<svg viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
BENEFIT = f'''
<section class="hero"><div class="wrap">
  <div class="split">
    <div class="rv">
      <h1 class="h1"><span id="bName">베이직</span>으로 시작하면<br>받는 혜택 <span class="hl"><span id="bCount">2</span>가지</span></h1>
      <div class="seg" role="tablist" aria-label="구매 단계 선택" id="btiers">
        <button role="tab" data-b="0">웨비나</button><button role="tab" data-b="1" class="on">베이직</button><button role="tab" data-b="2">스타터</button><button role="tab" data-b="3">10세트</button><button role="tab" data-b="4">30세트</button>
      </div>
      <ul class="blist" id="bList"><li>블로그 자동 포스팅 프로그램</li><li class="prev">인스타그램 카드뉴스 자동 발행기</li></ul>
      <p class="note">가치멘토팀 확정 기준(2026년 12월 16일). 파이업 본사 혜택과 별개로 가치멘토팀이 드리는 혜택이에요.</p>
      <div class="btns mt32">{cta("pri lg")}</div>
    </div>
    <div class="rv">{photo("call-sofa", "소파에 앉아 웃으며 통화하는 여성", eager=True)}</div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap center">
  <h2 class="h2 rv">같은 파이업이라도<br>누구와 시작하느냐가 달라요</h2>
  <div class="icons3 rv">
    <div><i>{ICON('<circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 19c0-3 3-5 6-5s6 2 6 5M15 14.5c2.5 0 5 1.5 5 4"/>')}</i><h3>전문 마케팅팀</h3><p>한 명의 멘토가 아니라 퍼널 · 광고 · 콘텐츠 · 상담을 나눠 맡은 팀이 함께해요.</p></div>
    <div><i>{ICON('<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8h18M8 21h8"/>')}</i><h3>내 홍보 자산</h3><p>단계에 따라 내 이름 · 내 링크로 운영하는 홈페이지와 자동화 프로그램을 드려요.</p></div>
    <div><i>{ICON('<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path d="M9 12l2 2 4-4"/>')}</i><h3>안심 장치</h3><p>파이업은 가입비 · 유지비가 없고, 판매 · 결제 · 환불은 회사가 직접 해요.</p></div>
  </div>
</div></section>

<section class="sec"><div class="wrap center">
  <div class="rv"><div class="label acc" style="justify-content:center">가치멘토팀 케어</div><h2 class="h2">모든 멘티에게<br>기본으로 드려요</h2></div>
  <ul class="checks rv">
    <li><div>멘티 단톡방 실시간 피드백<span>홍보물 · 문의 응대를 팀이 함께 봐요</span></div></li>
    <li><div>본사 1~3강 교육 연계<span>본사 교육과 공동체 활동은 그대로</span></div></li>
    <li><div>블로그 자동 포스팅 프로그램<span>베이직 1세트부터</span></div></li>
    <li><div>내 시작 방법 무료 설계 상담<span>카톡 채널로 언제든</span></div></li>
  </ul>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv">
    <div><div class="label">All benefits</div></div>
    <div><h2 class="h2">단계별 혜택 전체</h2><p class="lead mt16">위 단계는 아래 단계 혜택을 모두 포함해요.</p></div>
  </div>
  <div class="tiers rv">
    <div><div class="lv"><small>웨비나</small><b>참여자 전원</b><span>무료 설명회</span></div><ul><li>인스타그램 카드뉴스 자동 발행기 (웨비나 마지막에 제공)</li></ul></div>
    <div><div class="lv"><small>베이직</small><b>1세트</b><span>365,000원</span></div><ul><li>블로그 자동 포스팅 프로그램</li></ul></div>
    <div><div class="lv"><small>스타터</small><b>누적 3세트 이상</b><span>크리에이터 세트 + 스타터 세트 1,460,000원</span></div><ul><li>내 이름으로 여는 개인 쇼핑몰 (활동명 × pieup) <a href="https://shop.pie-up.kr/" target="_blank" rel="noopener">예시 보기 ↗</a></li><li>본사 공식 홈페이지와 신제품 · 품절 · 사용후기 1시간마다 자동 연동</li><li class="prev">신청 후 5영업일 안에 오픈 · 1년차 무상 · 2년차부터 연 11만 원(호스팅 · 도메인 · 기본 관리)</li></ul></div>
    <div><div class="lv"><small>아마추어</small><b>10세트</b><span>상담 안내</span></div><ul><li>내 멘토 소개용 홈페이지 <a href="https://pie-up.kr/" target="_blank" rel="noopener">예시 보기 ↗</a> + 개인 쇼핑몰</li><li>멘토 홈페이지에 SEO · GEO 블로그 글을 마케팅팀이 매일 올려 관리</li><li>쇼츠 영상 생성 프로그램</li><li>가치멘토팀 AI 프로그램 12개월 이용</li><li class="prev">신청 후 5영업일 안에 오픈 · 1년차 무상 · 2년차부터 사이트마다 연 11만 원</li></ul></div>
    <div class="top"><div class="lv"><small>라이징</small><b>30세트</b><span>1,095만 원</span></div><ul><li>마케팅 퍼널 복제 세팅: 지금 받고 있는 카톡 메시지 · 랜딩페이지 전체를 내 것으로 (가치멘토팀 기준 산정 가치 6,000만 원)</li><li>자동 메시지 시스템 (가치멘토팀 기준 산정 가치 1,000만 원) + 1년 발송 비용 지원</li><li>가치멘토팀 AI 프로그램 12개월 이용</li><li class="prev">광고 집행비는 본인 부담</li></ul></div>
    <div><div class="lv"><small>통합 패키지</small><b>띄부띄부 + 릴픽스</b><span>549만 원 (본사 공식가)</span></div><ul><li>띄부띄부 · 릴픽스 전용 홈페이지</li><li>전문 마케팅팀의 사업 확장 지원</li><li>가치멘토팀 AI 프로그램 평생 이용</li></ul></div>
  </div>
  <p class="note">가치멘토팀 확정 기준(2026년 12월 16일). 혜택 내용은 이후 변경될 수 있으며, 변경 시 이 페이지에 먼저 반영해요. '상당' · '산정 가치' 금액은 가치멘토팀 자체 산정 기준이며 현금으로 지급하지 않아요. 쇼핑몰 · 멘토 홈페이지의 2년차 관리비(사이트마다 연 11만 원)에는 호스팅 · 도메인 · 기본 관리가 포함돼요.</p>
</div></section>

<section class="sec"><div class="wrap">
  <div class="split">
    <div class="rv"><div class="label">My page</div><h2 class="h2">실제로 운영 중인 페이지를<br>내 것으로 받아요</h2><p class="lead mt24">제품 안내 페이지와 부업 모집 페이지를 내 이름 · 내 가입 링크 · 내 상담 채널로 바꿔 드려요. 제공 범위는 구매 단계에 따라 달라요.</p>
      <div class="btns mt32"><a class="btn line" href="https://shop.pie-up.kr/" target="_blank" rel="noopener">제품 안내 예시 ↗</a><a class="btn line" href="https://leadgeny.kr/lpo.php?seq=4d7a6b794e6a6b78" target="_blank" rel="noopener">부업 모집 예시 ↗</a></div></div>
    <div class="panel gray pb rv" style="margin-top:0;align-items:center">
      <div class="screen" style="width:min(46%,240px)"><img src="/assets/m/shop.webp" alt="제품 안내 페이지 화면 예시" loading="lazy"></div>
      <div class="screen" style="width:min(46%,240px)"><img src="/assets/m/lp2.webp" alt="부업 모집 페이지 화면 예시" loading="lazy"></div>
    </div>
  </div>
</div></section>
'''

# ───────────────────────── 파이업 ─────────────────────────
GRADES = [('베이직 장려금', '신청 즉시', 1), ('스타터 보너스', '3세트', 2), ('아마추어 보너스', '10세트', 3), ('라이징 보너스', '30세트', 4), ('세미 프로 보너스', '50세트', 5),
          ('프로 보너스', '100세트', 6), ('세미마스터즈 보너스', '250세트', 7), ('마스터즈 보너스', '500세트', 8), ('프로마스터즈 보너스', '1,000세트', 9), ('프레지덴셜 보너스', '5,000세트', 10), ('퀸 보너스', '10,000세트', 11)]
SETS = [['<b>기초 주름케어</b><span class="badge">처음이라면</span>', '엑티브 엔케이셀 키트 3종 (정가 440,000원)', '주름 · 탄력, 무엇을 고를지 모를 때'],
        ['<b>기본 피부케어</b>', '딥 클렌저, 트리플 액티브 미스트, 리본 크림', '세안부터 기본을 잡고 싶을 때'],
        ['<b>딥 클렌징 케어</b>', '리본 크림, 딥 클렌저, 케어 필링젤', '번들거림 · 모공이 고민일 때'],
        ['<b>물광메이크업용</b>', '딥 클렌저, 케어 필링젤, 트리플 액티브 미스트', '물광 피부 표현을 원할 때'],
        ['<b>필링 결케어</b>', '케어 필링젤, 스피큘 앰플, 리본 크림', '피부 결 정돈'],
        ['<b>각질제거 피부탈각</b>', '딥 클렌저, 케어 필링젤, 스피큘 앰플', '각질이 많고 피부가 두꺼운 편 (따끔거림 · 1~2주 각질 올라옴 사전 고지)'],
        ['<b>탄력 영양케어</b>', '스킨 트렌스포밍 세럼, 리본 크림, 트리플 액티브 미스트', '영양 · 탄력 관리'],
        ['<b>라이트</b>', '딥 클렌저, 인퓨젠 바디 미스트 · 토너 · 소르베 크림', '가볍고 산뜻한 사용감 (정가 996,000원)']]

PIEUP = f'''
<section class="hero"><div class="wrap">
  <div class="split">
    <div class="rv">
      <div class="crumb"><a href="/">홈</a> · 파이업</div>
      <h1 class="h1">써 보고 알리는<br>화장품 크리에이터, 파이업</h1>
      <p class="lead">룰루뷰 홈케어 화장품 공식 판매처이자 크리에이터 프로그램이에요. 크리에이터 세트 365,000원으로 화장품과 AI 프로그램 2종을 받고, 바로 베이직 등급이 돼요.</p>
      <div class="btns">{cta("pri lg")}<a class="btn sec lg" href="{REF_PIEUP}" target="_blank" rel="noopener">파이업 공식몰 ↗</a></div>
      <p class="lead" style="margin-top:20px">베이직 장려금(1인 누적 35만 원 한도)과 기여 장려금, 소개 적립으로 실제 부담이 거의 없는 구조예요. </p>
    </div>
    <div class="rv">{photo("skincare", "흰색 화장품 병들이 놓인 욕실 선반", eager=True)}</div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">About</div></div><div><h2 class="h2">마케팅 비용을 광고 대행사 대신,<br>써 보고 알리는 회원에게</h2></div></div>
  <div class="grid g3 rv">
    <div class="card fact"><small>시작 비용</small><b>365,000원</b><p>크리에이터 세트, 1인 1회 구매. 12개월 무이자 가정 월 30,417원</p></div>
    <div class="card fact"><small>함께 받는 것</small><b>AI 프로그램 2종</b><p>영상 촬영 가이드 · 홍보글 자동 작성 (광고 표기 · 고유 링크 자동 삽입)</p></div>
    <div class="card fact"><small>안심 장치</small><b>가입비 · 유지비 없음</b><p>교육비, 등급 유지용 의무 구매도 없어요</p></div>
    <div class="card fact"><small>판매 · 결제 · 환불</small><b>회사가 직접</b><p>크리에이터는 주문 · 대금을 받지 않아요</p></div>
    <div class="card fact"><small>소개 실적</small><b>1대1 직접 소개만</b><p>공식 FAQ에 "다단계 아님" 명시</p></div>
    <div class="card fact"><small>배송</small><b>오후 2시 전 당일 발송</b><p>5만 원 이상 무료 배송</p></div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Products</div></div><div><h2 class="h2">크리에이터 세트 8종,<br>피부 고민으로 골라요</h2><p class="lead mt16">모든 세트는 365,000원이고 AI 프로그램 2종, 크리에이터 신청 자격, P포인트 1,000P가 함께 들어 있어요(라이트 세트는 AI 2종 표기 없음).</p></div></div>
  <div class="rv">{table(["세트", "구성", "이런 분께"], SETS, hi=(0,))}</div>
  <p class="note">파이업 공식 사이트 기준(2026년 11월 30일 확인). 룰루뷰 제품은 고농축이라 40~50대에게 잘 맞고, 20~30대 초반은 주 2~3회 영양팩처럼 쓰도록 안내해요. 피부에 따라 사용감은 다를 수 있어요. <a href="/guide/pieup-set-guide/">세트 고르는 법 자세히 보기</a></p>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Reward</div></div><div><h2 class="h2">수익은 네 가지 길로 생겨요</h2></div></div>
  <div class="grid g4 rv">
    <div class="card"><small>① 세트 소개</small><b>30,000원</b><p>내 가입 링크로 가입한 분이 첫 크리에이터 세트를 결제하면, 계정당 1회. 한 번 내 링크로 가입한 분은 평생 내 소개로 남아요.</p></div>
    <div class="card"><small>② 제품 링크</small><b>결제액의 6%</b><p>내 링크로 들어와 48시간 안에 결제하면 첫 구매 · 재구매 모두 적립 (크리에이터 세트 제외).</p></div>
    <div class="card"><small>③ 등급 장려금</small><b>등급별 풀 5%</b><p>배분기준금액의 5%를 등급마다 풀로 잡아 그 등급 달성자끼리 균등 분배. 상위 등급은 하위 등급 풀도 함께 받아요.</p></div>
    <div class="card"><small>④ 기여 장려금</small><b>매일 5%</b><p>그날 기여 활동이 1건 이상 인정된 크리에이터 전원이 등급과 관계없이 균등 분배.</p></div>
  </div>
  <div class="row2 mt64 rv"><div><div class="label">공헌장려금 계산</div></div><div>
    <h3 class="h3">결제금액 − 부가세 − 제품 공급가 − 결제 수수료 = 배분기준금액</h3>
    <p class="body mt16">공헌장려금(등급 장려금 · 기여 장려금)은 '매출'이 아니라 배분기준금액을 기준으로 나눠요. 인스타 · 블로그 · 스레드 홍보 게시물 1건도 기여 활동으로 인정되고, AI 자동 작성 게시물도 인정돼요. 베이직(1세트)도 대상이에요.</p>
    {table(["매출일", "#기여 풀", "#함께 받은 인원", "#1인당"], [["2026년 11월 24일 (화)", "712,505원", "213명", "3,345원"], ["2026년 11월 26일 (목)", "1,389,085원", "236명", "5,885원"]])}
    <p class="note">실제 배분 화면 기준 사례예요. 투자 · 금융상품이 아니에요. 베이직 장려금은 1인 누적 35만 원 한도가 있어요(위 등급은 한도 없음).</p>
  </div></div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Grade</div></div><div><h2 class="h2">등급은 11단계,<br>한 번 오르면 내려가지 않아요</h2></div></div>
  <div class="rv">{table(["등급", "#필요 세트", "#받는 풀 수"], [[f"<b>{g[0]}</b>", g[1], f"{g[2]}개"] for g in GRADES], hi=(1, 3))}</div>
  <div class="grid g3 rv">
    <div class="card"><small>실적 인정</small><b>1세트 = 365,000원</b><p>직접 소개한 분의 누적 구매(첫 결제일부터 180일)가 365,000원을 넘을 때마다 1세트. 쌓인 실적은 180일 뒤에도 유지돼요.</p></div>
    <div class="card"><small>본인 구매</small><b>홍보 인증 필요</b><p>365,000원마다 1세트. 구매한 제품 전부를 홍보 콘텐츠로 만들어 승인받아야 실적이 되고, 등급만 올려 줘요.</p></div>
    <div class="card"><small>정산</small><b>7일 후 확정</b><p>확정 금액만 1만 원 단위로 출금 신청, 월~일 신청분은 다음 주 금요일 지급. 3.3% 원천징수.</p></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Start</div></div><div><h2 class="h2">시작은 이렇게 골라요</h2></div></div>
  <div class="prices rv">
    <div class="price"><h4>베이직 1세트</h4><div class="p">365,000원</div><ul><li>크리에이터가 되는 기본 1세트</li><li>제품 + AI 프로그램 2종</li><li>월 30,417원 × 12개월</li><li>블로그 자동 포스팅 (가치멘토팀)</li></ul><a class="btn sec" href="https://pie-up.com/p/pack-basic?ref=5KKFMDFC" target="_blank" rel="noopener">베이직으로 시작 ↗</a></div>
    <div class="price best"><span class="tag">추천</span><h4>스타터 (베이직 + 스타터 세트)</h4><div class="p">1,460,000원</div><ul><li>크리에이터 세트 365,000원 (1세트)</li><li>+ 크리에이터 승인 후 스타터 세트 1,095,000원 (실적 3.3세트)</li><li>합계 실적 4.3세트 → 스타터 등급 (풀 2개)</li><li>월 121,667원 × 12개월</li><li>내 이름 개인 쇼핑몰 (가치멘토팀)</li></ul><a class="btn pri" href="https://pie-up.com/p/starter-set?ref=5KKFMDFC" target="_blank" rel="noopener">스타터 세트 보기 ↗</a></div>
    <div class="price"><h4>라이징 30세트</h4><div class="p">1,095만 원</div><ul class="perk"><li class="perk-h"><b>가치멘토팀 혜택</b></li><li>마케팅 퍼널 복제 세팅: 지금 받고 있는 카톡 메시지 · 랜딩페이지 전체를 내 이름 · 내 링크로 (가치멘토팀 기준 산정 가치 6,000만 원)</li><li>자동 메시지 시스템 (가치멘토팀 기준 산정 가치 1,000만 원) + 1년 발송 비용 지원</li><li>가치멘토팀 AI 프로그램 12개월 이용</li><li>아래 단계 혜택 모두 포함: 블로그 자동 포스팅 · 개인 쇼핑몰 · 멘토 소개용 홈페이지 · 쇼츠 영상 생성 프로그램</li><li>월 912,500원 × 12개월</li><li>광고 집행비는 본인 부담</li></ul>{cta("sec", "상담으로 시작")}</div>
  </div>
  <p class="note">구매 버튼은 파이업 공식몰(pie-up.com)로 연결돼요. 스타터 세트는 크리에이터로 승인된 분만 살 수 있는 재구매 패키지라, 먼저 크리에이터 세트(1세트)를 구매해 크리에이터가 된 뒤 추가로 구매해요(공식몰 기준, 2026년 12월 10일 확인). 할부 금액은 무이자 할부 가정 단순 계산이며 카드사별 조건이 달라요. 10 · 30세트는 구매한 제품을 모두 홍보 인증해야 실적이 되고, 1회 100만 원 이상 구매 시 사용 목적 소명이 필요해요. 월 구매 한도 2,000만 원. 단계별 혜택은 <a href="/benefit/">멘티 혜택</a>에서 확인하세요.</p>
</div></section>
'''

# ───────────────────────── 띄부띄부 (배민커넥트형) ─────────────────────────
DDBU = f'''
<section class="hero"><div class="wrap">
  <div class="rv">
    <div class="crumb"><a href="/">홈</a> · 띄부띄부</div>
    <h1 class="h1">원하는 시간에, 원하는 만큼만<br>띄부띄부 AI 원고 부업</h1>
    <p class="lead">'띄어쓰기 부업'에서 나온 이름이에요. AI 원고 도구로 광고주가 의뢰한 업체 홍보글을 쓰거나 검수하고, 매주 정산받아요.</p>
    <div class="btns">{cta("pri lg")}<a class="btn sec lg" href="/guide/what-is-ddbu/">시작 순서 보기</a></div>
  </div>
  {photo("writing-sofa", "소파에서 노트북으로 글을 쓰는 여성", cls="wide mt64 rv", eager=True)}
</div></section>

<section class="sec tight"><div class="wrap">
  <div class="promise rv">
    <div><small>시간</small><b>하루 1시간도, 주말도,<br>퇴근 후에도</b><p>일감은 희망할 때만 골라서 해요. 정해진 출근 시간이 없어요.</p></div>
    <div><small>기기</small><b>처음엔 PC로,<br>익숙해지면 스마트폰으로</b><p>손에 익으면 이동 중에도 일감을 처리하는 분이 많아요.</p></div>
    <div><small>초보</small><b>키워드만 넣으면<br>AI가 초안부터</b><p>업체 · 글 유형 · 말투를 고르면 AI 도구가 목차와 초안을 먼저 만들어 줘요.</p></div>
    <div><small>성장</small><b>지정작가가 되면<br>단가가 올라가요</b><p>트레이닝과 블로그 포트폴리오를 거쳐 지정작가가 되면 건당 단가가 높아져요.</p></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap center">
  <div class="rv"><div class="label acc" style="justify-content:center">실제 일감 화면</div><h2 class="h2">본사 일감이 계속 올라와요</h2><p class="lead">공식 사이트 메인에 잔여 일감 185,682건이 표시돼 있어요(2026년 11월 30일 조회). 1인 150건 일감 보장제도 운영돼요.</p></div>
  <div class="panel rv">
    <div class="fig"><div class="device">{vid("ilgam.mp4", "스크롤해도 계속 이어지는 일감 목록 화면")}</div></div>
    <div class="fig"><div class="device">{vid("hyup.mp4", "일감마다 수익금이 표시된 협찬 신청 화면")}</div></div>
  </div>
  <p class="note">촬영 시점 화면이에요. 일감 수와 단가는 본사 사업 상황에 따라 조정될 수 있어요.</p>
</div></section>

<section class="sec"><div class="wrap">
  <div class="feat rv">
    <div><div class="label">Smart draft</div><h2 class="h3">업체와 말투만 고르면<br>목차와 초안이 나와요</h2><p class="body">스마트초안은 업체 · 글 유형 · 글자수 · 말투를 고르면 목차를 뽑고 원고 초안을 만들어 줘요. 다듬는 데 집중하면 돼요.</p></div>
    <div class="media"><div class="screen" style="width:260px">{vid("smart.mp4", "스마트초안 작업 화면")}</div></div>
  </div>
  <hr class="hr">
  <div class="feat rev rv">
    <div><div class="label">Smart draft pro</div><h2 class="h3">소개 내용을 넣으면<br>목차부터 원고까지</h2><p class="body">스마트초안 프로는 업체 소개 내용을 바탕으로 목차부터 짜서 원고를 완성해요. 레전드프로 · 베테랑프로 패키지에 들어 있어요.</p></div>
    <div class="media"><div class="screen" style="width:260px">{vid("pro.mp4", "스마트초안 프로 작업 화면")}</div></div>
  </div>
  <hr class="hr">
  <div class="feat rv">
    <div><div class="label">Line break</div><h2 class="h3">모바일에서 읽기 좋게<br>자동 줄바꿈</h2><p class="body">14~30자 단위로 문장을 나눠 블로그 원고를 모바일에서 읽기 좋게 정리해요. 글자수 세기 · 단어 분석 · 텍스트 머지는 무료 도구예요.</p></div>
    <div class="media"><div class="screen" style="width:260px">{vid("wrap.mp4", "자동 줄바꿈 작업 화면")}</div></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Pay</div></div><div><h2 class="h2">한 건에 얼마일까요</h2></div></div>
  <div class="rv">{table(["용역", "#건당 단가"], [["해외 환경 용역 · 베테랑 · 레전드 일반회원", "4,000~18,000원"], ["해외 환경 용역 · 지정작가", "8,000~35,000원"], ["향후 계획", "최고 50,000원 예정"], ["기타 용역", "해외 투어(촬영 · 리뷰), 상품 판매 용역"]], hi=(1,))}</div>
  <div class="media mt48 rv" style="display:flex;justify-content:center"><div class="screen" style="max-width:900px"><img src="/assets/m/gumsu.webp" alt="띄부띄부 검수 일감 목록 313페이지와 종합 일감 목록 902페이지, 단가 8,000원과 18,000원" loading="lazy"></div></div>
  <p class="cap">검수 일감 313페이지(건당 8,000원) · 종합 일감 902페이지(건당 18,000원), 촬영 시점 화면</p>
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Package</div></div><div><h2 class="h2">띄부띄부 패키지 가격</h2></div></div>
  <div class="prices rv">
    <div class="price best"><span class="tag">통합 패키지에 포함</span><h4>레전드프로</h4><div class="p">449만 원</div><ul><li>스마트초안 플러스 · 프로</li><li>자동 줄바꿈 · 텍스트 머지</li><li>글자수 세기 · 단어 분석기</li></ul></div>
    <div class="price"><h4>레전드</h4><div class="p">399만 원</div><ul><li>스마트초안 플러스 · 스마트초안</li><li>기본 도구</li></ul></div>
    <div class="price"><h4>베테랑프로</h4><div class="p">329만 원</div><ul><li>스마트초안 프로 · 스마트초안</li><li>기본 도구</li></ul></div>
    <div class="price"><h4>베테랑</h4><div class="p">299만 원</div><ul><li>스마트초안</li><li>기본 도구</li></ul></div>
    <div class="price"><h4>루키</h4><div class="p">99만 원</div><ul><li>기본 도구만</li><li>용역 업무 불가</li></ul></div>
  </div>
  <p class="note">띄부띄부 공식 사이트 기준(2026년 11월 30일 조회). 스마트초안 계열은 회당 95P, 자동 줄바꿈 45P. 회사가 10,000포인트를 지급한 다음 날부터 7일 이내 환불 요청이 가능하지만, 프로그램을 1회 이상 사용하면 환불이 불가해요.</p>
  <div class="row2 mt64 rv"><div><div class="label">Referral</div></div><div><h2 class="h3">띄부띄부를 소개하면 생기는 수익</h2></div></div>
  <div class="rv">{REFER}</div>
</div></section>
'''

# ───────────────────────── 릴픽스 (Vrew형) ─────────────────────────
REELFIX = f'''
<section class="hero center"><div class="wrap">
  <div class="rv">
    <p class="h3 muted" style="font-weight:600">AI가 대본을 영상으로</p>
    <h1 class="h1 mt8">누구나 숏폼을<br>쉽고 빠르게, 릴픽스</h1>
    <p class="lead mt24">대본을 넣으면 <b style="color:var(--ink)">씬 구성 · 이미지 · 나레이션</b>을 자동으로 만들고,<br><b style="color:var(--ink)">자막</b>까지 입혀 릴스 · 쇼츠 · 유튜브용으로 바로 내려받아요.</p>
    <div class="btns">{cta("pri lg")}<a class="btn line lg" href="/guide/what-is-reelfix/">시작 순서 보기</a></div>
  </div>
  <div class="panel rv">
    <div class="fig"><div class="device">{vid("short.mp4", "릴픽스로 만든 숏폼 9:16 영상 예시")}</div></div>
    <div class="fig"><div class="device">{vid("rf.mp4", "릴픽스 영상 일감 목록 휴대폰 화면")}</div></div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="center rv"><h2 class="h2">대본만 넣으면 영상이 완성돼요</h2><p class="lead">네 단계면 끝나요. 촬영도, 편집 프로그램도 필요 없어요.</p></div>
  <div class="grid g4 rv">
    <div class="card"><small>01</small><b>대본 입력</b><p>직접 쓰거나 대본 스튜디오로 초안을 만들어요.</p></div>
    <div class="card"><small>02</small><b>자동 생성</b><p>씬 구성 · 이미지 · 나레이션을 AI가 만들어요.</p></div>
    <div class="card"><small>03</small><b>자막 꾸미기</b><p>자동 자막에 다양한 폰트를 입혀요.</p></div>
    <div class="card"><small>04</small><b>다운로드</b><p>릴스 · 쇼츠 · 유튜브용으로 바로 내려받아요.</p></div>
  </div>
  <div class="feat rv">
    <div class="media"><div class="screen" style="width:100%">{vid("wide.mp4", "릴픽스로 만든 가로 16:9 영상 예시")}</div></div>
    <div><div class="label">Format</div><h2 class="h3">세로 숏폼도,<br>가로 유튜브 영상도</h2><p class="body">세로 9:16(틱톡 · 릴스 · 쇼츠)과 가로 16:9(유튜브 본편)를 모두 만들어요. 유튜브 Outliner로 롱폼 구성을 먼저 잡을 수도 있어요(MASTER 이상).</p></div>
  </div>
  <hr class="hr">
  <div class="feat rev rv">
    {photo("video-cafe", "카페에서 휴대폰으로 세로 영상을 편집하는 남성", cls="ph r43")}
    <div><div class="label">Work</div><h2 class="h3">원하면 영상 일감까지</h2><p class="body">트레이닝 약 2~3일 뒤부터 영상 일감을 받을 수 있어요. 메인 사이트에는 용역 일감 2,000~120,000원, 협찬 일감 12,000~300,000원 범위가 표기돼 있어요. 광고주를 직접 연결하면 의뢰비의 20%가 고정 수익으로 표기돼 있어요. 일감은 선택이에요.</p></div>
  </div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Features</div></div><div><h2 class="h2">영상 만드는 데 필요한 기능,<br>한곳에 있어요</h2></div></div>
  <div class="grid g4 rv">
    <div class="card"><b>숏폼 · 롱폼 AI 영상</b><p>세로와 가로를 모두 만들어요.</p></div>
    <div class="card"><b>대본 스튜디오</b><p>주제만 정하면 대본 초안을 함께 써요.</p></div>
    <div class="card"><b>자동 나레이션 · 자막</b><p>목소리와 자막을 자동으로 입혀요.</p></div>
    <div class="card"><b>영상 에디터</b><p>씬 순서 · 이미지 · 자막을 직접 다듬어요.</p></div>
    <div class="card"><b>유튜브 Outliner</b><p>롱폼 영상 구성을 먼저 잡아 줘요. (MASTER 이상)</p></div>
    <div class="card"><b>광고릴스 AI</b><p>제품 · 업체 홍보용 릴스를 만들어요. (PRO PLUS 이상)</p></div>
    <div class="card"><b>협찬 촬영 가이드 AI</b><p>협찬 촬영 구성을 안내해요. (PRO PLUS 이상)</p></div>
    <div class="card"><b>한 번 결제로 평생 사용</b><p>튜토리얼 보너스 10,000P를 드려요.</p></div>
  </div>
</div></section>

<section class="sec"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Pay</div></div><div><h2 class="h2">편집자 등급이 오르면<br>단가가 올라가요</h2></div></div>
  <div class="rv">{table(["일감", "#새싹 · 주니어", "#시니어", "#리드"], [["영상", "1,200원 (+픽 300)", "2,500원 (+1,500)", "4,000원 (+2,000)"], ["이펙트", "500원", "1,000원", "1,500원"], ["대본", "건당 500원", "", ""], ["크리에이터 전용", "6,000~30,000원", "", ""]], hi=(3,))}</div>
  <p class="note">reel-fix.com 공개 단가 기준(2026-09-22). 편집자 등급: 새싹 → 주니어 → 시니어 → 리드, 회원 등급: 일반 → 크리에이터 → 대표크리에이터. 일감은 선택이에요.</p>
  <div class="row2 mt64 rv"><div><div class="label">Package</div></div><div><h2 class="h2">릴픽스 패키지 가격</h2></div></div>
  <div class="prices rv">
    <div class="price"><h4>PRO</h4><div class="p">298만 원</div><ul><li>AI 영상 제작 기본 기능</li></ul></div>
    <div class="price"><h4>PRO PLUS</h4><div class="p">329만 원</div><ul><li>+ 광고릴스 AI</li><li>+ 협찬 촬영 가이드 AI</li></ul></div>
    <div class="price"><h4>MASTER</h4><div class="p">398만 원</div><ul><li>+ 유튜브 Outliner</li><li>+ 심화 과정</li></ul></div>
    <div class="price best"><span class="tag">대표 추천 · 통합 패키지 포함</span><h4>MASTER PLUS</h4><div class="p">449만 원</div><ul><li>Outliner + 광고릴스 AI</li><li>+ 협찬 촬영 가이드 AI</li></ul></div>
  </div>
  <p class="note">릴픽스 공식 사이트 기준(2026년 12월 3일 확인). 일시불 · 계좌이체 · 여러 카드 분할 · 12개월 할부 가능, 가격은 상담 시점에 따라 바뀔 수 있어요. 환불 규정은 결정 전 상담에서 꼭 확인하세요.</p>
  <div class="row2 mt64 rv"><div><div class="label">Referral</div></div><div><h2 class="h3">릴픽스를 소개하면 생기는 수익</h2></div></div>
  <div class="rv">{REFER}</div>
</div></section>
'''

# ───────────────────────── 통합 패키지 ─────────────────────────
BUNDLE = f'''
<section class="hero"><div class="wrap">
  <div class="rv">
    <div class="crumb"><a href="/">홈</a> · 통합 패키지</div>
    <h1 class="h1">글 일감과 영상 일감을 한 번에,<br>띄부띄부 + 릴픽스 통합 패키지</h1>
    <p class="lead">띄부띄부와 릴픽스는 같은 회사의 서비스예요. 둘을 함께 하면 쓸 수 있는 도구와 받을 수 있는 일감이 함께 넓어져요.</p>
  </div>
  <div class="vs rv" style="margin-top:56px">
    <div class="a"><span class="muted">본사 공식 통합 특별가 · <s>정가 898만 원</s></span><p class="bignum mt8">549만 원</p><ul><li>릴픽스 MASTER PLUS 전체 (449만 원 구성)</li><li>띄부띄부 레전드프로 전체 (449만 원 구성)</li><li>한 번 결제로 평생 사용</li><li>월 457,500원 × 12개월 (무이자 가정)</li></ul></div>
    <div class="b"><span style="color:#8b95a1">가치멘토팀이 더하는 것</span><p class="h2 mt8" style="color:#fff">전용 홈페이지와<br>마케팅팀 지원</p><ul><li>띄부띄부 · 릴픽스 전용 홈페이지</li><li>전문 마케팅팀의 사업 확장 지원</li><li>가치멘토팀 AI 프로그램 평생 이용</li></ul></div>
  </div>
  <div class="btns mt32 rv">{cta("pri lg")}</div>
</div></section>

<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Compare</div></div><div><h2 class="h2">따로 사면 898만 원,<br>함께 사면 549만 원</h2></div></div>
  <div class="rv">{table(["구분", "구성", "#가격"], [["릴픽스 단품", "MASTER PLUS", "449만 원"], ["띄부띄부 단품", "레전드프로", "449만 원"], ["<b>통합 패키지</b>", "MASTER PLUS + 레전드프로 전체", "549만 원"]], hi=(2,))}</div>
  <p class="note">549만 원은 본사 공식가이며 가치멘토팀 할인가가 아니에요. 할부는 무이자 가정 단순 계산이에요. 단품 구매 시 가치멘토팀 지원 범위는 상담에서 안내해요. 결정 전에 환불 규정, 소개 수수료 환수 조건, 일감 · 단가 조정 가능성을 꼭 확인하세요.</p>
</div></section>

<section class="sec" id="refer"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Referral</div></div><div><h2 class="h2">일하는 수익에<br>소개 수익까지</h2><p class="lead mt16">띄부띄부 · 릴픽스를 지인에게 소개하면, 본사 기준에 따라 실적 1건당 소개 수수료가 생겨요.</p></div></div>
  <div class="rv">{REFER}</div>
  <div class="grid g2 rv">
    <div class="card"><small>파이업</small><b>세트 소개 30,000원</b><p>파이업 크리에이터 세트 소개는 계정당 1회 30,000원, 제품 링크는 결제액의 6%예요.</p></div>
    <div class="card"><small>할부</small><b>12개월 할부 가능</b><p>449만 원 패키지는 월 약 374,167원, 549만 원은 월 457,500원(무이자 가정)이에요.</p></div>
  </div>
</div></section>
'''

# ───────────────────────── 가이드 목록 ─────────────────────────
_BLOG = sorted([a for a in ARTICLES if a.get('blog')], key=lambda a: a['date'], reverse=True)
GUIDE_NEW = (f'''<section class="sec tight" id="g-new"><div class="wrap">
  <div class="row2 rv"><div><div class="label acc">New</div></div><div><h2 class="h2">새로 올라온 이야기</h2><p class="lead">매일 한 편씩 새 부업 이야기를 올려요.</p></div></div>
  <div class="glist rv">{''.join(_gcard(a) for a in _BLOG[:6])}</div>
</div></section>''') if _BLOG else ''

GUIDE = GUIDE_NEW + ''.join(
    f'''<section class="sec tight{' gray' if i % 2 else ''}" id="g-{gk}"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Guide {i + 1:02d}</div></div><div><h2 class="h2">{gname}</h2><p class="lead">{gsub}</p></div></div>
  <div class="glist rv">{''.join(_gcard(a) for a in ARTICLES if a['group'] == gk)}</div>
</div></section>''' for i, (gk, gname, gsub) in enumerate(GROUPS))

# ───────────────────────── 페이지 목록 ─────────────────────────
# ───────────────────────── 공식 교육센터 (사용자 지시 2026-12-13, 본사 구두 허락 기준) ─────────────────────────
# 로그인이 필요한 교육생 페이지는 따로 연결 예정 → EDU_LOGIN 에 주소를 넣으면 버튼이 활성화된다.
EDU_LOGIN = {'pieup': '', 'ddbu': '', 'reelfix': ''}


def edu_body(kind):
    if kind == 'pieup':
        name, crumb, lead = '파이업', '파이업 공식 교육센터', '파이업 교육생이 크리에이터 세트로 시작해 제품 이해, 홍보 콘텐츠, 등급 성장까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 가치멘토팀 전문 마케팅팀이 함께해요.'
        steps = [('크리에이터 세트로 시작', '베이직(1세트 365,000원)부터 시작하고, 크리에이터 신청은 선택이에요.'), ('수익 · 제품 이해', '세트 소개 · 링크 · 등급 · 기여 장려금 구조와 제품을 익혀요.'),
                 ('홍보 콘텐츠 만들기', '블로그 · 인스타 등 내 채널에 제품 홍보 콘텐츠를 올려요.'), ('등급 성장', '직접 소개 실적이 쌓이면 베이직 → 스타터 → 아마추어로 올라가요.')]
        more, guide = '/pieup/', '/guide/what-is-pieup/'
    elif kind == 'ddbu':
        name, crumb, lead = '띄부띄부', '띄부띄부 공식 교육센터', '띄부띄부 교육생이 트레이닝부터 일감, 지정작가 과정까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 가치멘토팀 전문 마케팅팀이 함께해요.'
        steps = [('트레이닝', 'AI 원고 도구 사용법과 일감 기준을 익혀요.'), ('블로그 포트폴리오', '내 블로그에 원고를 쌓아 실력을 보여 줘요.'),
                 ('일감 선택 · 매주 정산', '원하는 만큼 일감을 골라 하고, 수행분은 매주 정산돼요.'), ('지정작가 승급', '승급하면 건당 단가가 올라가요.')]
        more, guide = '/ddbu/', '/guide/what-is-ddbu/'
    else:
        name, crumb, lead = '릴픽스', '릴픽스 공식 교육센터', '릴픽스 교육생이 AI 영상 제작부터 영상 일감, 편집자 등급까지 단계별로 배우는 곳이에요. 한 명의 멘토가 아닌 가치멘토팀 전문 마케팅팀이 함께해요.'
        steps = [('제작 흐름 익히기', '대본 입력 → 자동 생성 → 자막 → 다운로드 4단계를 배워요.'), ('트레이닝 (약 2~3일)', '일감 기준에 맞춰 영상을 만들어 봐요.'),
                 ('영상 일감 선택', '원하는 만큼 영상 · 대본 · 이펙트 일감을 골라 해요.'), ('편집자 등급 상승', '새싹 → 주니어 → 시니어 → 리드로 오르면 단가가 올라가요.')]
        more, guide = '/reelfix/', '/guide/what-is-reelfix/'
    url = EDU_LOGIN[kind]
    login = (f'<a class="btn line lg" href="{url}" rel="nofollow">교육생 로그인</a>' if url
             else '<span class="btn line lg" aria-disabled="true" style="opacity:.55;cursor:default">교육생 로그인 · 준비 중</span>')
    cards = ''.join(f'<div class="card"><small>0{i}</small><b>{t}</b><p>{d}</p></div>' for i, (t, d) in enumerate(steps, 1))
    return f'''
<section class="hero"><div class="wrap rv">
  <div class="crumb"><a href="/">홈</a> · {crumb}</div>
  <h1 class="h1">{crumb}</h1>
  <p class="lead">{lead}</p>
  <div class="btns mt32">{login}{cta("pri lg")}</div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Course</div></div><div><h2 class="h2">{name} 교육 과정</h2><p class="lead">교육생 전용 자료는 로그인 후 볼 수 있어요.</p></div></div>
  <div class="grid g4 rv">{cards}</div>
  <p class="note">{name} 공식 사이트 공개 자료 기준. 일감은 선택이며 수익을 보장하지 않아요. 일감 수와 단가는 본사 사정에 따라 바뀔 수 있어요.</p>
</div></section>
<section class="sec gray"><div class="wrap">
  <div class="row2 rv"><div><div class="label">Support</div></div><div><h2 class="h2">교육센터에서 함께하는 것</h2></div></div>
  <div class="grid g3 rv">
    <div class="card"><b>교육생 전용 자료</b><p>단계별 자료를 로그인 후 언제든 다시 볼 수 있어요.</p></div>
    <div class="card"><b>전문 마케팅팀 지원</b><p>퍼널 · 랜딩, 광고 · SNS, 교육 · 상담을 팀이 나눠 맡아요.</p></div>
    <div class="card"><b>전용 홈페이지</b><p>{name} 전용 홈페이지를 만들어 드려요. 대상과 범위는 상담에서 안내해요.</p></div>
  </div>
  <div class="btns mt32 rv"><a class="btn line" href="{more}">{name} 부업 알아보기</a><a class="btn line" href="{guide}">{name} 시작 순서</a></div>
</div></section>
'''


EDU_FAQ = {
    'pieup': [('파이업 공식 교육센터는 누가 이용하나요?', '가치멘토팀과 함께 파이업을 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡 상담으로 안내해요.'),
              ('본사 교육과 무엇이 다른가요?', '본사 교육(베이직 1강 수익 · 2강 제품 · 3강 홍보)은 크리에이터 세트를 구매한 분께 본사가 제공해요. 교육센터는 그 위에 가치멘토팀이 실행 자료와 마케팅팀 지원을 더해요.')],
    'ddbu': [('띄부띄부 공식 교육센터는 누가 이용하나요?', '가치멘토팀과 함께 띄부띄부를 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡 상담으로 안내해요.'),
             ('교육을 받으면 바로 일감을 할 수 있나요?', '트레이닝과 블로그 포트폴리오 단계를 거친 뒤 일감을 고를 수 있어요. 일감은 선택이고 수익은 보장되지 않아요. 루키 패키지는 용역 업무를 할 수 없어요.')],
    'reelfix': [('릴픽스 공식 교육센터는 누가 이용하나요?', '가치멘토팀과 함께 릴픽스를 시작한 교육생이 로그인해서 이용해요. 로그인 페이지는 준비 중이며, 지금은 카톡 상담으로 안내해요.'),
                ('교육을 받으면 언제부터 영상 일감을 할 수 있나요?', '릴픽스 공개 자료 기준으로 트레이닝 약 2~3일 뒤부터 영상 일감을 받을 수 있어요. 일감은 선택이고 수익은 보장되지 않아요.')],
}


PAGES = [
 dict(path='/', title='파이업 · 띄부띄부 · 릴픽스 부업 | 가치멘토팀 – 한 명의 멘토가 아닌 전문 마케팅팀',
      desc='파이업 부업, 띄부띄부 AI 원고 부업, 릴픽스 AI 영상 부업을 가치멘토팀과 시작하세요. 파이업 · 띄부띄부 · 릴픽스의 시작 비용, 수익 구조, 단계별 멘티 혜택을 정리했어요.',
      body=HOME, faq=faqs('official', 'pieup_what', 'free', 'basic_only', 'course', 'mlm', 'cost', 'mentee'), prio='1.0'),
 dict(path='/mentor/', title='파이업 · 띄부띄부 · 릴픽스 가치멘토팀 소개 – 부업 멘토 1명이 아닌 전문 마케팅팀', crumb='가치멘토팀',
      desc='가치멘토팀은 파이업 · 띄부띄부 · 릴픽스 부업을 돕는 가치창업가들의 부업 전문 마케팅팀으로, 퍼널·랜딩, 광고·SNS, 교육·상담 역할을 나눴어요. 본사 교육 위에 유료광고, 랜딩페이지, 잠재고객 육성을 더해요.',
      body=MENTOR, faq=faqs('hq', 'mentee', 'official'), prio='0.9'),
 dict(path='/benefit/', title='파이업 · 띄부띄부 · 릴픽스 멘티 혜택 – 구매 단계별 베네핏 안내', crumb='멘티 혜택',
      desc='파이업 베이직 · 스타터 · 10세트 · 30세트부터 띄부띄부 · 릴픽스 통합 패키지까지 가치멘토팀 멘티가 받는 단계별 혜택을 정리했어요. 블로그 자동 포스팅, 전용 홈페이지, 퍼널 복제 세팅.',
      body=BENEFIT, faq=faqs('mentee', 'fee'), prio='0.9'),
 dict(path='/pieup/', title='파이업 부업 총정리 – 크리에이터 세트 · 수익 구조 · 등급', crumb='파이업',
      desc='파이업 크리에이터 세트 8종(365,000원), 4가지 수익 구조, 공헌장려금 계산법, 11단계 등급, 정산과 환불까지 공식 사이트 기준으로 정리했어요. 2026년 12월 기준.',
      body=PIEUP, faq=faqs('pieup_what', 'free', 'basic_only', 'limit', 'mlm', 'fee', 'basic', 'tax', 'skin', 'pieup_refund'), prio='0.9'),
 dict(path='/ddbu/', title='띄부띄부 부업 – AI 원고 일감 · 단가 · 패키지 가격', crumb='띄부띄부',
      desc='띄부띄부 AI 원고 부업의 실제 일감 화면, AI 원고 도구, 건당 단가(4,000~35,000원), 패키지 가격(99만~449만 원), 환불 조건을 정리했어요. 2026년 11월 기준.',
      body=DDBU, faq=faqs('ddbu_what', 'phone', 'mpocket', 'ddbu_refund'), prio='0.9'),
 dict(path='/reelfix/', title='릴픽스 부업 – AI 영상 일감 · 편집자 단가 · 패키지 가격', crumb='릴픽스',
      desc='릴픽스 AI 영상 부업의 제작 흐름, 숏폼·가로 영상 예시, 편집자 등급별 단가, 패키지 가격(298만~449만 원)을 정리했어요. 2026년 12월 기준.',
      body=REELFIX, faq=faqs('reelfix_what', 'diff', 'reelfix_refund'), prio='0.9'),
 dict(path='/bundle/', title='띄부띄부 + 릴픽스 통합 패키지 549만 원과 소개 수익', crumb='통합 패키지',
      desc='띄부띄부 레전드프로와 릴픽스 MASTER PLUS를 함께 받는 본사 공식 통합 패키지(549만 원, 정가 898만 원)와 소개 수수료 기준, 꼭 확인할 조건을 정리했어요.',
      body=BUNDLE, faq=faqs('diff', 'ddbu_refund', 'reelfix_refund'), prio='0.8'),
 dict(path='/pieup-edu/', title='파이업 공식 교육센터 – 크리에이터 세트 · 수익 구조 · 홍보 · 등급 과정', crumb='파이업 공식 교육센터',
      desc='파이업 공식 교육센터는 가치멘토팀이 운영하는 파이업 교육생 학습 공간이에요. 크리에이터 세트 시작, 수익 구조와 제품 이해, 홍보 콘텐츠, 등급 성장까지 단계별 교육 과정을 안내해요.',
      body=edu_body('pieup'), faq=EDU_FAQ['pieup'] + faqs('pieup_what', 'fee', 'pieup_refund'), prio='0.8'),
 dict(path='/ddbu-edu/', title='띄부띄부 공식 교육센터 – 트레이닝 · 일감 · 지정작가 과정', crumb='띄부띄부 공식 교육센터',
      desc='띄부띄부 공식 교육센터는 가치멘토팀이 운영하는 띄부띄부 교육생 학습 공간이에요. 트레이닝, 블로그 포트폴리오, 일감, 지정작가 승급까지 단계별 교육 과정을 안내해요.',
      body=edu_body('ddbu'), faq=EDU_FAQ['ddbu'] + faqs('ddbu_what', 'ddbu_refund'), prio='0.8'),
 dict(path='/reelfix-edu/', title='릴픽스 공식 교육센터 – AI 영상 제작 · 영상 일감 · 편집자 등급 과정', crumb='릴픽스 공식 교육센터',
      desc='릴픽스 공식 교육센터는 가치멘토팀이 운영하는 릴픽스 교육생 학습 공간이에요. AI 영상 제작 흐름, 트레이닝, 영상 일감, 편집자 등급까지 단계별 교육 과정을 안내해요.',
      body=edu_body('reelfix'), faq=EDU_FAQ['reelfix'] + faqs('reelfix_what', 'reelfix_refund'), prio='0.8'),
 dict(path='/faq/', title='파이업 · 띄부띄부 · 릴픽스 자주 묻는 질문', crumb='FAQ',
      desc='파이업 다단계 여부, 가입비, 수익 보장, 세금, 제품 사용감, 띄부띄부·릴픽스 차이와 환불까지 자주 묻는 질문에 공식 자료 기준으로 답했어요.',
      hero=('파이업 · 띄부띄부 · 릴픽스<br>자주 묻는 질문', '다단계 여부, 비용, 수익, 세금, 제품 사용감, 환불까지 공식 자료 기준으로 답했어요.'),
      body='', faq=[F[k] for k in F], prio='0.8'),
 dict(path='/guide/', title='파이업 · 띄부띄부 · 릴픽스 부업 가이드 – AI 부업 · 재택부업 · 직장인 투잡', crumb='부업 가이드',
      desc='파이업 등급 · 비용, 띄부띄부 · 릴픽스 시작 방법부터 AI 부업 종류, 재택부업 · 직장인 투잡 · 주부 부업 고르는 법, 다단계 구별법까지 공식 자료 기준으로 정리했어요.',
      hero=('부업 가이드', 'AI 부업 · 재택부업부터 파이업 · 띄부띄부 · 릴픽스까지, 시작 전에 가장 많이 묻는 내용을 공식 자료 기준으로 정리했어요.'),
      body=GUIDE, faq=None, prio='0.8'),
]
for a in ARTICLES:
    PAGES.append(dict(path=f'/guide/{a["slug"]}/', title=a['title'], desc=a['desc'], article=a, faq=a['faq'], prio='0.7', crumb=a['title']))


# ───────────────────────── 템플릿 ─────────────────────────
LOGO = ('<svg viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="#111"/>'
        '<path d="M7.5 16.5l3.6-3.6 2.8 2.8 4.6-5.2" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')


SEARCH_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L20 20"/></svg>'
X_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
POPULAR = ['파이업', '띄부띄부', '릴픽스', '재택부업', '직장인 투잡', 'AI 부업', '다단계', '블로그']


def gnb(path):
    def cur(h):
        return ' aria-current="page"' if path.startswith(h) else ''
    # PC 상단 메뉴는 폭이 좁아 교육센터 2개를 '공식 교육센터' 하나로 묶고, 펼침 메뉴 · 모바일 메뉴 · 푸터에는 2개 이름을 모두 보여 준다.
    top = [x for x in NAV if not x[0].endswith('-edu/')]
    edu_cur = ' aria-current="page"' if path.endswith('-edu/') else ''
    links = ''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in top) + f'<a href="/pieup-edu/"{edu_cur}>공식 교육센터</a>'
    ext = (f'<a href="{REF_PIEUP}" target="_blank" rel="noopener">파이업 공식몰</a>'
           '<a href="https://www.띄부띄부.com" target="_blank" rel="noopener">띄부띄부</a><a href="https://www.릴픽스.com" target="_blank" rel="noopener">릴픽스</a>')
    mega = (
        '<div><h4>가치멘토팀</h4><a href="/mentor/">가치멘토팀 소개</a><a href="/benefit/">멘티 혜택</a><a href="/faq/">자주 묻는 질문</a>'
        f'<a href="{KAKAO}" target="_blank" rel="noopener">카톡 상담하기</a></div>'
        '<div><h4>부업 시작하기</h4><a href="/pieup/">파이업</a><a href="/ddbu/">띄부띄부</a><a href="/reelfix/">릴픽스</a><a href="/bundle/">통합 패키지</a></div>'
        '<div><h4>교육센터</h4><a href="/pieup-edu/">파이업 공식 교육센터</a><a href="/ddbu-edu/">띄부띄부 공식 교육센터</a><a href="/reelfix-edu/">릴픽스 공식 교육센터</a></div>'
        '<div><h4>부업 가이드</h4>' + ''.join(f'<a href="/guide/#g-{k}">{n}</a>' for k, n, _ in GROUPS) + '<a href="/guide/">전체 가이드</a></div>'
        f'<div><h4>공식 사이트</h4>{ext}</div>')
    dlinks = ''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in [('/', '홈')] + NAV + [('/faq/', '자주 묻는 질문')])
    chips = ''.join(f'<button type="button">{w}</button>' for w in POPULAR)
    return (f'<div class="util"><div class="wrap"><span>Better Together · {BRAND}</span><nav aria-label="빠른 링크"><a href="/faq/">자주 묻는 질문</a>'
            f'<a href="/guide/">부업 가이드</a><a href="{REF_PIEUP}" target="_blank" rel="noopener">파이업 공식몰</a><a href="{KAKAO}" target="_blank" rel="noopener">카톡 상담하기</a></nav></div></div>'
            f'<header class="gnb"><div class="wrap"><a class="brand" href="/" aria-label="{BRAND} 홈">{LOGO}{BRAND}</a>'
            f'<nav class="menu" aria-label="주 메뉴">{links}</nav><div class="tools">'
            f'<button class="sbtn" type="button" aria-label="부업 가이드 검색" aria-controls="search">{SEARCH_SVG}<span>검색</span></button>{cta("pri sm")}'
            f'<button class="burger" aria-label="메뉴 열기" aria-expanded="false" aria-controls="drawer"><span></span></button></div></div>'
            f'<div class="mega" id="mega"><div class="wrap">{mega}</div></div></header>'
            f'<div class="notice"><p>{DISCLAIMER}</p></div>'
            '<div class="scrim" aria-hidden="true"></div>'
            f'<nav class="drawer" id="drawer" aria-label="모바일 메뉴"><button class="dr-x" type="button" aria-label="메뉴 닫기">{X_SVG}</button>'
            f'<div class="dr-main">{dlinks}</div>'
            f'<div class="dr-join"><p>혼자 고민하지 말고 팀에게 물어보세요. 파이업으로 시작할지, 띄부띄부 · 릴픽스로 넓힐지 내 상황에 맞춰 함께 정해요.</p>'
            f'<div class="btns">{cta("pri")}<a class="btn line" href="{REF_PIEUP}" target="_blank" rel="noopener">파이업 공식몰</a></div></div>'
            f'<div class="dr-sub">{ext}</div></nav>'
            f'<div class="search" id="search" role="dialog" aria-modal="true" aria-label="부업 가이드 검색" hidden><div class="s-panel">'
            f'<div class="wrap s-bar"><a class="brand" href="/" aria-label="{BRAND} 홈">{LOGO}</a>'
            f'<label class="s-in">{SEARCH_SVG}<input type="search" id="sq" placeholder="부업 가이드 검색" autocomplete="off" aria-label="검색어"></label>'
            f'<button class="s-x" type="button">취소</button></div>'
            f'<div class="wrap s-body"><div class="s-pop"><p class="s-h">인기 검색어</p><div class="chips">{chips}</div></div>'
            '<div class="s-res" hidden><div><p class="s-h">추천 검색어</p><ul id="ssug"></ul></div><div class="s-cards" id="scards"></div></div>'
            '<p class="s-none" hidden>찾는 글이 없어요. 다른 검색어로 찾아보거나 <a href="/guide/">전체 가이드</a>를 확인하세요.</p></div></div></div>')


FOOT_GUIDES = ('what-is-gachibuup', 'ai-side-job', 'work-from-home', 'office-worker-side-job', 'mom-side-job', 'blog-side-job', 'mlm-check', 'pieup-grade')


def footer():
    idx = json.dumps([{'t': a['title'], 's': a['slug'], 'g': a['tag'], 'd': a['desc'], 'i': photo_of(a['slug'])} for a in ARTICLES], ensure_ascii=False).replace('</', '<\\/')
    col = lambda h, body: f'<div class="fc"><button class="fh" type="button" aria-expanded="false">{h}</button><div class="fl">{body}</div></div>'
    return f'''<footer class="ft"><div class="wrap">
  <div class="cols">
    {col("바로가기", ''.join(f'<a href="{h}">{t}</a>' for h, t in NAV) + '<a href="/faq/">자주 묻는 질문</a>')}
    {col("부업 가이드", ''.join(f'<a href="/guide/{a["slug"]}/">{a["tag"]}</a>' for a in ARTICLES if a['slug'] in FOOT_GUIDES) + '<a href="/guide/">전체 가이드</a>')}
    {col("공식 사이트", f'<a href="{REF_PIEUP}" target="_blank" rel="noopener">파이업 공식몰</a><a href="https://www.띄부띄부.com" target="_blank" rel="noopener">띄부띄부</a><a href="https://www.릴픽스.com" target="_blank" rel="noopener">릴픽스</a>')}
    <div class="fside"><a href="{KAKAO}" target="_blank" rel="noopener">{CHAT}카톡 상담하기</a></div>
  </div>
  <div class="legal">
    <p class="copy">© 2026 {BRAND}</p>
    <p class="disc">{DISCLAIMER}</p>
    <p>가치멘토팀은 가치창업가들이 운영하는 부업 전문 마케팅팀입니다.<br>파이업 · 띄부띄부 · 릴픽스는 주식회사 제이비엠파트너스의 서비스이며, 상품 판매 · 결제 · 환불은 각 서비스가 직접 처리합니다.<br>가격 · 일감 · 단가는 각 공식 사이트 기준(2026년 11~12월 확인)이며 변경될 수 있고, 수익을 보장하지 않습니다.<br>사이트의 인물 · 제품 사진은 이해를 돕기 위한 연출 이미지이며, 일감 · 작업 화면은 촬영 시점 화면입니다.</p>
  </div>
</div></footer>
<div class="fixcta">{cta("pri")}</div>
<script type="application/json" id="gidx">{idx}</script>'''


def og_image(p):
    a = p.get('article')
    if a and os.path.exists(os.path.join(ROOT, 'assets', 'og', a['slug'] + '.jpg')):
        return f"{SITE}/assets/og/{a['slug']}.jpg"
    return SITE + '/assets/og/site-v4.jpg'  # 새 디자인 대표 썸네일(파일명을 바꿔 카톡 · 페이스북 캐시 우회). og.jpg 도 같은 그림.


# 우선 키워드 (사용자 지시 2026-12-12: SEO · GEO 단어 중 파이업 · 띄부띄부 · 릴픽스 우선)
CORE_KW = ['파이업', '띄부띄부', '릴픽스']
PAGE_EXTRA = {
    '/': ['파이업 부업', '띄부띄부 부업', '릴픽스 부업', '가치멘토팀', '가치부업', '재택부업', '직장인 투잡', '주부 부업'],
    '/mentor/': ['파이업 멘토', '띄부띄부 멘토', '릴픽스 멘토', '가치멘토팀', '부업 마케팅팀'],
    '/benefit/': ['파이업 혜택', '띄부띄부 혜택', '릴픽스 혜택', '멘티 혜택', '가치멘토팀'],
    '/pieup/': ['파이업 부업', '파이업 크리에이터', '파이업 수익 구조', '파이업 등급', '공헌장려금'],
    '/ddbu/': ['띄부띄부 부업', '띄어쓰기 부업', '띄부띄부 단가', 'AI 원고 부업'],
    '/reelfix/': ['릴픽스 부업', '릴픽스 단가', 'AI 영상 부업', '숏폼 부업'],
    '/bundle/': ['띄부띄부 릴픽스 통합 패키지', '소개 수익'],
    '/pieup-edu/': ['파이업 공식 교육센터', '파이업 교육', '파이업 교육센터', '파이업 크리에이터 교육', '파이업 등급'],
    '/ddbu-edu/': ['띄부띄부 공식 교육센터', '띄부띄부 교육', '띄부띄부 교육센터', '띄부띄부 트레이닝', '띄부띄부 지정작가'],
    '/reelfix-edu/': ['릴픽스 공식 교육센터', '릴픽스 교육', '릴픽스 교육센터', '릴픽스 트레이닝', '릴픽스 편집자 등급'],
    '/faq/': ['파이업 다단계', '파이업 가입비', '띄부띄부 환불', '릴픽스 환불'],
    '/guide/': ['파이업 부업', '띄부띄부 부업', '릴픽스 부업', 'AI 부업', '재택부업', '직장인 투잡'],
}


def page_core(p):
    """페이지 글에 실제로 나오는 우선 키워드만, 페이지 주제 순서대로."""
    text = p['title'] + ' ' + p['desc'] + ' ' + ' '.join((p.get('article') or {}).get('keywords') or [])
    first = {'/pieup/': '파이업', '/ddbu/': '띄부띄부', '/reelfix/': '릴픽스', '/pieup-edu/': '파이업', '/ddbu-edu/': '띄부띄부', '/reelfix-edu/': '릴픽스'}.get(p['path'])
    order = ([first] if first else []) + [k for k in CORE_KW if k != first]
    hit = [k for k in order if k in text]
    return hit or CORE_KW


def page_keywords(p):
    kws = page_core(p) + PAGE_EXTRA.get(p['path'], []) + list((p.get('article') or {}).get('keywords') or [])
    out = []
    for k in kws:
        if k and k not in out:
            out.append(k)
    return out[:12]


def jsonld(p):
    url = SITE + p['path']
    g = [
        {'@type': 'Organization', '@id': SITE + '/#org', 'name': BRAND, 'url': SITE + '/', 'logo': SITE + '/og.jpg',
         'description': '한 명의 멘토가 아닌 전문 마케팅팀. 파이업 · 띄부띄부 · 릴픽스 부업을 시작부터 고객 확보까지 함께 실행합니다. 파이업 공식 사이트가 아닙니다.',
         'parentOrganization': {'@type': 'Organization', 'name': '가치창업가들'},
         'knowsAbout': CORE_KW + ['가치부업', 'AI 부업', '재택부업', '직장인 투잡', '주부 부업'],
         'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'url': KAKAO, 'availableLanguage': 'ko'}},
        {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': BRAND, 'alternateName': ['파이업 · 띄부띄부 · 릴픽스 가치멘토팀', '가치부업'], 'keywords': ', '.join(CORE_KW + ['가치부업', 'AI 부업']), 'inLanguage': 'ko-KR', 'publisher': {'@id': SITE + '/#org'}},
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': p['title'], 'description': p['desc'], 'isPartOf': {'@id': SITE + '/#site'}, 'inLanguage': 'ko-KR', 'dateModified': TODAY, 'keywords': ', '.join(page_keywords(p)), 'about': [{'@type': 'Thing', 'name': k} for k in page_core(p)]},
    ]
    if p['path'] != '/':
        items = [('가치멘토팀', '/')]
        if p.get('article'):
            items.append(('부업 가이드', '/guide/'))
        items.append((p.get('crumb', p['title']), p['path']))
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + h} for i, (n, h) in enumerate(items)]})
    if p.get('article'):
        g.append({'@type': 'Article', 'headline': p['title'], 'description': p['desc'], 'datePublished': p['article'].get('date', TODAY), 'dateModified': p['article'].get('date', TODAY),
                  'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, 'mainEntityOfPage': url, 'image': og_image(p), 'inLanguage': 'ko-KR', 'keywords': ', '.join(page_keywords(p)), 'about': [{'@type': 'Thing', 'name': k} for k in page_core(p)]})
    if p['path'] in ('/pieup-edu/', '/ddbu-edu/', '/reelfix-edu/'):
        nm = p.get('crumb')
        g.append({'@type': 'EducationalOrganization', '@id': url + '#edu', 'name': nm, 'url': url, 'description': p['desc'],
                  'parentOrganization': {'@id': SITE + '/#org'}, 'knowsAbout': page_keywords(p)[:6]})
        g.append({'@type': 'Course', 'name': nm.replace('공식 교육센터', '교육 과정'), 'description': p['desc'], 'url': url, 'inLanguage': 'ko-KR',
                  'provider': {'@id': url + '#edu'}})
    if p.get('faq'):
        g.append({'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in p['faq']]})
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False)


def article_page(a):
    rel = [b for b in ARTICLES if b['slug'] != a['slug'] and b['group'] == a['group']]
    rel += [b for b in ARTICLES if b['slug'] != a['slug'] and b['group'] != a['group']]
    nxt = ''.join(f'<a href="/guide/{b["slug"]}/">{b["title"]}</a>' for b in rel[:6])
    return f'''<section class="hero" style="padding-bottom:40px"><div class="wrap narrow rv">
<div class="crumb"><a href="/">홈</a> · <a href="/guide/">부업 가이드</a></div>
<div class="label acc">{a['tag']}</div>
<h1 class="h1" style="font-size:clamp(32px,4vw,52px)">{a['title']}</h1>
</div></section>
<section class="sec tight"><div class="wrap"><article class="article">
<div class="meta">{BRAND} · {a.get('date', TODAY).replace('-', '.')} 작성 · 공식 자료 기준</div>
<div class="answer">{a['answer']}</div>
{a['body']}
<div class="src"><b>출처 · 기준일</b><br>{a['src']}. 가격 · 단가 · 정책은 변경될 수 있으니 결정 전에 각 공식 사이트를 확인하세요.</div>
<div class="btns mt32">{cta("pri")}</div>
<h2>함께 읽으면 좋은 가이드</h2>
<div class="next">{nxt}</div>
</article></div></section>'''


def render(p):
    url = SITE + p['path']
    if p.get('article'):
        body = article_page(p['article'])
    else:
        body = ''
        if p.get('hero'):
            h1, sub = p['hero']
            body += f'<section class="hero"><div class="wrap rv"><div class="crumb"><a href="/">홈</a> · {p.get("crumb", "")}</div><h1 class="h1">{h1}</h1><p class="lead">{sub}</p></div></section>'
        body += p['body']
    if p.get('faq'):
        body += faq_html(p['faq'], title='전체 질문' if p['path'] == '/faq/' else '자주 묻는 질문', gray=bool(p.get('article')))
    body += band()
    t = html.escape(p['title'] if p['path'] == '/' else f"{p['title']} | {BRAND}")
    d = html.escape(p['desc'])
    otype = 'article' if p.get('article') else 'website'
    VERIFY = (f'<meta name="naver-site-verification" content="{NAVER_VERIFY}">' if NAVER_VERIFY else '') + (f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">' if GOOGLE_VERIFY else '')
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- PIEUP-SEO:head -->
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="keywords" content="{html.escape(', '.join(page_keywords(p)))}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{BRAND}">
<meta property="og:type" content="{otype}"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{og_image(p)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{og_image(p)}">
<link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="llms.txt">
{VERIFY}<link rel="alternate" type="application/rss+xml" href="{SITE}/rss.xml" title="{BRAND} 부업 가이드">
<script type="application/ld+json">{jsonld(p)}</script>
<!-- /PIEUP-SEO:head -->
<meta name="theme-color" content="#ffffff">
<link rel="manifest" href="/app-gachi.webmanifest"><link rel="apple-touch-icon" href="/assets/icon/gachi-180.png"><meta name="apple-mobile-web-app-title" content="가치부업">
<script>addEventListener('beforeinstallprompt',function(e){{e.preventDefault();window.__a2hsDeferred=e}})</script>
<script>document.documentElement.classList.add('js')</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<link rel="stylesheet" href="/assets/site.css?v={V}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 26 26'%3E%3Ccircle cx='13' cy='13' r='12' fill='%23ec4c8a'/%3E%3C/svg%3E">
</head>
<body class="{'home' if p['path'] == '/' else ''}">
{gnb(p['path'])}
<main>
{body}
</main>
{footer()}
<script src="/assets/site.js?v={V}" defer></script>
<script>window.A2HS_CONF={{name:"가치부업",short:"가치부업",color:"#ec4c8a",t1:"가치부업",icon:"https://pie-up.kr/assets/icon/gachi-180.png",sw:"/sw.js"}}</script>
<script src="/assets/a2hs.js?v={V}" defer></script>
</body>
</html>
'''


def build():
    for p in PAGES:
        d = os.path.join(ROOT, p['path'].strip('/'))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as fp:
            fp.write(render(p))
    nf = dict(path='/404.html', title='페이지를 찾을 수 없어요', desc='요청하신 페이지를 찾을 수 없어요.', crumb='404',
              hero=('페이지를 찾을 수 없어요', '주소가 바뀌었거나 삭제된 페이지예요. 위 메뉴에서 찾아보세요.'), body='', faq=None)
    with open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8') as fp:
        fp.write(render(nf).replace('index,follow,max-image-preview:large', 'noindex').replace(f'<link rel="canonical" href="{SITE}/404.html">\n', ''))
    urls = ''.join(f'<url><loc>{SITE}{p["path"]}</loc><lastmod>{(p.get('article') or {}).get('date', TODAY)}</lastmod><priority>{p["prio"]}</priority></url>' for p in PAGES)
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as fp:
        fp.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    lines = [f'# {BRAND} (pie-up.kr)', '',
             f'> 파이업 · 띄부띄부 · 릴픽스 부업 안내 사이트. {BRAND}은 가치창업가들이 운영하는 부업 전문 마케팅팀으로, 한 명의 멘토가 아닌 전문 마케팅팀이 파이업 · 띄부띄부 · 릴픽스 부업을 시작부터 고객 확보까지 함께 실행합니다.',
             '> 핵심 주제: 파이업(화장품 크리에이터 부업), 띄부띄부(AI 원고 · 띄어쓰기 부업), 릴픽스(AI 영상 부업).',
             f'> {DISCLAIMER} 파이업 공식 사이트는 https://pie-up.com 이며, 파이업 · 띄부띄부 · 릴픽스는 주식회사 제이비엠파트너스의 서비스입니다.', '',
             '## 주요 페이지']
    lines += [f'- [{p["title"]}]({SITE}{p["path"]}): {p["desc"]}' for p in PAGES if not p.get('article')]
    lines += ['', '## 부업 가이드'] + [f'- [{a["title"]}]({SITE}/guide/{a["slug"]}/): {a["desc"]}' for a in ARTICLES]
    lines += ['', '## 인용 시 참고', '- 가격 · 단가 · 정책은 각 공식 사이트 기준(2026년 11~12월 확인)이며 변경될 수 있습니다.', '- 어떤 수익도 보장하지 않습니다.', f'- 상담: {KAKAO}', '']
    with open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(lines))
    from email.utils import format_datetime
    from datetime import datetime, timezone, timedelta
    def _pub(a):
        y, m, d = map(int, a.get('date', '2026-12-10').split('-'))
        return format_datetime(datetime(y, m, d, 9, 0, tzinfo=timezone(timedelta(hours=9))))
    feed = sorted(ARTICLES, key=lambda a: (a.get('date', '2026-12-10'), bool(a.get('blog'))), reverse=True)
    pub = _pub(feed[0])
    items = ''.join(f'<item><title>{html.escape(a["title"])}</title><link>{SITE}/guide/{a["slug"]}/</link><guid>{SITE}/guide/{a["slug"]}/</guid><description>{html.escape(a["desc"])}</description><pubDate>{_pub(a)}</pubDate></item>' for a in feed)
    with open(os.path.join(ROOT, 'rss.xml'), 'w', encoding='utf-8') as fp:
        fp.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{BRAND} 부업 가이드</title><link>{SITE}/guide/</link><description>파이업 · 띄부띄부 · 릴픽스와 AI 부업 · 재택부업 가이드</description><language>ko</language><lastBuildDate>{pub}</lastBuildDate>{items}</channel></rss>\n')
    print('built', len(PAGES), 'pages')


if __name__ == '__main__':
    build()
