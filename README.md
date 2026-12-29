# 한봄고등학교 아이덴티티

[웹사이트](https://info.hanbom.bi.rhee.life/) · [로고와 한봄체 다운로드](https://info.hanbom.bi.rhee.life/Hanbom-Identity.zip?v=0.600) · [한봄체 교정표 PDF](https://info.hanbom.bi.rhee.life/Hanbom-Proof.pdf?v=0.600) · [개발기](docs/devlog.md)

![Blender에서 자수로 만든 한봄고등학교 방패형 교표](public/images/shield.webp)

한봄고등학교의 세 가지 로고와 상징색, 교명의 글자에서 출발한 한봄체를 살펴보는 비공식 디자인 아카이브다. 원본 SVG가 가진 형태와 색상을 기준으로 삼았다. 서체, 배경 전환 예시와 블렌더 장면은 이 프로젝트에서 만든 시안이다. 학교의 공식 사용 지침과 권리는 별도로 확인해야 한다.

| 자료 | 바로가기 |
| --- | --- |
| 로고 원본 | [가로형](public/logos/hanbom-fulllogo.svg) · [방패형](public/logos/hanbom-emblem.svg) · [원형](public/logos/habbom-kremblem.svg) |
| 한봄체 0.600 | [설치용 TTF](public/fonts/HanbomDisplay.ttf) · [웹용 WOFF2](public/fonts/HanbomDisplay.woff2) · [2,350자 명부](public/characters.txt) |
| 글꼴 제작 | [글자별 펜 원고](type/pen/) · [개별 SVG 2,350개](public/Hanbom-Glyphs.zip) · [글꼴 만들기](type/) · [교정 전후](docs/glyph-review.md) |
| Blender 4.3.2 | [자수](art/shield.blend) · [종이 압인](art/seal.blend) · [천 표지](art/book.blend) · [렌더링 명령](art/) |
| 본문용 서체 | [Pretendard Variable 1.3.9](https://github.com/orioncactus/pretendard/tree/v1.3.9) · [SIL OFL 1.1](public/fonts/Pretendard-LICENSE.txt) |

## 글자 비교

0.600에서는 [312자](docs/review-0600.md)를 고치고 글꼴에 커닝을 넣었다. [미리보기](https://info.hanbom.bi.rhee.life/#type)의 ‘글자 사이’에서 ‘커닝 적용’을 끄고 켜면 ‘시장 쌍수 글씨’의 간격이 달라진다. [이전판과 나란히 놓은 비교표](public/Hanbom-Changes.pdf)에는 바뀐 312자가 모두 실려 있다. ‘쌍’은 21쪽, ‘썼’은 24쪽, ‘씨’는 32쪽, ‘찌’는 48쪽이다.

![0.500과 0.600의 쌍자음 및 커닝 대조](docs/compare-0600.png)

[한 글자씩 확대해서 보기](https://info.hanbom.bi.rhee.life/proof.html#씨/한)에서 원본 하나와 비교할 글자를 고른다. 가로세로 10칸의 격자를 켜고 같은 크기로 확대할 수 있다. [확대 교정표 470쪽](public/Hanbom-Proof-Large.pdf)에는 원본 여섯 글자와 비교할 한 글자가 매 줄 나란히 실려 있다.

0.500은 ㅅ·ㅈ·ㅊ과 쌍자음, 겹받침이 들어간 [856자](docs/review-0500.md)의 획 끝을 손봤다. [차](https://info.hanbom.bi.rhee.life/proof.html#차/한)에서 ‘획 끝선’을 켜면 가로획과 두 발이 같은 세로선에 닿는다. [썼](https://info.hanbom.bi.rhee.life/proof.html#썼/등)에서는 위아래 ㅆ을 함께 볼 수 있다.

![0.400과 0.500의 30자 비교](docs/compare-0500.png)

0.400에서 펜 원고 1,113자를 수정했다. 원을 글꼴로 바꾸는 정밀도를 높여 134자의 윤곽도 달라졌다. [글자별 교정 내역](docs/review-0400.md)에서 유지한 글자까지 확인할 수 있다.

[한봄체 미리보기](https://info.hanbom.bi.rhee.life/#type)에서 ‘두 원’을 누르면 ‘앙옹항홍황흥’이, ‘위아래 자음’을 누르면 ‘곡논룰몸붑숫’이 나온다. ‘원본 교명과 비교’를 켜면 입력한 글자와 교명 여섯 글자가 같은 크기로 나온다. 직접 입력한 문구에서 한봄체에 없는 글자는 입력창 아래에 표시한다.

[교정표](public/Hanbom-Proof.pdf) 1쪽은 원본과 닮은 글자, 2쪽은 0.500과 0.600의 쌍자음 비교와 커닝 예시, 3~27쪽은 전체 글자다. 매 줄 왼쪽에 ‘한봄고등학교’를 놓았다.

## 실행과 점검

웹 폴더가 바로 배포 단위다. 루트에서 다음을 실행하고 [로컬 웹사이트](http://127.0.0.1:3000/)를 연다.

```sh
python3 -m http.server 3000 --bind 127.0.0.1 --directory public
```

기본 검사는 Python 3과 Node.js만 필요하다.

```sh
python3 tests/assets.py && node --check public/main.js
```

글꼴 검증은 [서체 도구 설치](type/README.md)를 마친 뒤 `python3 type/verify.py`로 수행한다. 확대 비교 화면은 `python3 tests/inspection.py`로 점검한다. 메인 화면 검사는 Python Playwright와 Chromium을 설치한 뒤 `python3 tests/browser.py`로 실행한다. 이 명령은 임시 로컬 서버를 직접 시작한다. URL을 뒤에 붙이면 해당 사이트를 검사한다.

## 자동 배포

Cloudflare Pages 프로젝트 `hanbom-identities`가 GitHub의 이 저장소를 직접 구독한다. `main`에 푸시하면 기본 검사를 통과한 `public/`이 [서비스 주소](https://info.hanbom.bi.rhee.life/)로 배포된다. 빌드 명령은 위 기본 검사와 같다. [배포 운영 기록](docs/deployment.md)에서 도메인과 오류 점검 방법을 확인할 수 있다.
