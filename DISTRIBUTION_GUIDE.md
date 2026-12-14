# 무료판 관리

## 배포

GitHub Pages는 main의 루트를 사용합니다. 저장소에는 공개 가능한 자료만 커밋합니다. 학교 홈페이지에 직접 올릴 때는 index.html과 ebook_final.pdf 두 파일을 같은 폴더에 두세요. 외부 네트워크 없이도 전자책과 연습 도구가 작동합니다. 원문 링크에는 인터넷 연결이 필요합니다.

기존 Python 호스팅은 Python 3.11 이상에서 `python server.py`로 실행합니다. 기본 포트는 5000이며 PORT 환경 변수로 바꿀 수 있습니다. 웹 문서와 표지, PDF만 제공합니다. /view, /download, /widget 경로도 지원합니다.

## 수정과 검증

1. [원고 목록](ebook_manuscript.md)을 참고해 guide 아래의 원본을 편집합니다.
2. `python guide/build.py`로 HTML을 다시 만듭니다.
3. PDF 재생성 시 한글 글꼴이 있는 환경에서 Node.js와 Playwright를 준비합니다. `npm install --no-save --package-lock=false playwright`, `npx playwright install chromium` 후 `node guide/render.cjs`를 실행합니다. 설치된 Chrome은 CHROME_PATH 환경 변수로 지정할 수 있습니다. 표지와 두 PDF를 갱신하고 화면 크기, 진단, 계산, 기록, 복사 동작을 검사합니다.
4. `python -m unittest -v`로 문서 구성과 HTTP 경로를 검사합니다. PDF의 표지, 쪽수, 글꼴, 도표, 목차를 확인하고 원본과 결과물을 함께 반영합니다.
5. 병합 뒤 [공개 화면](https://parkain707.github.io/middle-school-ebook/)과 [PDF](https://parkain707.github.io/middle-school-ebook/ebook_final.pdf)를 확인합니다.
