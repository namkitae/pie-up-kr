# -*- coding: utf-8 -*-
"""pie-up.kr 정적 사이트 생성기.

사용법: python3 tools/build.py  (저장소 루트에서 실행)
- 페이지 내용은 아래 PAGES / ARTICLES 에서 고친다.
- 공통 머리말(SEO 메타·JSON-LD), 메뉴, 푸터, 신청 버튼은 여기서 한 번에 바뀐다.
- 실행하면 각 경로의 index.html, sitemap.xml, llms.txt 를 다시 만든다.
"""
import json, os, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://pie-up.kr'
BRAND = '가치멘토팀'
KAKAO = 'https://pf.kakao.com/_ysTeX/chat'
TODAY = '2026-12-10'
DISCLAIMER = '본 사이트는 파이업 공식 사이트가 아니며, 가치멘토팀이 운영합니다.'

NAV = [('/mentor/', '팀 소개'), ('/benefit/', '멘티 혜택'), ('/pieup/', '파이업'), ('/ddbu/', '띄부띄부'),
       ('/reelfix/', '릴픽스'), ('/bundle/', '통합 패키지'), ('/guide/', '부업 가이드'), ('/faq/', 'FAQ')]

KICON = ('<svg class="kicon" viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#191919"></circle>'
         '<path d="M12 7C9.23858 7 7 8.73519 7 10.8846C7 12.2869 8.01088 13.4737 9.52022 14.0343L9.05493 15.7844C9.01673 15.9215 9.15429 16.0373 9.27918 15.9666L11.3804 14.6797C11.5774 14.7066 11.7823 14.7216 12 14.7216C14.7614 14.7216 17 12.986 17 10.8366C17 8.68718 14.7614 7 12 7Z" fill="#FEE500"></path></svg>')


def cta(extra='', label='카톡 상담하기'):
    return (f'<a class="kakao-normal-btn kakao-cta {extra}" href="{KAKAO}" target="_blank" rel="noopener" '
            f'style="text-decoration:none">{KICON}<span class="kakao-btn-text">{label}</span></a>')


def vid(name, label='', style=''):
    al = f' aria-label="{label}"' if label else ' aria-hidden="true"'
    return f'<video src="/assets/m/{name}" muted loop playsinline preload="metadata"{al}{style}></video>'


def faq_html(items, title='궁금한 점,<br><span class="dim">먼저</span> 답해 드릴게요', alt=True, eyebrow='자주 묻는 질문'):
    qs = ''.join(f'<details><summary>{html.escape(q)}</summary><p>{a}</p></details>' for q, a in items)
    return (f'<section class="sec{" alt" if alt else ""}" id="faq"><div class="wrap"><div class="rv"><div class="eyebrow">{eyebrow}</div>'
            f'<h2 class="h2">{title}</h2></div><div class="faq rv">{qs}</div></div></section>')


def strip_tags(s):
    import re
    return re.sub(r'<[^>]+>', '', s).replace('&amp;', '&')


# ───────────────────────── 공통 FAQ ─────────────────────────
F = {
 'mlm': ('파이업은 다단계 아닌가요?', '파이업 공식 FAQ는 다단계가 아니라고 안내하고 있어요. 소개 실적은 1대1 직접 소개만 계산하고, 판매 · 결제 · 환불은 회사가 직접 처리해요. 크리에이터는 주문을 받거나 대금을 받지 않아요. 자세한 구조는 <a href="/guide/pieup-mlm/">파이업 다단계 아닌가요? 공식 자료로 확인하기</a>에 정리했어요.'),
 'fee': ('가입비나 유지비가 있나요?', '파이업은 가입비 · 유지비 · 교육비가 없고, 등급을 지키기 위한 의무 구매도 없어요(2026년 11월 공식 사이트 기준). 크리에이터 세트(365,000원)는 가입비가 아니라 제품과 AI 프로그램이 들어 있는 상품이며, 크리에이터 신청은 선택이에요.'),
 'guarantee': ('수익이 보장되나요?', '아니요. 파이업 장려금은 매출과 참여 인원에 따라 매일 달라지고 매출이 없는 날은 지급되지 않아요. 띄부띄부 · 릴픽스의 일감과 단가도 본사 사업 상황에 따라 조정될 수 있어요. 가치멘토팀은 결과를 약속하지 않고, 마케팅 실행을 함께해요.'),
 'basic': ('베이직(1세트)도 장려금을 받나요?', '네. 기여 장려금은 등급과 관계없이, 그날 홍보 게시물 등 기여 활동이 1건 이상 인정된 크리에이터가 함께 나눠요. 베이직 장려금에는 1인 누적 35만 원 한도가 있고, 세트 · 링크 수익은 이 한도와 무관해요.'),
 'tax': ('세금은 어떻게 되나요?', '출금할 때 3.3%가 원천징수돼요(사업소득). 다음 해 5월 종합소득세 신고에 합산되고 건강보험 피부양자 자격에 영향을 줄 수 있으니 국세청과 건강보험공단에 확인하시길 권해요.'),
 'skin': ('제품 향이 강하거나 처음에 당기지 않나요?', '회원 후기를 보면 일부 라인은 향 호불호가 있고, 사용 2~4주 차에 당김을 느낀 분도 있어요. 이럴 땐 트리플 액티브 미스트나 리본 크림을 함께 쓰도록 안내해요. 탈각 세트는 따끔거림과 1~2주 사이 각질이 올라올 수 있어요. 피부에 따라 개인차가 있어요.'),
 'hq': ('본사 교육과 무엇이 다른가요?', '본사 교육과 공동체 활동은 그대로 참여해요. 가치멘토팀은 그 위에 유료광고, 랜딩페이지, 잠재고객 육성처럼 본사 교육이 다루지 않는 마케팅 실행을 더하는 추가 지원이에요.'),
 'official': ('이 사이트는 파이업 공식 사이트인가요?', '아니요. 이 사이트는 파이업 · 띄부띄부 · 릴픽스 활동을 돕는 가치멘토팀이 운영하는 안내 사이트예요. 파이업 공식 사이트는 pie-up.com이고, 상품 판매 · 결제 · 환불은 각 서비스(주식회사 제이비엠파트너스)가 직접 처리해요.'),
 'mpocket': ('엠포켓과 띄부띄부는 다른 서비스인가요?', '본사 확인 결과 엠포켓과 띄부띄부는 이름만 다른 같은 상품이에요. 띄부띄부와 릴픽스도 같은 회사(주식회사 제이비엠파트너스)의 서비스예요.'),
 'ddbu_refund': ('띄부띄부 환불은 어떻게 되나요?', '회사가 10,000포인트를 지급한 다음 날부터 7일 이내 환불을 요청할 수 있어요. 단, 프로그램을 1회 이상 사용하거나 용역 수익을 받으면 청약철회가 불가해요. 결정 전에 공식 약관을 꼭 확인하세요.'),
 'pieup_refund': ('파이업 환불은 어떻게 되나요?', '단순 변심은 수령일부터 7일 이내(개봉 · 사용 시 불가, 제품 이상 · 오배송은 예외), 표시 · 광고와 다른 경우 수령일부터 3개월 이내 가능해요.'),
 'phone': ('스마트폰만으로도 할 수 있나요?', '파이업 홍보 게시물은 스마트폰으로 만들 수 있어요. 띄부띄부 · 릴픽스는 처음 배울 때 PC나 노트북이 편하고, 익숙해지면 스마트폰으로 처리하는 분도 있어요. 작업 환경은 상담에서 내 상황에 맞춰 안내해요.'),
 'ddbu_what': ('띄부띄부는 어떤 부업인가요?', '띄부띄부는 \'띄어쓰기 부업\'에서 나온 이름으로, AI 원고 도구를 써서 광고주가 의뢰한 업체 홍보글을 쓰거나 검수하는 일감을 하는 서비스예요. 패키지를 구매한 뒤 트레이닝과 블로그 포트폴리오를 거쳐 원하는 일감만 골라 하고, 매주 정산받아요.'),
 'reelfix_what': ('릴픽스는 어떤 부업인가요?', '릴픽스는 대본을 넣으면 AI가 씬 구성 · 이미지 · 나레이션 · 자막을 만들어 주는 영상 제작 플랫폼이에요. 내 SNS 영상을 만들 수 있고, 원하면 트레이닝(약 2~3일) 뒤 영상 일감을 받아 수익 활동을 할 수 있어요. 일감은 선택이에요.'),
 'reelfix_refund': ('릴픽스 환불 규정은 어떻게 되나요?', '릴픽스 환불 규정 본문은 공식 사이트에 게시돼 있지 않아요(2026년 12월 확인). 결정 전에 상담에서 최신 환불 기준을 꼭 확인하세요.'),
 'diff': ('띄부띄부와 릴픽스는 뭐가 다른가요?', '띄부띄부는 글(원고 작성 · 검수) 일감, 릴픽스는 영상(숏폼 · 가로 영상) 일감이에요. 두 서비스는 같은 회사가 운영하고, 함께 하면 통합 패키지(549만 원, 본사 공식가)로 시작할 수 있어요. 비교표는 <a href="/guide/ddbu-vs-reelfix/">띄부띄부 vs 릴픽스</a>에 있어요.'),
 'cost': ('처음 시작 비용은 얼마인가요?', '파이업은 크리에이터 세트 365,000원(베이직 1세트)부터 시작할 수 있어요. 12개월 무이자 할부를 가정하면 월 30,417원이에요(카드사별 조건 상이). 띄부띄부는 99만~449만 원, 릴픽스는 298만~449만 원, 통합 패키지는 549만 원이에요(각 공식 사이트 2026년 11~12월 기준).'),
 'mentee': ('가치멘토팀 멘티가 되면 무엇을 받나요?', '구매 단계에 따라 블로그 자동 포스팅 프로그램, 전용 홈페이지, 쇼츠 영상 생성 프로그램, 마케팅 퍼널 복제 세팅 등을 받을 수 있어요. 단계별 내용은 <a href="/benefit/">멘티 혜택</a> 페이지에 정리했고, 정확한 제공 범위는 상담에서 안내해요.'),
}


def faqs(*keys):
    return [F[k] for k in keys]


