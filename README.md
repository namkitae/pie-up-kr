# pie-up.kr

가치멘토팀 홈페이지 (파이업 · 띄부띄부 · 릴픽스 부업 안내). 본 사이트는 파이업 공식 사이트가 아닙니다.

- 페이지 내용 수정: `tools/build.py` 를 고친 뒤 `python3 tools/build.py` 실행 → 각 경로의 `index.html`, `sitemap.xml`, `llms.txt` 가 다시 만들어집니다.
- 공통 스타일: `assets/base.css`, `assets/extra.css` · 스크립트: `assets/site.js`
- 상담 버튼: 카카오톡 채널 채팅 https://pf.kakao.com/_ysTeX/chat (`tools/build.py` 의 `KAKAO`)
- 배포: main 브랜치 push → GitHub Pages (CNAME: pie-up.kr)
