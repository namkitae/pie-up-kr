/* pie-up.kr 공통 스크립트 */
(function () {
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // 상단 메뉴: 모바일은 아래로 스크롤하면 숨고 위로 올리면 다시 보임 (데스크톱은 항상 고정)
  var gnb = document.querySelector('.gnb'), body = document.body, lastY = scrollY;
  var onScroll = function () {
    var y = scrollY;
    if (gnb) {
      var hide = innerWidth <= 960 && y > 160 && y > lastY && !body.classList.contains('nav-open');
      if (Math.abs(y - lastY) > 4 || y < 160) gnb.classList.toggle('up', hide);
    }
    lastY = y;
  };
  addEventListener('scroll', onScroll, { passive: true });

  // 메가메뉴 (데스크톱)
  var menu = document.querySelector('.menu'), mega = document.getElementById('mega'), mt;
  var setMega = function (open) { clearTimeout(mt); if (open) body.classList.add('mega-open'); else mt = setTimeout(function () { body.classList.remove('mega-open'); }, 120); };
  if (menu && mega) {
    [menu, mega].forEach(function (el) { el.addEventListener('mouseenter', function () { if (innerWidth > 960) setMega(true); }); el.addEventListener('mouseleave', function () { setMega(false); }); });
    menu.addEventListener('focusin', function () { if (innerWidth > 960) setMega(true); });
    mega.addEventListener('focusout', function (e) { if (!mega.contains(e.relatedTarget) && !menu.contains(e.relatedTarget)) setMega(false); });
  }

  // 모바일 드로어
  var burger = document.querySelector('.burger');
  var setNav = function (open) { body.classList.toggle('nav-open', open); if (burger) burger.setAttribute('aria-expanded', open); if (open) { var x = document.querySelector('.dr-x'); if (x) x.focus(); } };
  if (burger) burger.addEventListener('click', function () { setNav(!body.classList.contains('nav-open')); });
  var drx = document.querySelector('.dr-x'); if (drx) drx.addEventListener('click', function () { setNav(false); if (burger) burger.focus(); });
  var scrim = document.querySelector('.scrim'); if (scrim) scrim.addEventListener('click', function () { setNav(false); body.classList.remove('mega-open'); });
  document.querySelectorAll('.drawer a').forEach(function (a) { a.addEventListener('click', function () { setNav(false); }); });
  addEventListener('resize', function () { if (innerWidth > 960) setNav(false); });

  // 부업 가이드 검색 (인기 검색어 → 실시간 추천 + 글 카드 미리보기)
  var sr = document.getElementById('search'), sq = document.getElementById('sq');
  var idxEl = document.getElementById('gidx'), IDX = [];
  try { IDX = JSON.parse(idxEl ? idxEl.textContent : '[]'); } catch (e) {}
  var esc = function (t) { return t.replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var openS = function () { if (!sr) return; sr.hidden = false; body.style.overflow = 'hidden'; setTimeout(function () { sq.focus(); }, 30); };
  var closeS = function () { if (!sr || sr.hidden) return; sr.hidden = true; body.style.overflow = ''; var b = document.querySelector('.sbtn'); if (b) b.focus(); };
  var runS = function () {
    var q = sq.value.trim().toLowerCase(), pop = sr.querySelector('.s-pop'), res = sr.querySelector('.s-res'), none = sr.querySelector('.s-none');
    if (!q) { pop.hidden = false; res.hidden = true; none.hidden = true; return; }
    var words = q.split(/\s+/);
    var hit = IDX.filter(function (a) { var t = (a.t + ' ' + a.g + ' ' + a.d).toLowerCase(); return words.every(function (w) { return t.indexOf(w) > -1; }); });
    pop.hidden = true; res.hidden = !hit.length; none.hidden = !!hit.length;
    var re = new RegExp('(' + words.map(function (w) { return w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join('|') + ')', 'gi');
    document.getElementById('ssug').innerHTML = hit.slice(0, 4).map(function (a) { return '<li><a href="/guide/' + a.s + '/">' + esc(a.t).replace(re, '<mark>$1</mark>') + '</a></li>'; }).join('');
    document.getElementById('scards').innerHTML = hit.slice(0, 6).map(function (a) { return '<a href="/guide/' + a.s + '/"><span class="gimg"><img src="/assets/photo/' + a.i + '.webp" alt="" loading="lazy"></span><small>' + esc(a.g) + '</small><b>' + esc(a.t) + '</b></a>'; }).join('');
  };
  if (sr) {
    document.querySelectorAll('.sbtn').forEach(function (b) { b.addEventListener('click', openS); });
    sr.querySelector('.s-x').addEventListener('click', closeS);
    sr.addEventListener('click', function (e) { if (e.target === sr) closeS(); });
    sq.addEventListener('input', runS);
    sr.querySelectorAll('.chips button').forEach(function (c) { c.addEventListener('click', function () { sq.value = c.textContent; runS(); sq.focus(); }); });
  }
  addEventListener('keydown', function (e) { if (e.key === 'Escape') { setNav(false); closeS(); body.classList.remove('mega-open'); } });

  // 푸터: 모바일 아코디언
  document.querySelectorAll('.fc .fh').forEach(function (h) {
    h.addEventListener('click', function () { if (innerWidth > 760) return; var c = h.parentNode, o = !c.classList.contains('open'); c.classList.toggle('open', o); h.setAttribute('aria-expanded', o); });
  });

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