# ───────────────────────── 페이지 본문 ─────────────────────────
HOME = f'''
<header class="hero2" id="top">
  <div class="wrap grid2">
    <div>
      <div class="kick">하루 1시간도, 주말도, 퇴근 후에도</div>
      <h1>파이업 부업, 혼자 말고<br>전문 마케팅팀과 시작해요</h1>
      <p class="sub" style="font-size:19px;color:#fff;margin-top:18px">시작 비용 월 <b class="num" id="cMonth" style="color:#8fb8ff">30,417</b>원부터</p>
      <p class="sub">원하는 단계를 골라 보세요. 처음이어도 괜찮아요, 한 명의 멘토가 아닌 팀이 함께하니까요.</p>
      <div class="tiers" role="tablist" aria-label="시작 단계 선택" id="tiers">
        <button role="tab" class="on" data-p="365000" data-n="베이직 1세트" data-i="제품 + AI 프로그램 2종 · 처음부터 큰 비용 없이 경험해요">베이직</button>
        <button role="tab" data-p="1095000" data-n="스타터 3세트" data-i="처음부터 스타터 등급으로 출발 · 받는 장려금 풀 2개">스타터</button>
        <button role="tab" data-p="5490000" data-n="통합 패키지" data-i="띄부띄부 레전드프로 + 릴픽스 MASTER PLUS · 글 · 영상 일감까지">통합 패키지</button>
        <button role="tab" data-p="10950000" data-n="라이징 30세트" data-i="마케팅 퍼널 시스템 세팅 + 자동 메시지 시스템 · 광고비는 본인 부담">30세트</button>
      </div>
      <div class="calcout" aria-live="polite"><span id="cName">베이직 1세트</span><span>총 <b id="cTotal">365,000원</b></span><span>하루 약 <b id="cDay">1,000원</b></span></div>
      <div class="inc" id="cInc">제품 + AI 프로그램 2종 · 처음부터 큰 비용 없이 경험해요</div>
      <div class="cta-row">{cta()}<a class="btn ghost" href="/pieup/">파이업 먼저 보기</a></div>
      <p class="fine">12개월 무이자 할부 가정 단순 계산(카드사별 조건 상이, 유이자 시 수수료 추가). 수익을 보장하지 않습니다.</p>
    </div>
    <div class="stage" aria-hidden="true">
      <div class="ph">{vid('ilgam.mp4')}</div>
      <div class="ph">{vid('short.mp4')}</div>
      <div class="ph" style="background:#000">{vid('rf.mp4')}</div>
    </div>
  </div>
</header>

<section class="help"><div class="wrap rv"><div class="box"><div><b>내 시작 방법, 무료로 설계해 드려요</b><p>어떤 단계로 시작할지 고민되면 카톡으로 물어보세요. 팀이 상황에 맞춰 안내해요.</p></div>{cta()}</div></div></section>

<section class="sec" style="padding-top:clamp(90px,10vw,140px)">
  <div class="wrap center rv">
    <h2 class="h2">혼자가 아니라<br><span class="dim">팀과 함께</span> 시작해요</h2>
    <div class="three">
      <div><i><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 19c0-3 3-5 6-5s6 2 6 5M15 14.5c2.5 0 5 1.5 5 4"/></svg></i><h3>전문 마케팅팀</h3><p>한 명의 멘토가 아니라 퍼널 · 광고 · 콘텐츠 · 상담을 나눠 맡은 팀이 함께해요.</p></div>
      <div><i><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="14" rx="2"/><path d="M3 8h18M8 21h8"/></svg></i><h3>내 홈페이지</h3><p>구매 단계에 따라 내 이름 · 내 링크로 운영하는 전용 홈페이지를 만들어 드려요.</p></div>
      <div><i><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/><path d="M8 9h8M8 12h5"/></svg></i><h3>함께 배우는 커뮤니티</h3><p>본사 교육은 그대로, 멘티 단톡방에서 막히는 순간마다 바로 물어봐요.</p></div>
    </div>
  </div>
</section>

<section class="sec alt">
  <div class="wrap center rv">
    <div class="eyebrow">가치멘토팀</div>
    <h2 class="h2">누가 도와주는지<br><span class="dim">먼저</span> 보여드릴게요</h2>
    <p class="lead">이제 혼자 광고 공부하고, 혼자 글 쓰고, 혼자 문의 받지 않아도 돼요. 역할을 나눈 팀이 함께해요.</p>
    <div class="ppl">
      <div class="lead-card"><div class="ic" style="font-size:20px">가치</div><b>가치멘토팀</b><small>총괄 · 전략</small><p>창업 · 마케팅 실전 경험으로 퍼널 마케팅 · 유료광고 · 영업조직 구축 · 부업 아이템 사업화를 이끌어요</p></div>
      <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3 4h18l-7 8v6l-4 2v-8z"/></svg></div><b>퍼널 · 랜딩</b><small>문의가 들어오는 구조</small><p>랜딩페이지 기획 · 제작, 잠재고객 육성 메시지 설계</p></div>
      <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 19V5M4 19h16M8 15l4-4 3 3 5-6"/></svg></div><b>광고 · SNS</b><small>내 글이 보이게</small><p>유료광고 운영, 블로그 · 인스타 마케팅, 콘텐츠 제작</p></div>
      <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/></svg></div><b>교육 · 상담</b><small>막힐 때 바로</small><p>AI 활용 교육, 문의 응대 · 구매 전환 피드백</p></div>
    </div>
    <div style="margin-top:34px"><a class="btn dk" href="/mentor/">가치멘토팀 자세히 보기</a></div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="rv"><div class="eyebrow">무엇으로 시작할까요</div><h2 class="h2">제품도, 글도, 영상도<br><span class="dim">원하는 방식으로</span> 시작해요</h2></div>
    <div class="svc rv">
      <a href="/pieup/"><div class="t"><small>파이업</small><h3>제품을 써 보고 알리는 크리에이터</h3><p>365,000원 크리에이터 세트, AI 프로그램 2종, 4가지 수익 구조와 공헌장려금</p><div class="more">파이업 페이지 보기 →</div></div><div class="v"><div class="ph"><div class="bar"><i></i></div><div class="in"><span class="tg">파이업</span><div class="big">오늘의 활동</div><div class="set on"><i></i><div><b>기초 주름케어</b><span>NK셀 키트 3종</span></div></div><div class="set"><i></i><div><b>홍보 게시물</b><span>기여 활동 1건 인정</span></div></div></div></div></div></a>
      <a href="/ddbu/"><div class="t"><small>띄부띄부 · AI 원고</small><h3>본사 일감이 끝없이 올라와요</h3><p>잔여 일감 185,682건(2026-11-30 조회), AI 원고 도구, 건당 4,000~35,000원 단가, 패키지 99만~449만 원</p><div class="more">띄부띄부 페이지 보기 →</div></div><div class="v"><div class="ph">{vid('ilgam.mp4')}</div></div></a>
      <a href="/reelfix/"><div class="t"><small>릴픽스 · AI 영상</small><h3>대본만 넣으면 영상이 완성돼요</h3><p>영상 일감, 편집자 등급별 단가, 숏폼 · 가로 영상 제작, 패키지 298만~449만 원</p><div class="more">릴픽스 페이지 보기 →</div></div><div class="v"><div class="ph" style="background:#000">{vid('rf.mp4')}</div></div></a>
    </div>
    <div class="svc2 rv">
      <a class="d" href="/bundle/"><small>VIDEO + WRITING 통합 패키지</small><h3>549만 원으로 글 · 영상 일감을 한 번에</h3><p>정가 898만 원 구성(본사 공식가) + 가치멘토팀 전용 홈페이지 2개와 마케팅팀 지원 →</p></a>
      <a href="/benefit/"><small>멘티 혜택</small><h3>단계마다 쌓이는 혜택</h3><p>블로그 자동화 · 내 홈페이지 · 퍼널 복제 →</p></a>
      <a href="/guide/"><small>부업 가이드</small><h3>시작 전에 읽어 보세요</h3><p>다단계 여부, 띄부띄부 vs 릴픽스, 멘토 고르는 법 →</p></a>
    </div>
  </div>
</section>

<section class="sec alt">
  <div class="wrap">
    <div class="rv">
      <div class="eyebrow">이렇게 함께해요</div>
      <h2 class="h2">작게 시작해서<br><span class="dim">팀과 함께</span> 넓혀가요</h2>
    </div>
    <div class="road rv">
      <div><small>시작</small><h3>파이업 크리에이터</h3><p>처음부터 큰 비용을 쓰지 않고 제품과 AI 프로그램을 경험해요.</p><div class="pr">베이직 1세트 365,000원<br>스타터 3세트 1,095,000원</div></div>
      <div><small>성장</small><h3>교육 · 상위 등급</h3><p>본사 교육과 멘티 단톡방 피드백으로 콘텐츠 제작, 문의 응대, 등급 구조를 익히고 30세트로 마케팅 시스템을 갖춰요.</p><div class="pr">라이징 30세트 + 퍼널 시스템 세팅</div></div>
      <div><small>확장</small><h3>글 · 영상 일감</h3><p>사업을 넓히고 싶을 때 띄부띄부 · 릴픽스로 일감과 소개 수익을 더해요.</p><div class="pr">VIDEO + WRITING 통합 패키지 549만 원</div></div>
    </div>
    <div class="rv">
      <h3 class="h3">이런 분과 함께해요</h3>
      <div class="who">
        <div><b>육아맘 · 주부</b><p>출퇴근 없이 집에서 짬짬이 콘텐츠를 만들고 제품을 알려요.</p></div>
        <div><b>직장인</b><p>본업은 그대로, 퇴근 후 가용 시간에 맞춰 배우고 활동해요.</p></div>
        <div><b>자영업자</b><p>미용실 · 네일샵 · 피부관리실 · 카페처럼 이미 만나는 고객에게 소개해요.</p></div>
        <div><b>영업인 · 프리랜서</b><p>고객 관리 · 선물 · 관계 형성, 콘텐츠 마케팅에 함께 활용해요.</p></div>
        <div><b>부업 경험자</b><p>배우고도 실행이 막혔다면, 마케팅팀이 실행을 함께해요.</p></div>
      </div>
    </div>
  </div>
</section>
'''

MENTOR = f'''
<section class="stmt">
  <div class="wrap">
    <p class="sw">우리는 부업을 소개하는 사람이 아니라 <em>문의가 들어오는 구조를</em> 함께 만드는 팀이에요</p>
    <small>가치멘토팀의 일하는 이유</small>
  </div>
</section>

<section class="sec alt">
  <div class="wrap">
    <div class="rv"><div class="eyebrow">일하는 방식</div><h2 class="h2">가치멘토팀이<br><span class="dim">지키는 네 가지</span></h2></div>
    <div class="grid g4 rv">
      <div class="card"><small>01 · 실행</small><b class="v">말보다 세팅</b><p>설명으로 끝내지 않고 랜딩페이지 · 메시지 · 홈페이지를 직접 만들어 드려요.</p></div>
      <div class="card"><small>02 · 정직</small><b class="v">숫자는 기준일과 함께</b><p>가격 · 단가 · 사례는 출처와 날짜를 붙이고, 수익을 약속하지 않아요.</p></div>
      <div class="card"><small>03 · 팀</small><b class="v">한 명에게 묻지 않게</b><p>퍼널 · 광고 · 콘텐츠 · 상담을 나눠 맡아 막히는 지점마다 담당이 있어요.</p></div>
      <div class="card"><small>04 · 함께</small><b class="v">본사 교육은 그대로</b><p>공동체 활동을 대신하지 않고, 그 위에 마케팅 실행을 더해요.</p></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="split">
      <div class="rv">
        <div class="eyebrow">가치멘토팀</div>
        <h2 class="h2">한 명의 멘토가 아닌<br><span class="dim">전문 마케팅팀이</span><br>함께해요</h2>
        <p class="lead">부업을 소개하는 데서 끝나지 않아요. 본사 공동체 활동과 교육은 그대로 하면서, 그 위에 광고 · 랜딩페이지 · 고객 육성 같은 마케팅 실행을 팀이 더해 드려요.</p>
        <div class="chips"><span>퍼널 마케팅 시스템</span><span>랜딩페이지 기획·제작</span><span>유료광고 운영</span><span>잠재고객 육성 자동화</span><span>블로그·SNS 마케팅</span><span>AI 활용 교육</span><span>콘텐츠 제작</span><span>상담·구매 전환 전략</span><span>멘티 교육·피드백</span></div>
        <div class="lead2"><div class="av" style="font-size:14px">가치</div><div><b>가치멘토팀 · 총괄 · 전략</b><div style="color:var(--sub);font-size:15px">창업 · 온라인 마케팅 · 영업 실전 경험을 가진 팀이 퍼널 마케팅, 유료광고 운영, 영업조직 구축, 창업 · 부업 아이템 사업화, 웨비나 · 설명회 운영, AI 기반 마케팅 자동화를 맡고 있어요. 가치창업가들이 운영해요.</div></div></div>
      </div>
      <div class="show rv"><div class="ph"><div class="bar"><i></i></div><div class="in">
        <span class="tg">가치멘토팀 멘티</span><div class="big">팀과 함께 시작하기</div>
        <div class="chk ok"><i></i>내 홈페이지 받기</div>
        <div class="chk ok"><i></i>본사 1~3강 듣기</div>
        <div class="chk ok"><i></i>블로그 자동화 세팅</div>
        <div class="chk"><i></i>첫 홍보글 올리기</div>
        <div class="chk"><i></i>문의 응대 피드백</div>
        <div class="chk"><i></i>등급 · 30세트 상담</div>
      </div></div></div>
    </div>

    <div class="rv">
      <h3 class="h3">역할을 나눈 팀이 함께해요</h3>
      <div class="ppl" style="text-align:center">
        <div class="lead-card"><div class="ic" style="font-size:20px">가치</div><b>총괄 · 전략</b><small>사업 설계</small><p>부업 아이템 사업화, 단계별 시작 설계, 웨비나 · 설명회 운영</p></div>
        <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3 4h18l-7 8v6l-4 2v-8z"/></svg></div><b>퍼널 · 랜딩</b><small>문의가 들어오는 구조</small><p>랜딩페이지 기획 · 제작, 잠재고객 육성 메시지 설계</p></div>
        <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 19V5M4 19h16M8 15l4-4 3 3 5-6"/></svg></div><b>광고 · SNS</b><small>내 글이 보이게</small><p>유료광고 운영, 블로그 · 인스타 마케팅, 콘텐츠 제작</p></div>
        <div><div class="ic"><svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#191f28" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/></svg></div><b>교육 · 상담</b><small>막힐 때 바로</small><p>AI 활용 교육, 문의 응대 · 구매 전환 피드백</p></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">본사 교육 위에, 마케팅 실행을 더해요</h3>
      <p class="sublead">본사 교육은 무료 홍보 루틴까지 다뤄요. 유료 광고는 "궁금하면 찾아보라"로 끝나죠. 가치멘토팀이 채우는 자리가 바로 그 다음이에요.</p>
      <div class="vs">
        <div class="a"><b>본사 교육 · 공동체</b><ul><li>수익 · 제품 · 홍보 1~3강</li><li>블로그 · 인스타 홍보 방법</li><li>파이업방 공유 · 피드백 문화</li><li>하루 30분 활동 루틴</li></ul></div>
        <div class="b"><b>+ 가치멘토팀</b><ul><li>유료광고 → 랜딩페이지 → 잠재고객 DB</li><li>카카오톡 · CRM 자동 육성 메시지</li><li>콜드 DM 없이 문의가 들어오는 구조</li><li>전용 홈페이지 · 콘텐츠 제작 지원</li></ul></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">부업 멘토 1명과 마케팅팀, 무엇이 다를까요</h3>
      <div class="tw"><table>
        <thead><tr><th>비교 항목</th><th>멘토 1명</th><th>가치멘토팀</th></tr></thead>
        <tbody>
          <tr><td>도움받는 범위</td><td>멘토 개인의 경험과 시간 안에서</td><td>퍼널 · 광고 · 콘텐츠 · 상담 역할을 나눠서</td></tr>
          <tr><td>고객 확보 방법</td><td>지인 소개 · 무료 홍보 위주</td><td>무료 홍보 + 유료광고 · 랜딩페이지 · 자동 육성</td></tr>
          <tr><td>멘토가 바쁠 때</td><td>답변이 늦어질 수 있어요</td><td>멘티 단톡방에서 팀이 함께 봐요</td></tr>
          <tr class="hi"><td>내 홍보 자산</td><td>각자 만들어야 해요</td><td>구매 단계별 전용 홈페이지 · 프로그램 제공</td></tr>
        </tbody>
      </table></div>
      <p class="note">멘토 선택 기준은 <a href="/guide/how-to-choose-mentor/">부업 멘토 고르는 법</a>에 더 자세히 정리했어요.</p>
    </div>
  </div>
</section>

<section class="sec alt">
  <div class="wrap rv">
    <div class="eyebrow">본사 교육 영상</div>
    <h2 class="h2">무엇을 배우는지<br><span class="dim">미리</span> 보세요</h2>
    <div class="vids">
      {''.join(f'<a href="https://youtu.be/{v}" target="_blank" rel="noopener"><i><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9-5.5z" fill="#fff"/></svg></i><div><b>{t}</b><span>{d}</span></div></a>' for t, d, v in [
        ('베이직 1강 · 수익', '세트 · 링크 수익, 장려금, 출금', 'f13FCt_EU-4'), ('베이직 2강 · 제품', '제품 특성과 세트 선택', 'zBolJCHVnJk'),
        ('베이직 3강 · 홍보 기본편', '지인 소개, 온라인 홍보', 'beUwb7w8P2Y'), ('베이직 3강 · 블로그편', '노출 공식, 소통 타깃팅', 'lEUncaZ4IAg'),
        ('베이직 3강 · 인스타편', '후킹 · CTA, 광고 표기', 'FnViGPO4mPY'), ('베이직 3강 · 기타편', '홍보글 재활용, 하루 루틴', '3M6Tq6wMBUw'),
        ('파이업방 룰', '공유 · 피드백 문화', 'MVUbiK9JsL8'), ('레버리지의 마법', '하루 홍보물 1개 + 연락 1명', 'rz5PexKa0TQ')])}
    </div>
    <p class="note">파이업교육자료 채널의 공개 영상입니다. 하루 활동 루틴은 블로그 주 3개, 인스타 영상 하루 1개, 지인에게 이야기하기 정도이며 결과를 보장하지 않습니다. 인스타 홍보 시 첫 줄에 #광고 또는 #파이업크리에이터 표기가 필수입니다.</p>
  </div>
</section>
'''

