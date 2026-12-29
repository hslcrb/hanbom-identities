# 한봄고등학교 아이덴티티

[웹사이트](https://info.hanbom.bi.rhee.life/) · [로고와 한봄체 다운로드](https://info.hanbom.bi.rhee.life/Hanbom-Identity.zip?v=0.700) · [한봄체 교정표 PDF](https://info.hanbom.bi.rhee.life/Hanbom-Proof.pdf?v=0.700) · [개발기](docs/devlog.md)

![Blender에서 자수로 만든 한봄고등학교 방패형 교표](public/images/shield.webp)

한봄고등학교의 세 가지 로고와 상징색, 교명의 글자에서 출발한 한봄체를 살펴보는 비공식 디자인 아카이브다. 원본 SVG가 가진 형태와 색상을 기준으로 삼았다. 서체, 배경 전환 예시와 블렌더 장면은 이 프로젝트에서 만든 시안이다. 학교의 공식 사용 지침과 권리는 별도로 확인해야 한다.

| 자료 | 바로가기 |
| --- | --- |
| 로고 원본 | [가로형](public/logos/hanbom-fulllogo.svg) · [방패형](public/logos/hanbom-emblem.svg) · [원형](public/logos/habbom-kremblem.svg) |
| 한봄체 0.700 | [설치용 TTF](public/fonts/HanbomDisplay.ttf) · [웹용 WOFF2](public/fonts/HanbomDisplay.woff2) · [2,350자 명부](public/characters.txt) |
| 글꼴 제작 | [글자별 펜 원고](type/pen/) · [개별 SVG 2,350개](public/Hanbom-Glyphs.zip) · [글꼴 만들기](type/) · [교정 전후](docs/glyph-review.md) |
| Blender 4.3.2 | [자수](art/shield.blend) · [종이 압인](art/seal.blend) · [천 표지](art/book.blend) · [렌더링 명령](art/) |
| 본문용 서체 | [Pretendard Variable 1.3.9](https://github.com/orioncactus/pretendard/tree/v1.3.9) · [SIL OFL 1.1](public/fonts/Pretendard-LICENSE.txt) |

## 글자 비교

**한봄체 0.700**은 한글 2,350자를 한 글자씩 교명 여섯 글자 옆에 놓고 살펴본 판이다. ‘값’의 ㅄ부터 ‘쌍’의 ㅆ, ‘흙’의 ㄺ까지 850자를 고쳤다. 1,494자는 기존 모양을 유지했다. ‘한봄고등학교’ 여섯 글자는 원본 그대로다. [글자별 기록](docs/review-0700/)에는 그대로 둔 글자도 실었다.

[‘쌍’과 교명 나란히 보기](https://info.hanbom.bi.rhee.life/proof.html#쌍/전체) · [‘썼’의 두 ㅆ](https://info.hanbom.bi.rhee.life/proof.html#썼/전체) · [‘값’의 겹받침](https://info.hanbom.bi.rhee.life/proof.html#값/전체)

![0.700으로 교명과 시장 쌍수 씨빌워를 나란히 쓴 화면](docs/market-0700.png)

| 보고 싶은 내용 | 자료 |
| --- | --- |
| 850자에서 바뀐 곳 | [142쪽 비교표](public/Hanbom-Changes.pdf)에서 ‘쌍’은 64쪽, ‘씨’는 69쪽, ‘없’은 74쪽, ‘흙’은 141쪽 |
| 전체 글자를 크게 보기 | [470쪽 교정표](public/Hanbom-Proof-Large.pdf)의 한 줄에 원본 교명과 한 글자를 114pt로 배치 |
| 인쇄용 전체 목록 | [27쪽 교정표](public/Hanbom-Proof.pdf) 1쪽은 원본과 닮은 글자, 2쪽은 전후 예시, 3~27쪽은 전체 글자 |
| 실제로 고친 곳과 이유 | [개발기 24절부터](docs/devlog.md#pen-0700) · [획과 원의 치수](docs/glyph-review.md#review-0700) |

웹에서 ‘전체’를 누르면 교명 여섯 글자가 한 줄에 나온다. ‘확대’를 누르고 원본을 좌우로 넘겨도 비교 중인 글자는 옆에 남는다. [직접 입력](https://info.hanbom.bi.rhee.life/#type)에서 ‘원본 교명과 비교’를 켜면 두 문구가 같은 크기로 보인다. 한봄체에 없는 글자는 입력창 아래에 표시한다.

![0.600과 0.700의 쌍자음과 겹받침 비교](docs/compare-0700.png)

### 앞선 교정

0.600에서는 [312자](docs/review-0600.md)를 고치고 글꼴에 커닝을 넣었다. [0.600에서 바뀐 312자](docs/changes-0600.pdf)와 [커닝 비교](docs/devlog.md#kern-0600)를 남겼다.

0.500은 ㅅ·ㅈ·ㅊ과 쌍자음, 겹받침이 들어간 [856자](docs/review-0500.md)의 획 끝을 손봤다. [차](https://info.hanbom.bi.rhee.life/proof.html#차/한)에서 ‘획 끝선’을 켜면 가로획과 두 발이 같은 세로선에 닿는다. [썼](https://info.hanbom.bi.rhee.life/proof.html#썼/등)에서는 위아래 ㅆ을 함께 볼 수 있다.

![0.400과 0.500의 30자 비교](docs/compare-0500.png)

0.400에서 펜 원고 1,113자를 수정했다. 원을 글꼴로 바꾸는 정밀도를 높여 134자의 윤곽도 달라졌다. [글자별 교정 내역](docs/review-0400.md)에서 유지한 글자까지 확인할 수 있다.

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
