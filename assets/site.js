/* pie-up.kr 공통 스크립트 */
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 상단 메뉴: 스크롤 시 구분선, 모바일 메뉴 열고 닫기
  var gnb = document.querySelector('.gnb');
  var onScroll = function () { if (gnb) gnb.classList.toggle('scrolled', scrollY > 8); };
  addEventListener('scroll', onScroll, { passive: true }); onScroll();
  var burger = document.querySelector('.burger');
  var setNav = function (open) { document.body.classList.toggle('nav-open', open); if (burger) burger.setAttribute('aria-expanded', open); };
  if (burger) burger.addEventListener('click', function () { setNav(!document.body.classList.contains('nav-open')); });
  document.querySelectorAll('.drawer a').forEach(function (a) { a.addEventListener('click', function () { setNav(false); }); });
  addEventListener('keydown', function (e) { if (e.key === 'Escape') setNav(false); });
  addEventListener('resize', function () { if (innerWidth > 1020) setNav(false); });

  // 스크롤 등장
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } });
  }, { threshold: .12 });
  document.querySelectorAll('.rv').forEach(function (el) { io.observe(el); });

  // 영상: 보일 때만 재생
  var vo = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target; if (reduce) { v.pause(); return; }
      if (e.isIntersecting) { var p = v.play(); if (p) p.catch(function () {}); } else v.pause();
    });
  }, { threshold: .2 });
  document.querySelectorAll('video').forEach(function (v) { v.muted = true; vo.observe(v); });

  // 시작 비용 계산 (홈)
  var tiers = document.getElementById('tiers');
  if (tiers) {
    var f = function (n) { return n.toLocaleString('ko-KR'); };
    var set = function (b) {
      var p = +b.dataset.p;
      document.getElementById('cMonth').textContent = f(Math.round(p / 12));
      document.getElementById('cTotal').textContent = f(p) + '원';
      document.getElementById('cDay').textContent = f(Math.round(p / 365 / 100) * 100) + '원';
      document.getElementById('cInc').textContent = b.dataset.i;
      tiers.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
    };
    tiers.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { set(b); }); });
  }

  // 멘티 혜택 고르기
  var bt = document.getElementById('btiers');
  if (bt) {
    var B = [
      ['인스타그램 카드뉴스 자동 발행기'],
      ['블로그 자동 포스팅 프로그램'],
      ['스타터 등급용 내 홈페이지'],
      ['내 멘토 소개용 홈페이지', '쇼츠 영상 생성 프로그램'],
      ['마케팅 퍼널 복제 세팅', '자동 메시지 시스템 + 1년 발송 비용 지원']
    ];
    var V = { 2: 1, 3: 3, 4: 10 }, NAME = ['웨비나 참여', '베이직', '스타터', '10세트', '30세트'];
    var list = document.getElementById('bList'), cnt = document.getElementById('bCount'), nm = document.getElementById('bName');
    var setB = function (b) {
      var k = +b.dataset.b, items = [];
      B[k].forEach(function (x) { items.push([x, 1]); });
      if (k >= 3) items.push(['가치멘토팀 AI 프로그램 12개월 이용', k === 3]);
      if (V[k]) items.push(['건강검진 할인권 ' + V[k] + '장', 1]);
      for (var i = k - 1; i >= 0; i--) B[i].forEach(function (x) { items.push([x, 0]); });
      list.innerHTML = items.map(function (x) { return '<li' + (x[1] ? '' : ' class="prev"') + '>' + x[0] + '</li>'; }).join('');
      cnt.textContent = items.length; nm.textContent = NAME[k];
      bt.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
    };
    bt.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { setB(b); }); });
    setB(bt.querySelector('.on'));
  }

  // 모바일 하단 상담 버튼: 다른 상담 버튼이 보이면 숨김
  var fx = document.querySelector('.fixcta');
  if (fx) {
    var vis = new Set();
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.isIntersecting ? vis.add(e.target) : vis.delete(e.target); });
      fx.classList.toggle('hide', vis.size > 0);
    });
    document.querySelectorAll('.hero .btns,.cine .btns,.band,.ft').forEach(function (el) { io2.observe(el); });
  }
})();
/* 대문 영상: 준비되면 서서히 보이기 */
document.querySelectorAll('.cine-v').forEach(function (v) {
  var on = function () { v.classList.add('ready'); };
  if (v.readyState >= 2) on(); else v.addEventListener('loadeddata', on);
  var p = v.play(); if (p) p.catch(function () {});
});