BENEFIT = f'''
<section class="sec bpick">
  <div class="wrap center">
    <div class="rv">
      <h2 class="h2">내 단계를 고르면<br><span class="dim">받는 혜택이 보여요</span></h2>
    </div>
    <div class="tiers light rv" role="tablist" aria-label="구매 단계 선택" id="btiers">
      <button role="tab" data-b="0">웨비나</button><button role="tab" data-b="1" class="on">베이직</button><button role="tab" data-b="2">스타터</button><button role="tab" data-b="3">10세트</button><button role="tab" data-b="4">30세트</button>
    </div>
    <div class="bout rv" aria-live="polite">
      <div class="bnum"><b id="bCount">2</b><span>가지 혜택</span></div>
      <ul id="bList"></ul>
    </div>
    <p class="note" style="margin:18px auto 0;max-width:640px">가치멘토팀 확정 기준 (2026년 12월 10일). 위 단계는 아래 단계 혜택을 모두 포함해요.</p>
  </div>
</section>

<section class="sec alt">
  <div class="wrap">
    <div class="rv">
      <div class="eyebrow">구매 단계별 멘티 혜택</div>
      <h2 class="h2">단계가 올라갈수록<br><span class="dim">혜택이 쌓여요</span></h2>
      <p class="lead">본사(파이업) 혜택과 별개로, 가치멘토팀이 멘티에게 직접 드리는 혜택이에요. 위 단계는 아래 단계 혜택을 모두 포함해요.</p>
    </div>
    <div class="steps rv">
      <div class="step"><div class="lv"><small>웨비나</small><b>참여자 전원</b><span>무료 설명회</span></div><ul><li>인스타그램 카드뉴스 자동 발행기 (웨비나 마지막에 제공)</li></ul></div>
      <div class="step"><div class="lv"><small>베이직</small><b>1세트</b><span>365,000원</span></div><ul><li>블로그 자동 포스팅 프로그램</li><li class="prev">+ 카드뉴스 자동 발행기</li></ul></div>
      <div class="step"><div class="lv"><small>스타터</small><b>누적 3세트</b><span>1,095,000원</span></div><ul><li>스타터 등급용 내 홈페이지 <a href="https://leadgeny.kr/i/FEC" target="_blank" rel="noopener">예시 보기 ↗</a></li><li>건강검진 할인권 1장</li><li class="prev">+ 블로그 자동 포스팅 · 카드뉴스 발행기</li></ul></div>
      <div class="step"><div class="lv"><small>아마추어</small><b>10세트</b><span>상담 안내</span></div><ul><li>내 멘토 소개용 홈페이지 <a href="https://leadgeny.kr/i/FK7" target="_blank" rel="noopener">예시 보기 ↗</a></li><li>쇼츠 영상 생성 프로그램</li><li>가치멘토팀 AI 프로그램 12개월 이용</li><li>건강검진 할인권 3장</li><li class="prev">+ 아래 단계 혜택 전부</li></ul></div>
      <div class="step top"><div class="lv"><small>라이징</small><b>30세트</b><span>1,095만 원</span></div><ul><li>마케팅 퍼널 복제 세팅: 지금 받고 있는 카톡 메시지 · 랜딩페이지 전체를 내 것으로 (가치멘토팀 기준 산정 가치 6,000만 원)</li><li>자동 메시지 시스템 (가치멘토팀 기준 산정 가치 1,000만 원) + 1년 발송 비용 지원</li><li>가치멘토팀 AI 프로그램 12개월 이용</li><li>건강검진 할인권 10장</li><li class="prev">+ 아래 단계 혜택 전부 · 광고 집행비는 본인 부담</li></ul></div>
      <div class="step"><div class="lv"><small>통합 패키지</small><b>띄부띄부 + 릴픽스</b><span>549만 원 (본사 공식가)</span></div><ul><li>띄부띄부 · 릴픽스 전용 홈페이지</li><li>전문 마케팅팀의 사업 확장 지원</li><li>가치멘토팀 AI 프로그램 평생 이용</li><li>건강검진 할인권 10장</li></ul></div>
    </div>
    <p class="note">가치멘토팀 확정 기준(2026년 12월 10일). 혜택 내용은 이후 변경될 수 있으며, 변경 시 이 페이지에 먼저 반영해요. '상당' · '산정 가치' 금액은 가치멘토팀 자체 산정 기준이며 현금으로 지급하지 않아요. 건강검진 할인권은 전국 33개 대학병원 관련 검진 할인권(장당 50만 원 상당 안내, 양도 가능)이며 현금이나 무료 검진권이 아니에요. 이용 병원 · 할인 금액 · 유효기간은 할인권 이용 안내를 따라요. 할인권 장수는 단계별 기준이며, 아래 단계 장수와 합산하지 않아요(예: 30세트는 10장). 수익을 보장하지 않습니다.</p>
  </div>
</section>

<section class="ben">
  <div class="wrap">
    <div class="rv">
      <div class="eyebrow">가장 큰 차이</div>
      <h2 class="h2">같은 파이업이라도<br><span class="dim">누구와 시작하느냐가</span> 달라요</h2>
      <p class="lead">본사 교육과 공동체 활동은 그대로 함께하고, 가치멘토팀은 그 위에 내 홈페이지와 마케팅 시스템을 더해 드려요.</p>
    </div>
    <div class="bgrid rv">
      <div class="star">
        <div><small>내 홍보 자산</small><b>실제로 운영 중인 페이지를<br>내 것으로 받아요</b><p>제품 안내 페이지와 부업 모집 페이지를 내 이름 · 내 가입 링크 · 내 상담 채널로 바꿔 드려요.</p><p style="margin-top:14px;font-size:13.5px;opacity:.85">제공 대상과 범위는 구매 단계에 따라 다르며 상담에서 안내해요.</p></div>
        <div class="lps">
          <a href="https://leadgeny.kr/lpo.php?seq=4d7a6b794e6a6735" target="_blank" rel="noopener"><div class="bb"><i></i><i></i><i></i><span>제품 안내 페이지 예시</span></div><img src="/assets/m/lp1.webp" width="600" height="600" loading="lazy" alt="룰루뷰 저녁 루틴 제품 안내 페이지 화면 예시"><div class="lc">제품 안내 페이지 <em>열어보기 ↗</em></div></a>
          <a href="https://leadgeny.kr/lpo.php?seq=4d7a6b794e6a6b78" target="_blank" rel="noopener"><div class="bb"><i></i><i></i><i></i><span>부업 모집 페이지 예시</span></div><img src="/assets/m/lp2.webp" width="600" height="600" loading="lazy" alt="파이업 AI 글쓰기 부업 모집 페이지 화면 예시"><div class="lc">부업 모집 페이지 <em>열어보기 ↗</em></div></a>
        </div>
      </div>
      <div><small>베이직부터</small><b>블로그 자동 포스팅</b><p>홍보글을 꾸준히 쌓는 일을 덜어 드려요. 기여 장려금이 인정되는 홍보 게시물 작성에도 도움이 돼요.</p></div>
      <div><small>함께 운영</small><b>멘티 단톡방 피드백</b><p>홍보물과 문의 응대를 팀이 함께 보고 바로 피드백해요. 혼자 잘못 안내해 고객을 놓치지 않게요.</p></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap center rv">
    <h2 class="h2">혜택보다 먼저<br><span class="dim">안전장치를</span> 확인하세요</h2>
    <div class="safe" style="text-align:left">
      <div><b>가입비 · 유지비 없어요</b><p>파이업은 교육비, 등급 유지용 의무 구매도 없어요.</p></div>
      <div><b>판매 · 결제 · 환불은 회사가</b><p>내가 주문을 받거나 돈을 받지 않아요. 소개는 1대1 직접 소개만 계산해요.</p></div>
    </div>
  </div>
</section>
'''

GRADES = [('베이직 장려금', '신청 즉시', 1), ('스타터 보너스', '3세트', 2), ('아마추어 보너스', '10세트', 3), ('라이징 보너스', '30세트', 4), ('세미 프로 보너스', '50세트', 5),
          ('프로 보너스', '100세트', 6), ('세미마스터즈 보너스', '250세트', 7), ('마스터즈 보너스', '500세트', 8), ('프로마스터즈 보너스', '1,000세트', 9), ('프레지덴셜 보너스', '5,000세트', 10), ('퀸 보너스', '10,000세트', 11)]

