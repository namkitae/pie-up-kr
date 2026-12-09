/* pie-up.kr 공통 스크립트 */
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 스크롤 등장 효과
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } });
  }, { threshold: .08 });
  document.querySelectorAll('.rv').forEach(function (el) { io.observe(el); });

  // 영상: 화면에 보일 때만 재생
  var vo = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var v = e.target;
      if (reduce) { v.pause(); return; }
      if (e.isIntersecting) { var p = v.play(); if (p) p.catch(function () {}); } else v.pause();
    });
  }, { threshold: .15 });
  document.querySelectorAll('video').forEach(function (v) { v.muted = true; vo.observe(v); });

  // 시작 비용 계산기 (홈)
  var tiers = document.getElementById('tiers');
  if (tiers) {
    var f = function (n) { return n.toLocaleString('ko-KR'); };
    var set = function (b) {
      var p = +b.dataset.p;
      document.getElementById('cMonth').textContent = f(Math.round(p / 12));
      document.getElementById('cTotal').textContent = f(p) + '원';
      document.getElementById('cDay').textContent = f(Math.round(p / 365 / 100) * 100) + '원';
      document.getElementById('cName').textContent = b.dataset.n;
      document.getElementById('cInc').textContent = b.dataset.i;
      tiers.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
    };
    tiers.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { set(b); }); });
  }

  // 릴픽스 제작 단계 하이라이트
  var st = [].slice.call(document.querySelectorAll('#steps>div')), k = 0;
  if (st.length && !reduce) setInterval(function () { k = (k + 1) % st.length; st.forEach(function (d, j) { d.classList.toggle('on', j === k); }); }, 2200);

  // 모바일 카테고리 바: 현재 페이지가 보이게
  var m = document.getElementById('mcat'), on = m && m.querySelector('[aria-current="page"]');
  if (on) m.scrollLeft = on.offsetLeft - 20;

  // 하단 고정 신청 버튼: 다른 신청 버튼이 보이면 숨김
  var w = document.getElementById('kakaoFixedWrapper');
  if (w) {
    var vis = new Set();
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.isIntersecting ? vis.add(e.target) : vis.delete(e.target); });
      w.classList.toggle('hidden', vis.size > 0);
    });
    document.querySelectorAll('.hero2 .cta-row,.help,#join,.ft').forEach(function (el) { io2.observe(el); });
  }
})();

/* 스크롤에 따라 문장이 켜지는 효과 (팀 소개) */
(function () {
  var ps = document.querySelectorAll('.sw');
  if (!ps.length) return;
  ps.forEach(function (p) {
    var parts = p.innerHTML.split(/(<em>.*?<\/em>)/);
    p.innerHTML = parts.map(function (t) {
      var a = t.indexOf('<em>') === 0; t = t.replace(/<\/?em>/g, '');
      return t.split(/(\s+)/).map(function (w) { return w.trim() ? '<span' + (a ? ' class="a"' : '') + '>' + w + '</span>' : w; }).join('');
    }).join('');
  });
  var on = function () {
    ps.forEach(function (p) {
      var r = p.getBoundingClientRect(), vh = innerHeight;
      var t = Math.min(1, Math.max(0, (vh * .85 - r.top) / (r.height + vh * .35)));
      var sp = p.querySelectorAll('span'), n = Math.round(t * sp.length);
      sp.forEach(function (x, i) { x.classList.toggle('lit', i < n); });
    });
  };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) { ps.forEach(function (p) { p.querySelectorAll('span').forEach(function (x) { x.classList.add('lit'); }); }); return; }
  addEventListener('scroll', on, { passive: true }); on();
})();

/* 멘티 혜택 고르기 */
(function () {
  var t = document.getElementById('btiers'); if (!t) return;
  var B = [
    ['인스타그램 카드뉴스 자동 발행기'],
    ['블로그 자동 포스팅 프로그램'],
    ['스타터 등급용 내 홈페이지'],
    ['내 멘토 소개용 홈페이지', '쇼츠 영상 생성 프로그램'],
    ['마케팅 퍼널 복제 세팅 (카톡 메시지 · 랜딩페이지)', '자동 메시지 시스템 + 1년 발송 비용 지원']
  ];
  var list = document.getElementById('bList'), cnt = document.getElementById('bCount');
  var set = function (b) {
    var k = +b.dataset.b, items = [];
    var V = { 2: 1, 3: 3, 4: 10 };
    if (k >= 3) items.push(['가치멘토팀 AI 프로그램 12개월 이용', k === 3]);
    if (V[k]) items.push(['건강검진 할인권 ' + V[k] + '장', true]);
    for (var i = k; i >= 0; i--) B[i].forEach(function (x) { items.push([x, i === k]); });
    list.innerHTML = items.map(function (x) { return '<li' + (x[1] ? ' class="new"' : '') + '>' + x[0] + '</li>'; }).join('');
    cnt.textContent = items.length;
    t.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); });
  };
  t.querySelectorAll('button').forEach(function (b) { b.addEventListener('click', function () { set(b); }); });
  set(t.querySelector('.on'));
})();
