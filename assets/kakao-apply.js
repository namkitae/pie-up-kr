/* ═══════════════════════════════════════════════════════════
  가치부업 신청 모듈 (카카오싱크) — pie-up.kr 공용 (2026-12-28 새 모듈 설정 반영)
  카톡 버튼 → 카카오 인증 → 신청 데이터 전송(구글시트 + 리드젠) → 같은 창에서 완료 페이지로 이동
  · 이 사이트의 카카오톡 채널 채팅 링크(pf.kakao.com/_ysTeX/chat) 버튼 전부에 적용
  · 버튼 모양은 사이트 원래 디자인 그대로, 동작만 이 모듈이 처리
  · 랜딩명(landing_name) = 이 페이지의 도메인. 페이지에서 window.KK_LANDING 을 정하면 그 값을 씀(예: pie-up.kr/modu)
  · 사용자 제공 새 모듈(2026-12-28)과 다른 점: 카카오 SDK 1.x 사용(2.x에는 Kakao.Auth.login 이 없음),
    휴대폰 throughTalk:false, 설정 오류 시 채널 채팅으로 연결, ?kkdebug=1 점검 모드.
    완료 페이지가 지정돼 있어 원본의 상담유형 팝업 · 완료 팝업은 쓰이지 않으므로 넣지 않음.
  · 카카오 디벨로퍼스 > JavaScript SDK 도메인에 이 도메인 등록 필수
═══════════════════════════════════════════════════════════ */
(function() {
    if (window.__kakaoApplyLoaded) return; window.__kakaoApplyLoaded = true;

    // ===== 신청 설정 (사용자 제공 모듈 2026-12-28 값) =====
    const GOOGLE_SHEET_URL = 'https://script.google.com/macros/s/AKfycbzTD1LrIrudq3Ur6SIHVqnRr21JfbW4u8C1Dib3HILIfBI_qGy5n0DzNubXkSkPOHmwGQ/exec';
    const USE_GOOGLE_SHEET = true;
    // ★ 랜딩명 = 해당 도메인 (한글 도메인은 한글로 표기)
    const HOST_NAMES = { 'xn--5h5bv4an8u.com': '파이업.com', 'www.xn--5h5bv4an8u.com': '파이업.com', 'team.xn--5h5bv4an8u.com': 'team.파이업.com' };
    const UTM_SOURCE = window.KK_LANDING || HOST_NAMES[location.hostname] || location.hostname.replace(/^www\./, '');
    const RESULT_URL = 'https://open.kakao.com/o/gIwUSsZi';     // 리드젠 result_url 로 전송 (원본 주석: 임시 단톡 → 가치부업 단톡으로 교체 예정)
    const COMPLETE_PAGE_URL = 'https://leadgeny.kr/lpo.php?seq=4d7a6b7a4d545578';   // 로그인 직후 이동할 완료 페이지 (카톡ID만 kid 로 붙임)

    // ===== 리드젠 저장소 설정 =====
    const LEADGEN_CONFIGS = [
      { enabled: true, seq: '4e7a6b334e7a4d3d', isMain: true },    // 부업F0_유입통합
      { enabled: true, seq: '4e7a6b344e7a593d', isMain: false },   // 부업G1_가망고객
      { enabled: false, seq: '', isMain: false },                  // 예비1
      { enabled: false, seq: '', isMain: false }                   // 예비2
    ];

    // ===== 아래는 수정하지 마세요 =====
    const APP_KEY = '5deac49d52b2a0a134a3f6b60eedf97a';
    const BTN_SELECTOR = 'a[href*="pf.kakao.com/_ysTeX/chat"]';   // 이 사이트의 카톡 버튼 전부

    let isProcessing = false;
    let sdkReady = false;
    let lastHref = '';   // 방금 누른 버튼의 원래 주소(채널 채팅)

    // ---- 점검 모드: 주소 끝에 ?kkdebug=1 을 붙여 열면, 버튼을 눌렀을 때 무슨 일이 일어났는지 화면 아래에 적어 준다 ----
    const DEBUG = /[?&]kkdebug=1/.test(location.search);
    function dbg(msg){
        if (!DEBUG) return;
        let box = document.getElementById('kk-debug');
        if (!box) {
            box = document.createElement('div'); box.id = 'kk-debug';
            box.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:2147483647;background:#111;color:#fff;font:14px/1.5 monospace;padding:10px 14px;max-height:45vh;overflow:auto;white-space:pre-wrap;word-break:break-all';
            (document.body || document.documentElement).appendChild(box);
        }
        box.textContent += new Date().toTimeString().slice(0,8) + ' ' + msg + '\n';
    }
    dbg('[점검 모드] ' + location.host + ' · ' + navigator.userAgent);

    if (!window.Kakao) {
        const sc = document.createElement('script');
        // 이 모듈은 Kakao.Auth.login(팝업 로그인)을 쓰는데, SDK 2.x에는 그 기능이 없어 1.x를 불러온다
        sc.src = 'https://developers.kakao.com/sdk/js/kakao.min.js';
        sc.onload = () => { Kakao.init(APP_KEY); sdkReady = true; dbg('카카오 SDK 준비됨 (버전 ' + Kakao.VERSION + ', 로그인 기능 ' + typeof (Kakao.Auth && Kakao.Auth.login) + ')'); };
        sc.onerror = () => { console.error('카카오 SDK 로드 실패'); dbg('카카오 SDK를 불러오지 못함 (차단 또는 네트워크) → 버튼은 채널 채팅으로 연결됨'); };
        document.head.appendChild(sc);
    } else {
        if (!Kakao.isInitialized()) Kakao.init(APP_KEY);
        sdkReady = true;
        dbg('페이지에 이미 있던 카카오 SDK 사용 (버전 ' + Kakao.VERSION + ', 로그인 기능 ' + typeof (Kakao.Auth && Kakao.Auth.login) + ')');
    }

    // ---- 버튼 글자 찾기 (사이트마다 버튼 구조가 달라서) ----
    function labelNode(a){
        const el = a.querySelector('.kakao-btn-text, #kakaoFixedBtnText');
        if (el) return el;
        const spans = a.querySelectorAll('span');
        for (let i = spans.length - 1; i >= 0; i--) { if (!spans[i].children.length && spans[i].textContent.trim()) return spans[i]; }
        for (let i = a.childNodes.length - 1; i >= 0; i--) { const n = a.childNodes[i]; if (n.nodeType === 3 && n.nodeValue.trim()) return n; }
        return null;
    }
    function setLabels(text){
        document.querySelectorAll(BTN_SELECTOR).forEach(a => {
            const n = labelNode(a); if (!n) return;
            if (a.__kkOrig === undefined) a.__kkOrig = n.textContent;
            n.textContent = text === null ? a.__kkOrig : text;
        });
    }
    function disableButtons(){
        document.documentElement.classList.add('kk-busy'); setLabels('신청중...');
    }
    function restoreButtons(){
        document.documentElement.classList.remove('kk-busy'); setLabels(null);
    }
    const st = document.createElement('style');
    st.textContent = 'html.kk-busy ' + BTN_SELECTOR + '{pointer-events:none;opacity:.6}';
    document.head.appendChild(st);

    function saveToGoogleSheet(u, consultType){
        if(!USE_GOOGLE_SHEET) return;
        try{
            const params = new URLSearchParams({
                nm: u.name||'', hp: u.phone||'', email: u.email||'',
                gender: u.gender||'', birth: u.birthyear||'',   // 성별, 태어난해 (연령대는 시트에서 계산)
                kakao_id: String(u.id||''),
                landing_name: UTM_SOURCE||'',                   // 랜딩명 = 도메인
                landing_link: location.href,                    // 랜딩링크
                device: navigator.userAgent||''                 // 유입기기
            }).toString();
            const url = GOOGLE_SHEET_URL + '?' + params;
            // keepalive: 완료페이지로 바로 이동해도 전송이 끊기지 않게 함
            try { fetch(url, { mode:'no-cors', keepalive:true }).catch(() => { new Image().src = url; }); }
            catch(_) { new Image().src = url; }
        }catch(e){ console.error('구글 시트 오류:',e); }
    }
    function sendToLeadgen(u, consultType){
        LEADGEN_CONFIGS.filter(c => c.enabled && c.seq).forEach((cfg, i) => {
            const fd = new FormData();
            fd.append('seq', cfg.seq);
            fd.append('nm', u.name);
            fd.append('hp', u.phone);
            fd.append('em', u.email);
            fd.append('v_birth', String(u.id));
            fd.append('etc', consultType||'');
            fd.append('result_url', RESULT_URL);
            fetch('https://leadgeny.kr/check/', { method:'POST', body:fd, keepalive:true })   // 페이지 이동 중에도 전송 유지
              .catch(e => console.error('리드젠 오류 (그룹 '+(i+1)+'):', e));
        });
    }
    async function handleKakaoLogin(){
        if (isProcessing) return;
        isProcessing = true; disableButtons();
        try {
            await Kakao.Auth.login({
                scope: 'name,phone_number,account_email,gender,birthyear',
                // 휴대폰에서 SDK 1.x는 기본으로 카카오톡 앱을 직접 띄우는 옛 방식(intent)을 쓰는데, 이 경로에서 신청이 이어지지 않아
                // PC와 같은 카카오 로그인 창(웹)으로 통일한다. 로그인 창 안에서 '카카오톡으로 로그인'은 그대로 쓸 수 있다.
                throughTalk: false,
                success: processAfterLogin,
                fail: (err) => {
                    console.error('로그인 실패:',err); isProcessing=false; restoreButtons();
                    dbg('카카오 로그인 실패: ' + JSON.stringify(err));
                    if (DEBUG) return;   // 점검 모드에서는 채널 채팅으로 넘기지 않고 화면에 이유만 표시
                    // 카카오 개발자센터에 이 도메인이 등록돼 있지 않으면(KOE009 등 설정 오류) 버튼이 먹통이 되지 않게 채널 채팅으로 연결
                    if (err && (err.error === 'misconfigured' || /^KOE0/.test(err.error_code||'')) && lastHref) window.location.assign(lastHref);
                }
            });
        } catch(e){
            dbg('로그인 호출 중 오류: ' + (e && e.message));
            if (Kakao.Auth.getAccessToken()) processAfterLogin();
            else { isProcessing=false; restoreButtons(); }
        }
    }
    async function processAfterLogin(){
        try {
            dbg('카카오 로그인 성공 → 신청 정보 전송 후 완료 페이지로 이동');
            const r = await Kakao.API.request({ url:'/v2/user/me' });
            const u = {
                id: r.id,
                name: r.kakao_account?.name || '',
                phone: r.kakao_account?.phone_number || '',
                email: r.kakao_account?.email || '',
                gender: r.kakao_account?.gender || '',
                birthyear: r.kakao_account?.birthyear || ''
            };
            if (u.phone.startsWith('+82 ')) u.phone = '0' + u.phone.substring(4);
            // 상담 유형은 비워 두고 기존 저장소에 신청 정보를 전송합니다.
            saveToGoogleSheet(u, '');
            sendToLeadgen(u, '');

            // 완료 페이지로 이동 (카톡ID만 붙임 — 이름 · 전화번호는 주소에 넣지 않음)
            setLabels('이동중...');
            const sep = COMPLETE_PAGE_URL.includes('?') ? '&' : '?';
            setTimeout(() => { window.location.href = COMPLETE_PAGE_URL + sep + 'kid=' + encodeURIComponent(String(u.id)); }, 700);
        } catch(e){
            console.error('처리 오류:',e);
            dbg('로그인 뒤 처리 오류: ' + (e && (e.message || JSON.stringify(e))));
            isProcessing = false; restoreButtons();
        }
    }

    // 카톡 버튼 클릭 → 신청 처리 (나중에 추가되는 버튼에도 적용되도록 문서 전체에서 받음)
    document.addEventListener('click', function(e){
        const a = e.target && e.target.closest && e.target.closest(BTN_SELECTOR);
        if (!a) return;
        if (!sdkReady || !window.Kakao || !Kakao.Auth || typeof Kakao.Auth.login !== 'function') {
            // SDK를 못 불러왔으면 원래대로 채널 채팅 열기
            if (DEBUG) { e.preventDefault(); dbg('버튼 누름 → 카카오 SDK가 준비되지 않아 채널 채팅으로 연결되는 상태 (sdkReady=' + sdkReady + ', Kakao=' + typeof window.Kakao + ')'); }
            return;
        }
        dbg('버튼 누름 → 카카오 로그인 창 여는 중');
        e.preventDefault();
        lastHref = a.href;
        handleKakaoLogin();
    }, true);
    // 완료페이지에서 뒤로가기로 돌아왔을 때 버튼이 '이동중...'으로 잠겨 있지 않게 복구
    window.addEventListener('pageshow', e => { if (e.persisted) { isProcessing = false; restoreButtons(); } });
})();