PIEUP = f'''
<section class="sec alt">
  <div class="wrap">
    <div class="split rev">
      <div class="rv">
        <div class="eyebrow">파이업이란</div>
        <h2 class="h2">제품을 써 보고<br><span class="dim">알리는</span> 크리에이터</h2>
        <p class="lead">룰루뷰 홈케어 화장품의 공식 판매처이자 크리에이터 프로그램이에요. 마케팅 비용을 광고 대행사 대신, 제품을 직접 써 보고 알리는 회원에게 나눠요.</p>
        <div class="facts">
          <div class="fact"><b>365,000원</b><span>크리에이터 세트, 1인 1회 구매</span></div>
          <div class="fact"><b>AI 프로그램 2종</b><span>영상 촬영 가이드 · 홍보글 자동 작성 (광고 표기·고유 링크 자동 삽입)</span></div>
          <div class="fact"><b>가입비·유지비 없음</b><span>교육비, 등급 유지용 의무 구매도 없어요</span></div>
          <div class="fact"><b>판매·결제·환불은 회사가</b><span>크리에이터는 주문·대금을 받지 않아요</span></div>
          <div class="fact"><b>1대1 직접 소개만</b><span>공식 FAQ에 "다단계 아님" 명시</span></div>
          <div class="fact"><b>오후 2시 전 당일 발송</b><span>5만 원 이상 무료 배송</span></div>
        </div>
      </div>
      <div class="show rv"><div class="ph"><div class="bar"><i></i></div><div class="in">
        <div class="big">피부 고민으로 고르기</div>
        <div class="set on"><i></i><div><b>기초 주름케어</b><span>엑티브 엔케이셀 키트 3종</span></div></div>
        <div class="set"><i></i><div><b>기본 피부케어</b><span>딥 클렌저 · 미스트 · 리본 크림</span></div></div>
        <div class="set"><i></i><div><b>물광메이크업용</b><span>클렌저 · 필링젤 · 미스트</span></div></div>
        <div class="set"><i></i><div><b>탄력 영양케어</b><span>세럼 · 리본 크림 · 미스트</span></div></div>
        <div style="margin-top:10px;background:#191f28;color:#fff;border-radius:12px;text-align:center;padding:10px;font-weight:700">365,000원 · 세트 담기</div>
      </div></div></div>
    </div>

    <div class="rv">
      <h3 class="h3">크리에이터 세트 8종, 피부 고민으로 골라요</h3>
      <p class="sublead">모든 세트는 365,000원이고 AI 프로그램 2종, 크리에이터 신청 자격, P포인트 1,000P가 함께 들어 있어요(라이트 세트는 AI 2종 표기 없음). 정가 대비 63~74% 할인 표기.</p>
      <div class="tw"><table>
        <thead><tr><th>세트</th><th>구성</th><th>이런 분께</th></tr></thead>
        <tbody>
          <tr class="hi"><td><b>기초 주름케어</b> <span class="badge">처음이라면</span></td><td>엑티브 엔케이셀 키트 3종 (정가 440,000원)</td><td>주름·탄력, 무엇을 고를지 모를 때</td></tr>
          <tr><td><b>기본 피부케어</b></td><td>딥 클렌저, 트리플 액티브 미스트, 리본 크림</td><td>세안부터 기본을 잡고 싶을 때</td></tr>
          <tr><td><b>딥 클렌징 케어</b></td><td>리본 크림, 딥 클렌저, 케어 필링젤</td><td>번들거림·모공이 고민일 때</td></tr>
          <tr><td><b>물광메이크업용</b></td><td>딥 클렌저, 케어 필링젤, 트리플 액티브 미스트</td><td>물광 피부 표현을 원할 때</td></tr>
          <tr><td><b>필링 결케어</b></td><td>케어 필링젤, 스피큘 앰플, 리본 크림</td><td>피부 결 정돈</td></tr>
          <tr><td><b>각질제거 피부탈각</b></td><td>딥 클렌저, 케어 필링젤, 스피큘 앰플</td><td>각질이 많고 피부가 두꺼운 편 (따끔거림 · 1~2주 각질 올라옴 사전 고지)</td></tr>
          <tr><td><b>탄력 영양케어</b></td><td>스킨 트렌스포밍 세럼, 리본 크림, 트리플 액티브 미스트</td><td>영양·탄력 관리</td></tr>
          <tr><td><b>라이트</b></td><td>딥 클렌저, 인퓨젠 바디 미스트 · 토너 · 소르베 크림</td><td>가볍고 산뜻한 사용감 (정가 996,000원)</td></tr>
        </tbody>
      </table></div>
      <p class="note">파이업 공식 사이트 기준(2026년 11월 30일 확인). 룰루뷰 제품은 고농축이라 40~50대에게 잘 맞고, 20~30대 초반은 주 2~3회 영양팩처럼 쓰도록 안내해요. 피부에 따라 사용감은 다를 수 있어요.</p>
    </div>

    <div class="rv">
      <h3 class="h3">수익 구조는 네 가지예요</h3>
      <div class="grid g4">
        <div class="card"><small>① 세트 소개</small><b class="v">30,000원</b><p>내 가입 링크로 가입한 분이 첫 크리에이터 세트를 결제하면, 계정당 1회. 한 번 내 링크로 가입한 분은 평생 내 소개로 남아요.</p></div>
        <div class="card"><small>② 제품 링크</small><b class="v">결제액의 6%</b><p>내 링크로 들어와 48시간 안에 결제하면 첫 구매·재구매 모두 적립 (크리에이터 세트 제외).</p></div>
        <div class="card"><small>③ 등급 장려금</small><b class="v">등급별 풀 5%</b><p>배분기준금액의 5%를 등급마다 풀로 잡아 그 등급 달성자끼리 균등 분배. 상위 등급은 하위 등급 풀도 함께 받아요.</p></div>
        <div class="card"><small>④ 기여 장려금</small><b class="v">매일 5%</b><p>그날 기여 활동이 1건 이상 인정된 크리에이터 전원이 <b>등급과 관계없이</b> 균등 분배.</p></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">공헌장려금은 이렇게 계산해요</h3>
      <p class="sublead">공헌장려금(등급 장려금 · 기여 장려금)은 '매출'이 아니라 매출에서 비용을 뺀 <b>배분기준금액</b>을 기준으로 나눠요.</p>
      <div class="calc"><span>결제금액</span><i>−</i><span>부가세</span><i>−</i><span>제품 공급가</span><i>−</i><span>결제 수수료</span><i>=</i><span class="r">배분기준금액</span></div>
      <div class="pool">
        <div><h4>등급 장려금</h4><p>배분기준금액의 5%씩 등급별 풀을 만들어요. 등급이 높을수록 받는 풀이 늘어요(베이직 1개 → 퀸 11개). 한 번 오른 등급은 내려가지 않아요.</p></div>
        <div><h4>기여 장려금</h4><p>매일 배분기준금액의 5%를, 그날 재구매 · 세트 소개 · 신규 고객 첫 구매 · 홍보 활동 중 1개 이상 인정된 분이 나눠요. 인스타 · 블로그 · 스레드 홍보 게시물 1건도 인정되고, AI 자동 작성 게시물도 인정돼요. 베이직(1세트)도 대상이에요.</p></div>
      </div>
      <div class="tw"><table>
        <thead><tr><th>매출일</th><th style="text-align:right">기여 풀</th><th style="text-align:right">함께 받은 인원</th><th style="text-align:right">1인당</th></tr></thead>
        <tbody>
          <tr><td>2026년 11월 24일 (화)</td><td class="n">712,505원</td><td class="n">213명</td><td class="n">3,345원</td></tr>
          <tr><td>2026년 11월 26일 (목)</td><td class="n">1,389,085원</td><td class="n">236명</td><td class="n">5,885원</td></tr>
        </tbody>
      </table></div>
      <p class="note">실제 배분 화면 기준 사례입니다. 1인당 금액은 그날 매출과 참여 인원에 따라 매일 달라지며, 참여자가 늘면 1인당 금액은 줄고, 매출이 없는 날은 지급되지 않습니다. 다른 날의 금액을 뜻하지 않으며 금액 보장이 없고 투자·금융상품이 아닙니다. 베이직 장려금은 1인 누적 35만 원 한도가 있습니다(위 등급은 한도 없음).</p>
    </div>

    <div class="rv">
      <h3 class="h3">등급은 11단계, 세트 실적으로 올라가요</h3>
      <div class="tw"><table>
        <thead><tr><th>등급</th><th style="text-align:right">필요 세트</th><th style="text-align:right">받는 풀 수</th></tr></thead>
        <tbody>{''.join(f'<tr{" class=hi" if g[1] in ("3세트","30세트") else ""}><td><b>{g[0]}</b></td><td class="n">{g[1]}</td><td class="n">{g[2]}개</td></tr>' for g in GRADES)}</tbody>
      </table></div>
      <div class="grid g3">
        <div class="card"><small>실적 인정</small><b class="v">1세트 = 365,000원</b><p>직접 소개한 분의 누적 구매(첫 결제일부터 180일)가 365,000원을 넘을 때마다 1세트. 쌓인 실적은 180일 뒤에도 유지돼요. 링크로만 들어온 구매는 6% 적립만 돼요.</p></div>
        <div class="card"><small>본인 구매</small><b class="v">홍보 인증 필요</b><p>365,000원마다 1세트. 구매한 제품 전부를 홍보 콘텐츠로 만들어 회사 승인을 받아야 실적이 되고, 등급만 올려 줘요. 1회 100만 원 이상이나 같은 제품 5개 초과 구매는 사용 목적을 소명해요.</p></div>
        <div class="card"><small>정산</small><b class="v">7일 후 확정</b><p>확정 금액만 1만 원 단위로 출금 신청, 월~일 신청분은 다음 주 금요일 지급. 3.3% 원천징수 (100만 원 신청 시 96.7만 원 입금).</p></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">시작은 이렇게 골라요</h3>
      <div class="pricecards">
        <div class="pc"><h4>베이직 1세트</h4><div class="p">365,000원</div><ul><li>제품 + AI 프로그램 2종</li><li>월 30,417원 × 12개월 (하루 약 1,000원)</li><li>처음부터 큰 비용 없이 경험</li></ul><a class="btn sm dk" style="margin-top:16px" href="https://pie-up.com/p/pack-basic?ref=5KKFMDFC" target="_blank" rel="noopener">베이직으로 시작 ↗</a></div>
        <div class="pc best"><span class="tag">추천</span><h4>스타터 3세트</h4><div class="p">1,095,000원</div><ul><li>처음부터 스타터 등급으로 출발</li><li>월 91,250원 × 12개월 (하루 약 3,000원)</li><li>받는 장려금 풀 2개</li></ul><a class="btn sm" style="margin-top:16px" href="https://pie-up.com/p/starter-set?ref=5KKFMDFC" target="_blank" rel="noopener">스타터로 시작 ↗</a></div>
        <div class="pc"><h4>라이징 30세트</h4><div class="p">1,095만 원</div><ul><li>마케팅 퍼널 시스템 세팅 (가치멘토팀 기준 산정 가치 6,000만 원)</li><li>자동 메시지 시스템 + 1년 발송 비용 지원</li><li>광고 집행비는 본인 부담</li></ul></div>
      </div>
      <p class="note">구매 버튼은 파이업 공식몰(pie-up.com)로 연결돼요. 할부 금액은 무이자 할부 가정 단순 계산이며 카드사별 조건이 다르고 유이자 시 수수료가 추가됩니다. 10 · 30세트는 구매한 제품을 모두 홍보 인증해야 실적이 되며, 1회 100만 원 이상 구매 시 사용 목적 소명이 필요합니다. 월 구매 한도 2,000만 원. 단계별 멘티 혜택은 <a href="/benefit/">멘티 혜택</a>에서 확인하세요.</p>
    </div>
  </div>
</section>
'''

DDBU = f'''
<section class="sec">
  <div class="wrap">
    <div class="rv center"><h2 class="h2">원하는 시간에,<br><span class="dim">원하는 만큼만</span></h2></div>
    <div class="promise rv">
      <div><i><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg></i><b>내가 원하는 시간만큼</b><p>하루 1시간도, 주말도, 퇴근 후에도. 일감은 희망할 때만 골라서 해요.</p></div>
      <div><i><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/></svg></i><b>익숙해지면 스마트폰으로</b><p>처음엔 PC로 배우고, 손에 익으면 이동 중에도 처리하는 분이 많아요.</p></div>
      <div><i><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 3l2.5 5 5.5.8-4 3.9.9 5.5L12 15.6 7.1 18.2l.9-5.5-4-3.9 5.5-.8z"/></svg></i><b>초보도 AI 도구로</b><p>키워드와 업체 정보를 넣으면 AI 도구가 목차와 초안을 먼저 만들어 줘요.</p></div>
      <div><i><svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#3182f6" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 19h16M7 15l3-3 3 2 5-6"/></svg></i><b>지정작가가 되면 단가 상승</b><p>트레이닝과 포트폴리오를 거쳐 지정작가가 되면 건당 단가가 올라가요.</p></div>
    </div>
  </div>
</section>

<section class="sec alt">
  <div class="wrap">
    <div class="split">
      <div class="rv">
        <div class="eyebrow">띄부띄부 · AI 원고 부업</div>
        <h2 class="h2">본사 일감이<br><span class="dim">끝없이</span> 올라와요</h2>
        <p class="lead">'띄어쓰기 부업'에서 나온 이름이에요. AI 원고 도구로 광고주가 의뢰한 업체 홍보글을 쓰거나 검수하는 일감을 해요. 트레이닝과 블로그 포트폴리오를 거쳐 지정작가가 되면 단가가 올라가요.</p>
        <div class="facts">
          <div class="fact"><b>잔여 일감 185,682건</b><span>공식 사이트 메인 표시, 2026-11-30 조회</span></div>
          <div class="fact"><b>1인 150건 일감 보장제</b><span>2025년 12월 기준 약 100만 원 상당, 3개월마다 30~40건 증가 예정 (조정될 수 있음)</span></div>
          <div class="fact"><b>원하는 일감만 선택</b><span>용역은 희망자만, 매주 정산</span></div>
          <div class="fact"><b>최고 50,000원 단가 예정</b><span>본사 공지 기준 향후 계획</span></div>
        </div>
      </div>
      <div class="show rv">
        <figure style="margin:0"><div class="ph">{vid('ilgam.mp4','스크롤해도 계속 이어지는 일감 목록 화면')}</div><div class="cap">끝없이 이어지는 일감 목록</div></figure>
        <figure style="margin:0"><div class="ph sm">{vid('hyup.mp4','일감마다 수익금이 표시된 협찬 신청 화면')}</div><div class="cap">일감마다 수익금 표시 · 협찬 신청</div></figure>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">검수 일감 313페이지, 종합 일감 902페이지</h3>
      <p class="sublead">실제 일감 목록 화면이에요. 검수 일감은 건당 8,000원, 종합 일감은 건당 18,000원이 표시돼 있어요.</p>
      <div class="media"><figure style="width:min(900px,100%)"><div class="fr" style="border-width:0;border-radius:18px;box-shadow:0 20px 50px rgba(23,23,28,.12)"><img src="/assets/m/gumsu.webp" loading="lazy" alt="띄부띄부 검수 일감 목록 313페이지와 종합 일감 목록 902페이지, 단가 8,000원과 18,000원"></div><figcaption>띄부띄부 검수 · 종합 일감 목록 (촬영 시점 화면)</figcaption></figure></div>
    </div>

    <div class="rv">
      <h3 class="h3">키워드를 넣으면 원고 초안이 나와요</h3>
      <p class="sublead">레전드프로 도구 실제 작업 화면이에요. 업체 · 글 유형 · 글자수 · 말투를 고르면 목차를 뽑고 초안을 만들어 줘요.</p>
      <div class="media">
        <figure><div class="fr" style="width:240px">{vid('smart.mp4','스마트초안 작업 화면')}</div><figcaption><b>스마트초안</b>업체·글 유형·말투를 고르면 목차와 초안 생성</figcaption></figure>
        <figure><div class="fr" style="width:240px">{vid('pro.mp4','스마트초안 프로 작업 화면')}</div><figcaption><b>스마트초안 프로</b>소개 내용을 넣으면 목차부터 짜서 원고 완성</figcaption></figure>
        <figure><div class="fr" style="width:240px">{vid('wrap.mp4','자동 줄바꿈 작업 화면')}</div><figcaption><b>자동 줄바꿈</b>14~30자 단위로 나눠 모바일에서 읽기 좋게</figcaption></figure>
      </div>
      <div class="flow" style="margin-top:44px">
        <div class="on"><b>패키지 구매</b><span>도구가 열리고 포인트 지급</span></div>
        <div><b>트레이닝</b><span>원고 기준 · 맞춤법 익히기</span></div>
        <div><b>포트폴리오</b><span>블로그 포트폴리오 만들기</span></div>
        <div><b>일감 수행 · 매주 정산</b><span>지정작가가 되면 단가 상승</span></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">한 건에 얼마일까요</h3>
      <div class="tw"><table>
        <thead><tr><th>용역</th><th style="text-align:right">건당 단가</th></tr></thead>
        <tbody>
          <tr><td>해외 환경 용역 · 베테랑 · 레전드 일반회원</td><td class="n">4,000~18,000원</td></tr>
          <tr class="hi"><td>해외 환경 용역 · 지정작가</td><td class="n">8,000~35,000원</td></tr>
          <tr><td>향후 계획</td><td class="n">최고 50,000원 예정</td></tr>
          <tr><td>기타 용역</td><td>해외 투어 용역(촬영·리뷰), 상품 판매 용역(애널리스트&amp;MD, 마케터, 크리에이터)</td></tr>
        </tbody>
      </table></div>
    </div>

    <div class="rv">
      <h3 class="h3">띄부띄부 패키지 가격</h3>
      <div class="pricecards">
        <div class="pc best"><span class="tag">통합 패키지에 포함</span><h4>레전드프로</h4><div class="p">449만 원</div><ul><li>스마트초안 플러스 · 프로</li><li>자동 줄바꿈 · 텍스트 머지</li><li>글자수 세기 · 단어 분석기</li></ul></div>
        <div class="pc"><h4>레전드</h4><div class="p">399만 원</div><ul><li>스마트초안 플러스 · 스마트초안</li><li>기본 도구</li></ul></div>
        <div class="pc"><h4>베테랑프로</h4><div class="p">329만 원</div><ul><li>스마트초안 프로 · 스마트초안</li><li>기본 도구</li></ul></div>
        <div class="pc"><h4>베테랑</h4><div class="p">299만 원</div><ul><li>스마트초안</li><li>기본 도구</li></ul></div>
        <div class="pc"><h4>루키</h4><div class="p">99만 원</div><ul><li>기본 도구만</li><li>용역 업무 불가</li></ul></div>
      </div>
      <p class="note">띄부띄부 공식 사이트 기준(2026년 11월 30일 조회). 스마트초안 계열은 회당 95P, 자동 줄바꿈 45P, 텍스트 머지 · 글자수 · 단어 분석은 무료. 일감 수와 단가는 본사 사업 상황에 따라 조정될 수 있으며 수익을 보장하지 않습니다. 회사가 10,000포인트를 지급한 다음 날부터 7일 이내 환불 요청이 가능하지만, 프로그램을 1회 이상 사용하면 환불이 불가합니다.</p>
    </div>

    <div class="rv">
      <h3 class="h3">띄부띄부를 소개하면 생기는 수익</h3>
      <div class="refx">
        <div class="r1"><small>띄부띄부 449만 원 패키지 소개 시</small><div class="amt"><em>최대</em>325만 원</div><span>실적 1건당 소개 수수료</span></div>
        <div class="r2"><small>통합 패키지(549만 원) 소개 시</small><div class="amt"><em>최대</em>400만 원</div><span>실적 1건당 소개 수수료</span></div>
        <div class="r3"><b>꼭 확인하세요</b><ul><li>12개월 할부 가능, 등급 변경 불가</li><li>소개받은 분이 환불하면 소개 수수료는 미지급 · 환수</li><li>실제 지급액 · 시점은 상담에서 최신 기준으로 안내</li></ul><a href="/bundle/#refer">소개 수익 자세히 보기 →</a></div>
      </div>
      <p class="note">소개 수수료는 본사 기준에 따른 실적 1건당 최대 금액이며 수익을 보장하지 않습니다.</p>
    </div>
  </div>
</section>
'''

REELFIX = f'''
<section class="sec alt">
  <div class="wrap">
    <div class="split rev">
      <div class="rv">
        <div class="eyebrow">릴픽스 · AI 영상 부업</div>
        <h2 class="h2">영상 일감은<br><span class="dim">더 많아져요</span></h2>
        <p class="lead">대본을 넣으면 AI가 씬 구성 · 이미지 · 나레이션 · 자막까지 만들어 주는 영상 제작 플랫폼이에요. 트레이닝 약 2~3일 뒤부터 영상 일감을 받고, 편집자 등급이 오르면 단가가 올라가요.</p>
        <div class="facts">
          <div class="fact"><b>용역 2,000~120,000원</b><span>릴픽스 메인 사이트 표기 일감 범위</span></div>
          <div class="fact"><b>협찬 12,000~300,000원</b><span>협찬 일감 표기 범위</span></div>
          <div class="fact"><b>광고주 직접 연결 20%</b><span>의뢰비의 20% 고정 수익 구조 표기</span></div>
          <div class="fact"><b>한 번 결제로 평생 사용</b><span>튜토리얼 보너스 10,000P</span></div>
        </div>
      </div>
      <div class="show rv"><figure style="margin:0"><div class="ph" style="background:#000">{vid('rf.mp4','릴픽스 영상 일감 목록 휴대폰 화면')}</div><div class="cap">광고릴스 AI 일감이 줄지어 올라오는 일감 목록 (촬영 시점 화면)</div></figure></div>
    </div>

    <div class="rv">
      <h3 class="h3">대본만 넣으면 영상이 완성돼요</h3>
      <div class="flow" id="steps">
        <div class="on"><b>대본 입력</b><span>직접 쓰거나 대본 스튜디오로</span></div>
        <div><b>자동 생성</b><span>씬 구성 · 이미지 · 나레이션</span></div>
        <div><b>자막 꾸미기</b><span>자동 자막과 다양한 폰트</span></div>
        <div><b>다운로드</b><span>릴스 · 쇼츠 · 유튜브로 바로</span></div>
      </div>
      <div class="media" style="align-items:flex-end">
        <figure><div class="fr" style="width:250px">{vid('short.mp4','릴픽스로 만든 숏폼 9:16 영상 예시')}</div><figcaption><b>숏폼 9:16 제작 예시</b>릴스 · 쇼츠 · 틱톡용 세로 영상 앞부분</figcaption></figure>
        <figure><div class="fr" style="width:min(520px,88vw)">{vid('wide.mp4','릴픽스로 만든 가로 16:9 영상 예시')}</div><figcaption><b>가로 16:9 제작 예시</b>유튜브 본편용 가로 영상 앞부분</figcaption></figure>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">영상 만드는 데 필요한 기능이 다 들어 있어요</h3>
      <div class="feat">
        <div><b>숏폼 · 롱폼 AI 영상</b><p>세로 9:16과 가로 16:9를 모두 만들어요.</p></div>
        <div><b>대본 스튜디오</b><p>주제만 정하면 대본 초안을 함께 써요.</p></div>
        <div><b>자동 나레이션 · 자막</b><p>목소리와 자막을 자동으로 입혀요.</p></div>
        <div><b>영상 에디터</b><p>씬 순서 · 이미지 · 자막을 직접 다듬어요.</p></div>
        <div><b>유튜브 Outliner</b><p>롱폼 영상의 구성을 먼저 잡아 줘요. (MASTER 이상)</p></div>
        <div><b>광고릴스 AI</b><p>제품 · 업체 홍보용 릴스를 만들어요. (PRO PLUS 이상)</p></div>
        <div><b>협찬 촬영 가이드 AI</b><p>협찬 촬영 구성을 안내해요. (PRO PLUS 이상)</p></div>
        <div><b>한 번 결제로 평생 사용</b><p>튜토리얼 보너스 10,000P를 드려요.</p></div>
      </div>
    </div>

    <div class="rv">
      <h3 class="h3">편집자 등급이 오르면 단가가 올라가요</h3>
      <div class="tw"><table>
        <thead><tr><th>일감</th><th style="text-align:right">새싹 · 주니어</th><th style="text-align:right">시니어</th><th style="text-align:right">리드</th></tr></thead>
        <tbody>
          <tr><td>영상</td><td class="n">1,200원 (+픽 300)</td><td class="n">2,500원 (+1,500)</td><td class="n">4,000원 (+2,000)</td></tr>
          <tr><td>이펙트</td><td class="n">500원</td><td class="n">1,000원</td><td class="n">1,500원</td></tr>
          <tr><td>대본</td><td class="n" colspan="3">건당 500원</td></tr>
          <tr class="hi"><td>크리에이터 전용</td><td class="n" colspan="3">6,000~30,000원</td></tr>
        </tbody>
      </table></div>
      <p class="note">reel-fix.com 공개 단가 기준(2026-09-22). 편집자 등급: 새싹 → 주니어 → 시니어 → 리드, 회원 등급: 일반 → 크리에이터 → 대표크리에이터. 원클릭 AI 영상화 300원(20초). 일감은 선택이며 수익을 보장하지 않습니다.</p>
    </div>

    <div class="rv">
      <h3 class="h3">릴픽스 패키지 가격</h3>
      <div class="pricecards">
        <div class="pc"><h4>PRO</h4><div class="p">298만 원</div><ul><li>AI 영상 제작 기본 기능</li></ul></div>
        <div class="pc"><h4>PRO PLUS</h4><div class="p">329만 원</div><ul><li>+ 광고릴스 AI</li><li>+ 협찬 촬영 가이드 AI</li></ul></div>
        <div class="pc"><h4>MASTER</h4><div class="p">398만 원</div><ul><li>+ 유튜브 Outliner</li><li>+ 심화 과정</li></ul></div>
        <div class="pc best"><span class="tag">대표 추천 · 통합 패키지에 포함</span><h4>MASTER PLUS</h4><div class="p">449만 원</div><ul><li>Outliner + 광고릴스 AI</li><li>+ 협찬 촬영 가이드 AI</li></ul></div>
      </div>
      <p class="note">릴픽스 공식 사이트 기준(2026년 12월 3일 확인). 일시불 · 계좌이체 · 여러 카드 분할 · 12개월 할부 가능, 가격은 상담 시점에 따라 바뀔 수 있습니다. 환불 규정은 결정 전 상담에서 꼭 확인하세요.</p>
    </div>

    <div class="rv">
      <h3 class="h3">릴픽스를 소개하면 생기는 수익</h3>
      <div class="refx">
        <div class="r1"><small>릴픽스 449만 원 패키지 소개 시</small><div class="amt"><em>최대</em>325만 원</div><span>실적 1건당 소개 수수료</span></div>
        <div class="r2"><small>통합 패키지(549만 원) 소개 시</small><div class="amt"><em>최대</em>400만 원</div><span>실적 1건당 소개 수수료</span></div>
        <div class="r3"><b>꼭 확인하세요</b><ul><li>12개월 할부 가능, 등급 변경 불가</li><li>소개받은 분이 환불하면 소개 수수료는 미지급 · 환수</li><li>실제 지급액 · 시점은 상담에서 최신 기준으로 안내</li></ul><a href="/bundle/#refer">소개 수익 자세히 보기 →</a></div>
      </div>
      <p class="note">소개 수수료는 본사 기준에 따른 실적 1건당 최대 금액이며 수익을 보장하지 않습니다.</p>
    </div>
  </div>
</section>
'''

BUNDLE = f'''
<section class="dk">
  <div class="wrap">
    <div class="rv">
      <div class="eyebrow">VIDEO + WRITING 통합 패키지</div>
      <h2 class="h2">글 일감과 영상 일감을<br><span class="dim">한 번에</span> 시작해요</h2>
      <p class="lead">띄부띄부와 릴픽스는 같은 회사의 서비스예요. 둘을 함께 하면 쓸 수 있는 도구와 받을 수 있는 일감이 함께 넓어져요.</p>
    </div>
    <div class="pk rv">
      <div>
        <div style="color:#b0b8c1">본사 공식 통합 특별가 · <span class="strike">정가 898만 원</span> · 349만 원 할인</div>
        <div class="price">549만 원</div>
        <ul><li>릴픽스 MASTER PLUS 전체 (449만 원 구성): 유튜브 Outliner · 광고릴스 AI · 협찬 촬영 가이드 AI</li><li>띄부띄부 레전드프로 (449만 원 구성): 스마트초안 플러스 · 프로, 텍스트 머지, 자동 줄바꿈, 단어 분석기, 글자수 세기, 관련 프로그램 업그레이드 무료</li><li>한 번 결제로 평생 사용</li><li>월 457,500원 × 12개월 · 하루 약 15,000원</li></ul>
      </div>
      <div class="plus">
        <div style="opacity:.85">가치멘토팀이 더하는 것</div>
        <div style="font-size:clamp(26px,3vw,36px);font-weight:800;line-height:1.2;margin-top:6px">전용 홈페이지와<br>전문 마케팅팀 지원</div>
        <ul><li>띄부띄부 · 릴픽스 전용 홈페이지 제작</li><li>전문 마케팅팀의 사업 확장 지원</li><li>가치멘토팀 AI 프로그램 평생 이용 · 건강검진 할인권 10장</li></ul>
      </div>
    </div>
    <div class="rv">
      <h3 class="h3">따로 사면 898만 원, 함께 사면 549만 원</h3>
      <div class="tw"><table>
        <thead><tr><th>구분</th><th>구성</th><th style="text-align:right">가격</th></tr></thead>
        <tbody>
          <tr><td>릴픽스 단품</td><td>MASTER PLUS</td><td class="n">449만 원</td></tr>
          <tr><td>띄부띄부 단품</td><td>레전드프로</td><td class="n">449만 원</td></tr>
          <tr class="hi"><td><b>통합 패키지</b></td><td>MASTER PLUS + 레전드프로 전체</td><td class="n">549만 원</td></tr>
        </tbody>
      </table></div>
      <p class="note">549만 원은 본사 공식가이며 가치멘토팀 할인가가 아닙니다. 할부는 무이자 할부 가정 단순 계산(카드사별 조건 상이, 유이자 시 수수료 추가)입니다. 단품 구매 시 가치멘토팀 지원 범위는 상담에서 안내합니다. 결정 전에 환불 규정, 소개 수수료 환수 조건, 일감 · 단가 조정 가능성을 꼭 확인하세요.</p>
    </div>
  </div>
</section>

<section class="sec" id="refer">
  <div class="wrap">
    <div class="rv">
      <div class="eyebrow">소개 수익</div>
      <h2 class="h2">일하는 수익에<br><span class="dim">소개 수익까지</span></h2>
      <p class="lead">띄부띄부 · 릴픽스를 지인에게 소개하면, 본사 기준에 따라 실적 1건당 소개 수수료가 생겨요.</p>
    </div>
    <div class="ref rv">
      <div><small>AI 원고 부업 · 띄부띄부</small><div class="pr">449만 원 패키지</div><div class="amt"><em>최대</em>325만 원</div><div class="pr" style="margin:6px 0 0">실적 1건당 소개 수수료</div></div>
      <div class="best"><small>통합 패키지</small><div class="pr">549만 원</div><div class="amt"><em>최대</em>400만 원</div><div class="pr" style="margin:6px 0 0">실적 1건당 소개 수수료</div></div>
      <div><small>AI 영상 부업 · 릴픽스</small><div class="pr">449만 원 패키지</div><div class="amt"><em>최대</em>325만 원</div><div class="pr" style="margin:6px 0 0">실적 1건당 소개 수수료</div></div>
    </div>
    <div class="grid g3 rv">
      <div class="card"><small>파이업</small><b class="v">세트 소개 30,000원</b><p>파이업 크리에이터 세트 소개는 계정당 1회 30,000원, 제품 링크는 결제액의 6%예요.</p></div>
      <div class="card"><small>할부</small><b class="v">12개월 할부 가능</b><p>449만 원 패키지는 월 약 374,167원, 549만 원은 월 457,500원(무이자 가정)이에요. 등급 변경은 불가해요.</p></div>
      <div class="card"><small>꼭 확인</small><b class="v">환불 시 환수</b><p>소개받은 분이 환불하면 그로 인해 생긴 소개 수수료는 미지급되거나 환수돼요.</p></div>
    </div>
    <p class="note rv">소개 수수료는 본사 기준에 따른 실적 1건당 최대 금액이며, 실제 지급액과 지급 시점은 상담에서 최신 기준으로 안내해 드립니다. 수익을 보장하지 않습니다.</p>
  </div>
</section>
'''

# ───────────────────────── 정보 글 ─────────────────────────
ARTICLES = [
 dict(slug='pieup-mlm', tag='신뢰 · 검증',
  title='파이업 다단계 아닌가요? 공식 자료로 확인하는 5가지',
  desc='파이업이 다단계인지 궁금할 때 확인할 5가지: 1대1 직접 소개, 회사가 하는 판매·결제·환불, 가입비·유지비 없음, 의무 구매 없음, 공식 FAQ 안내. 2026년 12월 기준.',
  answer='<b>파이업 공식 FAQ는 다단계가 아니라고 안내합니다.</b> 소개 실적은 1대1 직접 소개만 계산하고, 판매 · 결제 · 환불은 회사가 직접 하며, 가입비 · 유지비 · 의무 구매가 없습니다(2026년 11~12월 공식 사이트 기준). 다만 법적 판단은 이 글이 대신할 수 없으니 아래 기준을 직접 확인해 보세요.',
  body='''
<h2>1. 소개 실적은 1대1 직접 소개만 계산해요</h2>
<p>파이업의 세트 소개 적립(30,000원)과 등급 실적은 내가 직접 소개한 분의 구매만 인정돼요. 내가 소개한 분이 다시 소개한 사람의 실적이 나에게 올라오는 구조가 아니에요. 링크로만 들어온 다른 사람의 구매는 등급 실적이 아니라 결제액의 6% 링크 적립만 돼요.</p>
<h2>2. 판매 · 결제 · 환불은 회사가 해요</h2>
<p>크리에이터는 주문을 받거나 대금을 받지 않아요. 고객은 파이업 공식몰(pie-up.com)에서 직접 결제하고, 배송과 환불도 회사가 처리해요. 크리에이터가 재고를 떠안거나 물건을 직접 파는 구조가 아니에요.</p>
<h2>3. 가입비 · 유지비 · 교육비가 없어요</h2>
<p>크리에이터 세트(365,000원)는 가입비가 아니라 화장품과 AI 프로그램 2종이 들어 있는 상품이에요. 크리에이터 신청은 선택이고, 신청하지 않아도 제품과 AI 프로그램을 쓸 수 있어요.</p>
<h2>4. 등급을 지키기 위한 의무 구매가 없어요</h2>
<p>한 번 오른 등급은 내려가지 않고, 매달 일정 금액을 사야 등급이 유지되는 규칙도 없어요. 반대로 본인 구매로 등급을 올리려면 구매한 제품 전부를 홍보 콘텐츠로 만들어 회사 승인을 받아야 해요. 되팔기나 장려금만을 위한 구매는 취소 · 환불 · 장려금 조정 대상이에요.</p>
<h2>5. 장려금은 보장된 수익이 아니에요</h2>
<p>등급 장려금과 기여 장려금은 매출에서 부가세 · 제품 공급가 · 결제 수수료를 뺀 배분기준금액의 5%를 나누는 방식이라, 매출과 참여 인원에 따라 매일 달라지고 매출이 없는 날은 지급되지 않아요. 투자 · 금융상품이 아니에요.</p>
<h2>한눈에 보기</h2>
<div class="tw"><table><thead><tr><th>확인 항목</th><th>파이업 (공식 사이트 기준)</th></tr></thead><tbody>
<tr><td>실적 계산</td><td>1대1 직접 소개만</td></tr><tr><td>판매 · 결제 · 환불</td><td>회사가 직접</td></tr><tr><td>가입비 · 유지비</td><td>없음</td></tr><tr><td>등급 유지 의무 구매</td><td>없음, 등급 하락 없음</td></tr><tr><td>수익 보장</td><td>없음 (매출 연동)</td></tr></tbody></table></div>
<h2>시작 전에 꼭 확인하세요</h2>
<ul><li>환불: 단순 변심은 수령일부터 7일 이내(개봉 · 사용 시 불가)</li><li>세금: 출금 시 3.3% 원천징수, 다음 해 종합소득세 합산</li><li>본인 구매 실적: 제품 전부 홍보 인증 필요</li></ul>
''',
  faq=[F['mlm'], F['fee'], F['guarantee']],
  src='파이업 공식 사이트 pie-up.com (크리에이터 안내 · FAQ, 2026년 11월 30일~12월 확인), 파이업 베이직 1강 교육 영상(2026년 10월 17일 개정)'),
 dict(slug='ddbu-vs-reelfix', tag='비교',
  title='띄부띄부 vs 릴픽스, 글 일감과 영상 일감 무엇이 다를까',
  desc='띄부띄부(AI 원고 일감)와 릴픽스(AI 영상 일감)의 차이를 일감 종류, 단가, 패키지 가격, 환불 조건, 맞는 사람으로 비교했어요. 2026년 12월 기준.',
  answer='<b>띄부띄부는 글, 릴픽스는 영상 일감이에요.</b> 띄부띄부는 AI 원고 도구로 업체 홍보글을 쓰거나 검수하고(건당 4,000~35,000원), 릴픽스는 대본을 넣어 AI로 숏폼 · 가로 영상을 만들어요(영상 일감 건당 1,200~4,000원, 크리에이터 전용 6,000~30,000원). 두 서비스는 같은 회사가 운영하고 통합 패키지는 549만 원이에요(각 공식 사이트 2026년 11~12월 기준).',
  body='''
<h2>한눈에 비교</h2>
<div class="tw"><table><thead><tr><th>항목</th><th>띄부띄부</th><th>릴픽스</th></tr></thead><tbody>
<tr><td>하는 일</td><td>AI 원고 작성 · 검수</td><td>AI 영상 제작 (숏폼 9:16 · 가로 16:9)</td></tr>
<tr><td>일감 단가</td><td>일반회원 4,000~18,000원, 지정작가 8,000~35,000원</td><td>영상 1,200~4,000원(+픽 보너스), 크리에이터 전용 6,000~30,000원</td></tr>
<tr><td>패키지 가격</td><td>99만~449만 원 (루키는 용역 불가)</td><td>298만~449만 원</td></tr>
<tr><td>성장 구조</td><td>트레이닝 → 포트폴리오 → 지정작가</td><td>새싹 → 주니어 → 시니어 → 리드</td></tr>
<tr><td>일감 시작</td><td>트레이닝 · 포트폴리오 이후</td><td>트레이닝 약 2~3일 뒤</td></tr>
<tr><td>환불</td><td>포인트 지급 다음 날부터 7일, 1회 사용 시 불가</td><td>공식 사이트에 규정 미게시, 상담에서 확인</td></tr>
</tbody></table></div>
<h2>띄부띄부가 맞는 분</h2>
<ul><li>글쓰기나 맞춤법 검수에 부담이 적은 분</li><li>영상 편집보다 텍스트 작업이 편한 분</li><li>블로그를 이미 운영하거나 포트폴리오를 만들 수 있는 분</li></ul>
<h2>릴픽스가 맞는 분</h2>
<ul><li>내 SNS(릴스 · 쇼츠 · 틱톡) 영상을 꾸준히 만들고 싶은 분</li><li>촬영이나 편집 경험 없이 대본으로 영상을 만들고 싶은 분</li><li>일감 수익보다 내 채널 콘텐츠 제작이 먼저인 분 (일감은 선택)</li></ul>
<h2>둘 다 하면 달라지는 것</h2>
<p>같은 회사 서비스라 글 일감과 영상 일감을 함께 받을 수 있어요. 따로 사면 레전드프로 449만 원 + MASTER PLUS 449만 원으로 898만 원이지만, 본사 공식 통합 패키지는 549만 원이에요. 가치멘토팀 할인가가 아니라 본사 공식가예요.</p>
<h2>결정 전 확인할 것</h2>
<ul><li>일감 수와 단가는 본사 사업 상황에 따라 조정될 수 있어요</li><li>소개 수수료는 소개받은 분이 환불하면 환수돼요</li><li>수익은 보장되지 않아요</li></ul>
''',
  faq=[F['ddbu_what'], F['reelfix_what'], F['diff']],
  src='띄부띄부 공식 사이트(2026년 11월 30일 조회), 릴픽스 공식 사이트(2026년 12월 3일 확인), reel-fix.com 공개 단가(2026년 9월 22일 기준)'),
 dict(slug='how-to-choose-mentor', tag='멘토 선택',
  title='부업 멘토 고르는 법: 멘토 1명과 마케팅팀의 차이',
  desc='부업 멘토를 고를 때 확인할 체크리스트 7가지와, 개인 멘토 1명과 전문 마케팅팀 지원의 차이를 정리했어요.',
  answer='<b>부업 멘토는 "얼마 벌었는지"보다 "무엇을 함께 해 주는지"로 고르세요.</b> 수익 보장 표현을 쓰는지, 고객을 어디서 데려오는지 설명하는지, 바쁠 때 누가 답하는지, 내 홍보 자산(홈페이지 · 콘텐츠)을 남겨 주는지를 확인하면 차이가 보여요.',
  body='''
<h2>멘토 고르기 체크리스트 7가지</h2>
<ol>
<li><b>수익을 보장한다고 말하나요?</b> "누구나 월 ○○만 원", "매일 돈이 들어온다" 같은 말은 피하세요. 실제 구조는 매출과 활동량에 따라 달라져요.</li>
<li><b>고객을 어디서 데려오는지 설명하나요?</b> 지인 소개만으로는 금방 막혀요. 블로그 · SNS · 광고 · 랜딩페이지처럼 새 고객이 들어오는 길을 알려 주는지 보세요.</li>
<li><b>멘토가 바쁠 때 누가 답하나요?</b> 멘토 1명은 멘티가 늘수록 답이 늦어져요. 역할을 나눈 팀이나 단톡방 피드백 체계가 있는지 확인하세요.</li>
<li><b>본사 교육과 무엇이 다른가요?</b> 본사 교육을 그대로 반복하는지, 그 위에 무엇을 더하는지 물어보세요.</li>
<li><b>내 홍보 자산이 남나요?</b> 내 이름으로 운영할 홈페이지, 콘텐츠, 자동화 도구처럼 그만둬도 남는 것이 있는지 보세요.</li>
<li><b>비용과 환불 조건을 먼저 말해 주나요?</b> 할부 계산, 환불 기한, 소개 수수료 환수 조건을 숨기지 않고 알려 주는지 확인하세요.</li>
<li><b>수익 사례를 어떻게 보여 주나요?</b> 사례에 날짜와 "개인 결과이며 평균이 아님"이 함께 적혀 있는지 보세요.</li>
</ol>
<h2>멘토 1명 vs 전문 마케팅팀</h2>
<div class="tw"><table><thead><tr><th>항목</th><th>멘토 1명</th><th>마케팅팀 지원</th></tr></thead><tbody>
<tr><td>도움받는 범위</td><td>멘토 개인의 경험과 시간 안</td><td>퍼널 · 광고 · 콘텐츠 · 상담을 나눠서</td></tr>
<tr><td>고객 확보</td><td>지인 소개 · 무료 홍보 위주</td><td>무료 홍보 + 유료광고 · 랜딩페이지 · 자동 육성</td></tr>
<tr><td>응답</td><td>멘토 일정에 따라</td><td>팀과 단톡방에서 함께</td></tr>
<tr><td>남는 자산</td><td>각자 만들어야 함</td><td>단계별 전용 홈페이지 · 프로그램</td></tr>
</tbody></table></div>
<h2>가치멘토팀은 이렇게 해요</h2>
<p>가치멘토팀은 한 명의 멘토가 아니라 퍼널 · 랜딩, 광고 · SNS, 교육 · 상담 역할을 나눈 팀이에요. 본사 교육과 공동체 활동은 그대로 하고, 그 위에 유료광고 · 랜딩페이지 · 잠재고객 육성 같은 마케팅 실행을 더해요. 단계별로 무엇을 드리는지는 <a href="/benefit/">멘티 혜택</a>에 공개해 두었어요.</p>
''',
  faq=[F['hq'], F['mentee'], F['guarantee']],
  src='가치멘토팀 운영 기준(2026년 12월). 파이업 · 띄부띄부 · 릴픽스 각 공식 사이트 공개 정보.'),
]

GUIDE = '''
<section class="sec">
  <div class="wrap">
    <div class="rv"><div class="eyebrow">부업 가이드</div><h2 class="h2">시작 전에<br><span class="dim">먼저 읽어 보세요</span></h2>
    <p class="lead">파이업 · 띄부띄부 · 릴픽스를 고민하는 분들이 가장 많이 묻는 내용을 공식 자료 기준으로 정리했어요.</p></div>
    <div class="guide-list rv">''' + ''.join(
    f'<a href="/guide/{a["slug"]}/"><small>{a["tag"]}</small><b>{a["title"]}</b><p>{a["desc"]}</p></a>' for a in ARTICLES) + '''</div>
  </div>
</section>
'''

# ───────────────────────── 페이지 목록 ─────────────────────────
PAGES = [
 dict(path='/', title='파이업 부업 · 띄부띄부 · 릴픽스 | 가치멘토팀 – 한 명의 멘토가 아닌 전문 마케팅팀',
      desc='파이업 부업, 띄부띄부 AI 원고 부업, 릴픽스 AI 영상 부업을 한 명의 멘토가 아닌 전문 마케팅팀과 시작하세요. 시작 비용, 수익 구조, 단계별 멘티 혜택을 한눈에 정리했어요.',
      body=HOME, faq=faqs('official', 'mlm', 'cost', 'guarantee', 'mentee'), hero=None, prio='1.0'),
 dict(path='/mentor/', title='가치멘토팀 소개 – 부업 멘토 1명이 아닌 전문 마케팅팀',
      desc='가치멘토팀은 퍼널·랜딩, 광고·SNS, 교육·상담 역할을 나눈 부업 전문 마케팅팀이에요. 본사 교육 위에 유료광고, 랜딩페이지, 잠재고객 육성을 더해요.',
      hero=('가치멘토팀', '팀 소개', '가치멘토팀, 부업 멘토 1명이 아닌 전문 마케팅팀', '본사 교육과 공동체 활동은 그대로, 그 위에 광고 · 랜딩페이지 · 고객 육성 같은 마케팅 실행을 더해요.'),
      body=MENTOR, img='team.webp', img_alt='메가폰 · 깔때기 · 말풍선 · 성장 차트가 함께 모인 3D 일러스트', faq=faqs('hq', 'mentee', 'official'), prio='0.9'),
 dict(path='/benefit/', title='가치멘토팀 멘티 혜택 – 구매 단계별 베네핏 안내',
      desc='웨비나 참여부터 베이직, 스타터, 10세트, 30세트, 통합 패키지까지 가치멘토팀 멘티가 받는 단계별 혜택을 정리했어요. 블로그 자동 포스팅, 전용 홈페이지, 퍼널 복제 세팅.',
      hero=('멘티 혜택', '멘티 혜택', '가치멘토팀 멘티 혜택, 단계마다 쌓여요', '파이업 본사 혜택과 별개로, 가치멘토팀이 멘티에게 직접 드리는 혜택이에요.'),
      body=BENEFIT, img='benefit.webp', img_alt='계단 맨 위에 선물 상자가 놓인 3D 일러스트', faq=faqs('mentee', 'fee', 'guarantee'), prio='0.9'),
 dict(path='/pieup/', title='파이업 부업 총정리 – 크리에이터 세트 · 수익 구조 · 등급',
      desc='파이업 크리에이터 세트 8종(365,000원), 4가지 수익 구조, 공헌장려금 계산법, 11단계 등급, 정산과 환불까지 공식 사이트 기준으로 정리했어요. 2026년 12월 기준.',
      hero=('파이업', '파이업', '파이업 부업, 시작부터 수익 구조까지 한눈에', '크리에이터 세트 8종, 4가지 수익 구조, 공헌장려금, 11단계 등급과 시작 방법까지 정리했어요.'),
      body=PIEUP, faq=faqs('mlm', 'fee', 'basic', 'tax', 'skin', 'pieup_refund'), prio='0.9'),
 dict(path='/ddbu/', title='띄부띄부 부업 – AI 원고 일감 · 단가 · 패키지 가격',
      desc='띄부띄부 AI 원고 부업의 실제 일감 화면, AI 원고 도구, 건당 단가(4,000~35,000원), 패키지 가격(99만~449만 원), 환불 조건을 정리했어요. 2026년 11월 기준.',
      hero=('띄부띄부 · AI 원고 부업', '띄부띄부', '띄부띄부 부업, AI로 쓰는 원고 일감', '실제 일감 화면, AI 원고 도구 작업 화면, 건당 단가와 패키지 가격까지 확인하세요.'),
      body=DDBU, img='ddbu.webp', img_alt='스마트폰과 원고 문서, 펜이 있는 3D 일러스트', faq=faqs('ddbu_what', 'phone', 'mpocket', 'ddbu_refund', 'guarantee'), prio='0.9'),
 dict(path='/reelfix/', title='릴픽스 부업 – AI 영상 일감 · 편집자 단가 · 패키지 가격',
      desc='릴픽스 AI 영상 부업의 제작 흐름, 숏폼·가로 영상 예시, 편집자 등급별 단가, 패키지 가격(298만~449만 원)을 정리했어요. 2026년 12월 기준.',
      hero=('릴픽스 · AI 영상 부업', '릴픽스', '릴픽스 부업, 대본만 넣으면 영상 완성', '영상 일감 화면, 제작 예시, 편집자 등급별 단가와 패키지 가격을 확인하세요.'),
      body=REELFIX, img='reelfix.webp', img_alt='세로 영상 화면과 재생 버튼, 클래퍼보드가 있는 3D 일러스트', faq=faqs('reelfix_what', 'diff', 'reelfix_refund', 'guarantee'), prio='0.9'),
 dict(path='/bundle/', title='띄부띄부 + 릴픽스 통합 패키지 549만 원과 소개 수익',
      desc='띄부띄부 레전드프로와 릴픽스 MASTER PLUS를 함께 받는 본사 공식 통합 패키지(549만 원, 정가 898만 원)와 소개 수수료 기준, 꼭 확인할 조건을 정리했어요.',
      hero=('VIDEO + WRITING', '통합 패키지', '띄부띄부 + 릴픽스 통합 패키지 549만 원', '릴픽스 MASTER PLUS와 띄부띄부 레전드프로를 함께, 가치멘토팀 전용 홈페이지와 마케팅팀 지원까지.'),
      body=BUNDLE, faq=faqs('diff', 'ddbu_refund', 'reelfix_refund', 'guarantee'), prio='0.8'),
 dict(path='/faq/', title='파이업 · 띄부띄부 · 릴픽스 자주 묻는 질문',
      desc='파이업 다단계 여부, 가입비, 수익 보장, 세금, 제품 사용감, 띄부띄부·릴픽스 차이와 환불까지 자주 묻는 질문에 공식 자료 기준으로 답했어요.',
      hero=('자주 묻는 질문', 'FAQ', '파이업 · 띄부띄부 · 릴픽스 자주 묻는 질문', '다단계 여부, 비용, 수익, 세금, 제품 사용감, 환불까지.'),
      body='', faq=[F[k] for k in F], prio='0.8'),
 dict(path='/guide/', title='부업 가이드 – 파이업 · 띄부띄부 · 릴픽스 시작 전에 읽기',
      desc='파이업 다단계 여부, 띄부띄부와 릴픽스 차이, 부업 멘토 고르는 법 등 부업 시작 전에 알아야 할 내용을 공식 자료 기준으로 정리했어요.',
      hero=('부업 가이드', '부업 가이드', '시작 전에 먼저 읽어 보세요', '공식 자료 기준으로 정리한 부업 정보 글이에요.'),
      body=GUIDE, faq=None, prio='0.8'),
]
for a in ARTICLES:
    PAGES.append(dict(path=f'/guide/{a["slug"]}/', title=a['title'], desc=a['desc'], article=a,
                      hero=(a['tag'], a['title'], a['title'], ''), faq=a['faq'], prio='0.7',
                      parent=('/guide/', '부업 가이드')))


# ───────────────────────── 템플릿 ─────────────────────────
def nav(path):
    def cur(href):
        return ' aria-current="page"' if path == href or (href != '/' and path.startswith(href)) else ''
    links = ''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for h, t in NAV)
    mcat = '<a href="/"' + (' aria-current="page"' if path == '/' else '') + '>홈</a>' + links
    return f'''<nav class="nav" aria-label="주 메뉴"><div class="wrap">
  <a class="logo" href="/" aria-label="가치멘토팀 홈"><svg width="26" height="26" viewBox="0 0 26 26" aria-hidden="true"><circle cx="13" cy="13" r="12" fill="#3182f6"/><path d="M13 13V1a12 12 0 0 1 12 12z" fill="#fff" opacity=".9"/><path d="M7 17l4-4 3 3 5-6" stroke="#191f28" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>{BRAND}</a>
  <div class="links">{links}</div>
  {cta('navk')}
</div></nav>
<nav class="mcat" id="mcat" aria-label="카테고리">{mcat}</nav>'''


def phead(p):
    eye, crumb, h1, desc = p['hero']
    par = p.get('parent')
    crumbs = '<a href="/">가치멘토팀</a> / ' + (f'<a href="{par[0]}">{par[1]}</a> / ' if par else '') + f'<span>{crumb if not par else "글"}</span>'
    txt = (f'<div class="crumb">{crumbs}</div><div class="eyebrow">{eye}</div>'
           f'<h1>{h1}</h1>' + (f'<p>{desc}</p>' if desc else ''))
    if p.get('img'):
        return (f'<section class="phead has-img"><div class="wrap"><div>{txt}</div>'
                f'<figure class="pimg"><img src="/assets/img/{p["img"]}" width="1200" height="900" alt="{p.get("img_alt","")}" fetchpriority="high"></figure></div></section>')
    return f'<section class="phead"><div class="wrap">{txt}</div></section>'


def footer():
    return f'''<section class="cta" id="join">
  <div class="wrap rv">
    <h2 class="h2">혼자 고민하지 말고<br>팀에게 물어보세요</h2>
    <p>파이업으로 시작할지, 통합 패키지로 넓힐지 내 상황에 맞춰 함께 정해요. 카톡 채널로 바로 상담할 수 있어요.</p>
    <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap">{cta('lg')}<a class="btn ghost" href="https://pie-up.com/?ref=5KKFMDFC" target="_blank" rel="noopener">파이업 공식몰 가입 ↗</a></div>
  </div>
</section>
<footer class="ft">
  <div class="wrap">
    <div class="cols">
      <div><h4>{BRAND}</h4><p>가치멘토팀은 가치창업가들이 운영하는 부업 전문 마케팅팀입니다.</p><p>파이업 · 띄부띄부 · 릴픽스는 주식회사 제이비엠파트너스의 서비스이며, 상품 판매 · 결제 · 환불은 각 서비스가 직접 처리합니다.</p><p>가격 · 일감 · 단가는 각 공식 사이트 기준(2026년 11~12월 확인)이며 변경될 수 있습니다. 일감 · 화면 이미지는 촬영 시점 화면이며 수익을 보장하지 않습니다.</p></div>
      <div><h4>공식 사이트</h4><a href="https://pie-up.com" target="_blank" rel="noopener">파이업 pie-up.com</a><a href="https://www.띄부띄부.com" target="_blank" rel="noopener">띄부띄부 공식</a><a href="https://www.릴픽스.com" target="_blank" rel="noopener">릴픽스 공식</a></div>
      <div><h4>바로가기</h4>{''.join(f'<a href="{h}">{t}</a>' for h, t in NAV)}<a href="{KAKAO}" target="_blank" rel="noopener">카톡 상담하기</a></div>
    </div>
    <div class="disclaimer"><b>{DISCLAIMER}</b></div>
    <div class="wm" aria-hidden="true">Better Together</div>
    <p style="margin-top:20px">© 2026 {BRAND}</p>
  </div>
</footer>
<div id="kakaoFixedWrapper"><a id="kakaoFixedBtn" href="{KAKAO}" target="_blank" rel="noopener" style="text-decoration:none"><svg viewBox="0 0 24 24" fill="none" style="width:26px;height:26px" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="#191919"></circle><path d="M12 7C9.23858 7 7 8.73519 7 10.8846C7 12.2869 8.01088 13.4737 9.52022 14.0343L9.05493 15.7844C9.01673 15.9215 9.15429 16.0373 9.27918 15.9666L11.3804 14.6797C11.5774 14.7066 11.7823 14.7216 12 14.7216C14.7614 14.7216 17 12.986 17 10.8366C17 8.68718 14.7614 7 12 7Z" fill="#FEE500"></path></svg><span id="kakaoFixedBtnText">카톡 상담하기</span></a></div>'''


def jsonld(p):
    url = SITE + p['path']
    g = [
        {'@type': 'Organization', '@id': SITE + '/#org', 'name': BRAND, 'url': SITE + '/', 'logo': SITE + '/og.jpg',
         'description': '한 명의 멘토가 아닌 전문 마케팅팀. 파이업 · 띄부띄부 · 릴픽스 부업을 시작부터 고객 확보까지 함께 실행합니다. 파이업 공식 사이트가 아닙니다.',
         'parentOrganization': {'@type': 'Organization', 'name': '가치창업가들'},
         'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'url': KAKAO, 'availableLanguage': 'ko'}},
        {'@type': 'WebSite', '@id': SITE + '/#site', 'url': SITE + '/', 'name': BRAND, 'inLanguage': 'ko-KR', 'publisher': {'@id': SITE + '/#org'}},
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': p['title'], 'description': p['desc'], 'isPartOf': {'@id': SITE + '/#site'},
         'inLanguage': 'ko-KR', 'dateModified': TODAY},
    ]
    if p['path'] != '/':
        items = [('가치멘토팀', '/')]
        if p.get('parent'):
            items.append((p['parent'][1], p['parent'][0]))
        items.append((p['hero'][1] if not p.get('article') else p['title'], p['path']))
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + h} for i, (n, h) in enumerate(items)]})
    if p.get('article'):
        g.append({'@type': 'Article', 'headline': p['title'], 'description': p['desc'], 'datePublished': TODAY, 'dateModified': TODAY,
                  'author': {'@id': SITE + '/#org'}, 'publisher': {'@id': SITE + '/#org'}, 'mainEntityOfPage': url, 'image': SITE + '/og.jpg', 'inLanguage': 'ko-KR'})
    if p.get('faq'):
        g.append({'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': strip_tags(a)}} for q, a in p['faq']]})
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False)


def article_body(a):
    nxt = ''.join(f'<a href="/guide/{b["slug"]}/">{b["title"]} →</a>' for b in ARTICLES if b['slug'] != a['slug'])
    return f'''<section class="sec"><div class="wrap"><article class="article">
<div class="meta">{BRAND} · {TODAY.replace('-', '.')} 작성 · 공식 자료 기준</div>
<div class="answer">{a['answer']}</div>
{a['body']}
<div class="src"><b>출처 · 기준일</b><br>{a['src']}. 가격 · 단가 · 정책은 변경될 수 있으니 결정 전에 각 공식 사이트를 확인하세요. 이 글은 수익을 보장하지 않습니다.</div>
<div class="next"><a href="/guide/">← 부업 가이드 목록</a>{nxt}</div>
</article></div></section>'''


def render(p):
    url = SITE + p['path']
    body = phead(p) if p.get('hero') else ''
    body += article_body(p['article']) if p.get('article') else p['body']
    if p.get('faq'):
        alt = not p.get('article')
        body += faq_html(p['faq'], alt=alt) if p['path'] != '/faq/' else faq_html(p['faq'], title='전체 질문', alt=False, eyebrow='파이업 · 띄부띄부 · 릴픽스')
    if p['path'] == '/':
        body += '<div class="wrap" style="padding:0 0 60px;text-align:center"><a class="btn dk" href="/faq/">전체 질문 보기</a></div>'
    t = html.escape(p['title'] if p['path'] == '/' else f"{p['title']} | {BRAND}")
    d = html.escape(p['desc'])
    otype = 'article' if p.get('article') else 'website'
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- PIEUP-SEO:head -->
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="author" content="{BRAND}">
<meta property="og:type" content="{otype}"><meta property="og:site_name" content="{BRAND}"><meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/og.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{SITE}/og.jpg">
<link rel="alternate" type="text/plain" href="{SITE}/llms.txt" title="llms.txt">
<!-- naver-site-verification / google-site-verification 태그는 검색 등록 때 여기에 추가 -->
<script type="application/ld+json">{jsonld(p)}</script>
<!-- /PIEUP-SEO:head -->
<script>document.documentElement.classList.add('js')</script>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/pretendard@1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="/assets/base.css?v={TODAY}b">
<link rel="stylesheet" href="/assets/extra.css?v={TODAY}b">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 26 26'%3E%3Ccircle cx='13' cy='13' r='12' fill='%233182f6'/%3E%3C/svg%3E">
</head>
<body>
{nav(p['path'])}
<main>
{body}
</main>
{footer()}
<script src="/assets/site.js?v={TODAY}b" defer></script>
</body>
</html>
'''


def build():
    for p in PAGES:
        d = os.path.join(ROOT, p['path'].strip('/'))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, 'index.html'), 'w', encoding='utf-8') as fp:
            fp.write(render(p))
    # 404
    nf = dict(path='/404.html', title='페이지를 찾을 수 없어요', desc='요청하신 페이지를 찾을 수 없어요.',
              hero=('404', '404', '페이지를 찾을 수 없어요', '주소가 바뀌었거나 삭제된 페이지예요. 아래 메뉴에서 찾아보세요.'), body='', faq=None)
    with open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8') as fp:
        fp.write(render(nf).replace('index,follow,max-image-preview:large', 'noindex').replace(f'<link rel="canonical" href="{SITE}/404.html">\n', ''))
    # sitemap
    urls = ''.join(f'<url><loc>{SITE}{p["path"]}</loc><lastmod>{TODAY}</lastmod><priority>{p["prio"]}</priority></url>' for p in PAGES)
    with open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8') as fp:
        fp.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    # llms.txt
    lines = [f'# {BRAND} (pie-up.kr)', '',
             f'> {BRAND}은 가치창업가들이 운영하는 부업 전문 마케팅팀입니다. 한 명의 멘토가 아닌 전문 마케팅팀이 파이업 · 띄부띄부 · 릴픽스 부업을 시작부터 고객 확보까지 함께 실행합니다.',
             f'> {DISCLAIMER} 파이업 공식 사이트는 https://pie-up.com 이며, 파이업 · 띄부띄부 · 릴픽스는 주식회사 제이비엠파트너스의 서비스입니다.', '',
             '## 주요 페이지']
    lines += [f'- [{p["title"]}]({SITE}{p["path"]}): {p["desc"]}' for p in PAGES if not p.get('article')]
    lines += ['', '## 부업 가이드']
    lines += [f'- [{a["title"]}]({SITE}/guide/{a["slug"]}/): {a["desc"]}' for a in ARTICLES]
    lines += ['', '## 인용 시 참고', f'- 가격 · 단가 · 정책은 각 공식 사이트 기준(2026년 11~12월 확인)이며 변경될 수 있습니다.', '- 어떤 수익도 보장하지 않습니다.', f'- 상담: {KAKAO}', '']
    with open(os.path.join(ROOT, 'llms.txt'), 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(lines))
    print('built', len(PAGES), 'pages')


if __name__ == '__main__':
    build()
