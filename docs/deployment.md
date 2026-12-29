# Cloudflare Pages 배포 기록

## 연결한 항목

| 설정 | 값 |
| --- | --- |
| 프로젝트 | hanbom-identities |
| 소스 | GitHub · hslcrb/hanbom-identities |
| 운영 브랜치 | main |
| 자동 배포 | 운영 브랜치 푸시마다 실행 |
| 미리보기 브랜치 | 사용 안 함 |
| 시작 디렉터리 | 저장소 루트 |
| 빌드 명령 | `python3 tests/assets.py && node --check public/main.js` |
| 출력 디렉터리 | `public` |
| Pages 기본 주소 | [hanbom-identities.pages.dev](https://hanbom-identities.pages.dev/) |
| 사용자 지정 주소 | [info.hanbom.bi.rhee.life](https://info.hanbom.bi.rhee.life/) |
| DNS | CNAME → hanbom-identities.pages.dev · 프록시 사용 |

Cloudflare에 이미 연결된 GitHub 계정을 사용했다. Git 저장소에 배포 토큰을 저장할 필요가 없다. 빌드 단계에서 Blender나 폰트 편집기를 실행하지 않는다. 배포가 빨라지고 검수한 결과물을 그대로 전송할 수 있다. 원고나 장면을 바꾼 경우 최종 파일도 관련 명령으로 갱신해서 함께 커밋한다.

## 처음 배포할 때 실제로 확인한 일

1. 프로젝트 이름과 요청 호스트에서 기존 프로젝트, DNS 레코드, Workers 사용자 지정 도메인이 겹치지 않는지 조회했다. 사용 중인 항목이 없어 새 프로젝트를 만들었다.
2. GitHub 소스와 main을 등록하고 초기 배포 목록이 비어 있음을 확인했다. [b3bf627](https://github.com/hslcrb/hanbom-identities/commit/b3bf627)로 첫 배포를 요청했다. Pages에서 사용자 지정 도메인을 먼저 등록하고 프록시를 통하는 CNAME을 더했다.
3. 첫 배포 ID는 `10825603-3af5-4977-812c-5d97165ec852`다. Pages가 2026년 12월 28일 12시 54분 30초 UTC에 성공을 반환했다. 처음에는 기본 주소만 열렸고 사용자 지정 도메인은 소유 확인 직후에도 HTTP 검증 대기 상태였다. 이후 도메인·소유 확인·HTTP 검증 세 값이 모두 active가 되었다.
4. 작업 컴퓨터에서 공개 사이트로 직접 보낸 curl 요청은 네트워크 프록시가 CONNECT 단계에서 403으로 차단했다. 이 결과는 웹사이트가 돌려준 상태 코드로 볼 수 없다. Cloudflare Browser Rendering에서 두 주소를 별도로 열어 제목과 표시 문구, 파일 링크를 확인했다. 실제 사용자 지정 주소에서 아래 열 개 파일을 다시 요청했다.

| 파일 | HTTP | 바이트 |
| --- | ---: | ---: |
| HanbomDisplay.ttf | 200 | 384,812 |
| HanbomDisplay.woff2 | 200 | 75,644 |
| hanbom-fulllogo.svg | 200 | 17,996 |
| hanbom-emblem.svg | 200 | 7,422 |
| habbom-kremblem.svg | 200 | 14,228 |
| Hanbom-Identity.zip | 200 | 206,661 |
| shield.webp | 200 | 366,970 |
| book.webp | 200 | 266,810 |
| seal.webp | 200 | 553,984 |
| characters.txt | 200 | 7,050 |

## 문제가 있을 때

- 배포가 시작되지 않으면 Pages의 Git 연결, 운영 브랜치와 자동 배포 옵션을 확인한다. 이 설정은 Cloudflare에 저장돼 있다. 저장소만 복제할 경우 새 프로젝트에 다시 연결한다.
- 검사가 실패하면 Pages 빌드 로그의 상대 경로를 찾고 해당 커밋에서 기본 검사 명령을 실행한다. 파일이 낡았다면 원고와 개별 파일, ZIP을 대조한다.
- 기본 주소가 동작하고 사용자 지정 주소만 실패하면 CNAME 대상, 인증서 검증 상태, 해당 호스트에 적용되는 규칙을 확인한다.
- 긴급히 원복할 때는 Pages에서 직전 성공 배포로 되돌릴 수 있다. 이후 원인을 바로잡는 커밋을 main에 반영해 다음 푸시와 운영 상태를 다시 맞춘다.

## GitHub 푸시가 일으킨 후속 배포

최초 배포를 마친 후 [17437dc](https://github.com/hslcrb/hanbom-identities/commit/17437dc)를 푸시했다. 별도 배포 명령 없이 Pages에 배포 `8f1b9332-c741-433c-98ce-7072cf718466`이 생겼고, 배포를 시작한 이벤트는 `github:push`였다. 12시 59분 31초 UTC에 성공을 확인했다. 운영 배포를 가리키는 값도 이 ID와 일치했다. 따라서 첫 배포와 깃 푸시 자동 배포를 구분해서 검증했다.

## 한봄체 0.200을 올리고 다시 받은 파일

[75e7d6d](https://github.com/hslcrb/hanbom-identities/commit/75e7d6d)를 올리자 GitHub 푸시로 배포가 시작됐다. 운영 배포 ID는 `75191b52-6aa9-40d8-9e03-4918c883ea2d`였고, 2026년 12월 28일 13시 18분 31초 UTC에 성공했다.

첫 조회에서 새 웹 페이지에는 0.200이 표시됐지만 버전이 없는 글꼴 주소에서는 0.100 파일이 왔다. 글꼴 응답의 캐시 수명이 하루여서 같은 주소로 교체할 때 이전 파일이 남을 수 있다. 새 페이지와 스타일에서는 두 글꼴에 `?v=0.200`을 붙였다. 사용자 지정 호스트의 기존 TTF와 WOFF2 주소 두 개도 Cloudflare에서 캐시를 비우고 다시 확인했다. 이미 브라우저 안에 저장된 옛 파일을 쓰는 외부 페이지는 캐시 수명이 끝날 때까지 이전판을 표시할 수 있다.

| 파일 | 0.200 배포 뒤 확인한 크기 |
| --- | ---: |
| HanbomDisplay.ttf | 386,300 B |
| HanbomDisplay.woff2 | 72,772 B |
| Hanbom-Identity.zip | 202,886 B |
| Hanbom-Proof.pdf | 201,184 B |
| style.css | 15,638 B |
| main.js | 6,927 B |

Cloudflare Browser Rendering을 통해 HTTPS로 16개 주소를 요청했다. 첫 배포 표에 있는 열 개, 교정표, 버전을 붙인 TTF·WOFF2·ZIP·CSS·JS였다. 각각 HTTP 200을 확인하고 받은 파일의 바이트 수와 Adler-32 값을 작업본과 대조했다. 같은 호스트에서 홈페이지의 서체 버전과 자료 다운로드 창 일곱 항목의 주소도 확인했다.

## 0.300과 27쪽 교정표

[713aefe](https://github.com/hslcrb/hanbom-identities/commit/713aefe)를 푸시한 뒤 Pages의 운영 배포 `01105152-ff79-456f-ac12-fe82ddaa229d`가 2026년 12월 28일 14시 05분 10초 UTC에 성공했다. 시작 이벤트는 `github:push`였다. [1b471c9](https://github.com/hslcrb/hanbom-identities/commit/1b471c9)에서 캐시 설정과 검사를 갱신했다. 두 번째 배포 `bf65efc5-97b9-4fc7-ab20-214205ef37bd`도 14시 08분 09초 UTC에 성공했다.

배포 직후 새 HTML에 ‘원본 교명과 비교’가 보였지만 실행된 자바스크립트에 0.200이 표시됐다. 버전 없는 TTF 주소에서도 이전판 386,300바이트가 도착했다. 글꼴과 ZIP, 교정표, CSS와 JS 주소의 캐시를 비웠다. TTF는 다른 출처에서 보낸 요청까지 구분해 해당 URL의 캐시를 다시 지운 뒤 새 크기가 확인됐다. 사이트에서 연결하는 글꼴·교정표·ZIP·CSS·JS 주소에는 모두 `?v=0.300`이 있다.

| 파일 | 운영 응답 바이트 |
| --- | ---: |
| HanbomDisplay.ttf | 393,264 |
| HanbomDisplay.woff2 | 70,612 |
| Hanbom-Identity.zip | 206,973 |
| Hanbom-Glyphs.zip | 1,011,815 |
| Hanbom-Proof.pdf | 237,695 |
| style.css | 16,755 |
| main.js | 7,182 |

사용자 지정 호스트에서 HTML의 비교 항목, 예시 다섯 개, 한봄체 0.300 표시와 다운로드 여덟 개를 확인했다. Cloudflare Browser Rendering에서 버전이 붙은 주소와 없는 주소, 로고 원본 세 개, 블렌더 렌더 세 개, 글자 명부까지 20개 주소에 다시 요청했다. 모두 HTTP 200이었다. 파일 크기와 Adler-32 값이 작업본과 일치했다.

[응답 헤더 설정](../public/_headers)은 한봄체에 `max-age=0, must-revalidate`를 지정했다. 사용자 지정 호스트의 실제 응답은 두 글꼴 모두 `public, max-age=14400, must-revalidate`였다. 이 값은 네 시간에 해당하므로 다음 판을 올릴 때도 다운로드 주소와 웹폰트 주소의 버전을 함께 바꿔야 한다. 브라우저에 이미 저장된 예전 URL에는 그때의 캐시 기간이 남을 수 있다.

## 한봄체 0.400과 확대 비교 화면

GitHub의 [d369726](https://github.com/hslcrb/hanbom-identities/commit/d369726)을 푸시하자 Pages가 운영 배포 `d105fae4-4e1c-4c29-aca6-4f01a81bd460`을 시작했다. 2026년 12월 28일 15시 00분 10초 UTC에 배포에 성공했다. 사용자 지정 도메인 `info.hanbom.bi.rhee.life`은 활성 상태였다.

첫 접속 때 다운로드 창에 새 확대 교정표가 있었지만 미리보기에는 0.300이 표시됐다. 해당 호스트에서 변경한 글꼴 두 개, ZIP 두 개, PDF 두 개, CSS와 JS만 골라 기본 주소와 `?v=0.400` 주소의 캐시를 지웠다. 다시 접속해서 한봄체 0.400 표시와 다운로드 9개를 확인했다. [함과 한](https://info.hanbom.bi.rhee.life/proof.html#함/한)으로 접속했을 때 비교 글자는 ‘함’, 원본은 ‘한’, 순번은 2,214, 유니코드는 U+D568이었다.

운영 주소에서 파일을 내려받아 작업본과 크기, Adler-32 값을 대조했다. 두 주소 모두 아래와 같았다. 새 비교 화면의 HTML, CSS, JS도 각각 작업본과 일치했다.

| 파일 | 바이트 | Adler-32 (10진수) |
| --- | ---: | ---: |
| HanbomDisplay.ttf | 404,128 | 882447574 |
| HanbomDisplay.woff2 | 71,736 | 3101645518 |
| Hanbom-Identity.zip | 211,156 | 749849988 |
| Hanbom-Glyphs.zip | 1,032,334 | 3464883091 |
| Hanbom-Proof.pdf | 255,847 | 3981298734 |
| Hanbom-Proof-Large.pdf | 757,055 | 3604972046 |
| main.js | 7,182 | 2088065476 |
| style.css | 16,848 | 3581254666 |

<a id="deploy-0500"></a>
## 한봄체 0.500과 획 끝선

[95d29bb](https://github.com/hslcrb/hanbom-identities/commit/95d29bb)를 main에 푸시한 뒤 Cloudflare Pages에서 GitHub 자동 배포를 확인했다. 배포 번호는 `aeffed21-93d5-4922-bf61-034514e6ad7e`다. Cloudflare가 기록한 완료 시각은 2026년 12월 29일 03시 55분 28초 UTC다. 도메인 `info.hanbom.bi.rhee.life`의 상태는 `active`였다.

기본 주소에서 바뀐 항목만 캐시를 비웠다. 운영 도메인을 Cloudflare Browser Rendering으로 열었을 때 ‘한봄체 0.500 · 한글 2,350자 지원’, 입력 예시 7개, 내려받기 9개가 표시됐다. [차와 한](https://info.hanbom.bi.rhee.life/proof.html#차/한)에는 원본 ‘한’, 비교 글자 ‘차’, 순번 1,779, 점선 한 쌍이 표시됐다.

첫 화면과 글자 비교 화면은 각각 한 번, 아래 나머지 11개는 기본 주소와 `?v=0.500` 주소로 각각 확인했다. 24개 모두 HTTP 200으로 응답했고 바이트 수와 Adler-32 값이 저장소의 파일과 일치했다.

| 파일 | 바이트 | Adler-32 (10진수) |
| --- | ---: | ---: |
| index.html | 13,240 | 2185485306 |
| proof.html | 4,266 | 578178434 |
| fonts/HanbomDisplay.ttf | 418,164 | 442809996 |
| fonts/HanbomDisplay.woff2 | 72,912 | 3036137375 |
| Hanbom-Identity.zip | 213,154 | 2783724651 |
| Hanbom-Glyphs.zip | 1,051,103 | 4192493207 |
| Hanbom-Proof.pdf | 257,348 | 1145445927 |
| Hanbom-Proof-Large.pdf | 759,029 | 2095079430 |
| main.js | 7,182 | 2192333253 |
| style.css | 16,848 | 378510347 |
| proof.js | 5,399 | 2769367513 |
| proof.css | 4,709 | 3836516006 |
| guides.json | 29,339 | 3951143762 |

<a id="release-0600"></a>

## 한봄체 0.600과 ‘커닝 적용’

GitHub의 [1b06972](https://github.com/hslcrb/hanbom-identities/commit/1b06972) 푸시로 글꼴과 웹 화면이 배포됐다. Cloudflare Pages의 배포 ID는 `9faa8d1d-721f-4580-9e1f-6ffebc2ec112`다. 이어서 [571cde2](https://github.com/hslcrb/hanbom-identities/commit/571cde2)에서 [바뀐 312자 비교표](changes-0600.pdf)와 첫 화면의 링크가 배포됐다. 배포 ID는 `6900dc29-c447-4434-84fd-45dabf68d470`다. 두 배포 모두 GitHub 푸시가 시작했고 운영 도메인은 활성 상태였다.

[웹 미리보기](https://info.hanbom.bi.rhee.life/#type)의 ‘시·씨 비교’, ‘글자 사이’, ‘커닝 적용’과 다운로드 창의 9개 링크를 운영 도메인에서 확인했다. [‘씨’와 ‘한’ 대조](https://info.hanbom.bi.rhee.life/proof.html#씨/한)는 1,346번째 글자를 열었다. 초성 ㅆ의 기준선 두 쌍과 선택 예시 20개가 표시됐다.

파일별로 기본 주소의 캐시를 비운 뒤 운영 도메인에서 다시 받았다. HTML 두 파일은 기본 주소로, 나머지 12개는 기본 주소와 `?v=0.600`으로 받았다. 26개 응답이 모두 HTTP 200이었다. 파일 길이와 Adler-32 값이 로컬과 같았다. 이 비교는 예전 파일이 캐시에 남았는지 확인하기 위한 것이다.

| 파일 | 바이트 | Adler-32 (10진수) |
| --- | ---: | ---: |
| index.html | 13,711 | 1478662021 |
| proof.html | 4,844 | 2796954609 |
| fonts/HanbomDisplay.ttf | 461,592 | 1043361718 |
| fonts/HanbomDisplay.woff2 | 87,108 | 1751135658 |
| Hanbom-Identity.zip | 245,764 | 3989251166 |
| Hanbom-Glyphs.zip | 1,074,046 | 1835659386 |
| Hanbom-Proof.pdf | 262,223 | 1042589345 |
| Hanbom-Proof-Large.pdf | 762,039 | 1431765653 |
| main.js | 7,494 | 2678242509 |
| style.css | 17,098 | 3940219365 |
| proof.js | 5,399 | 2789945818 |
| proof.css | 5,287 | 3721815599 |
| guides.json | 29,339 | 3951143762 |
| Hanbom-Changes.pdf | 176,740 | 536753757 |

<a id="release-0700"></a>

## 0.700과 교명 전체 비교

* [596783a](https://github.com/hslcrb/hanbom-identities/commit/596783a)에서 TTF, WOFF2, 개별 SVG 2,350개, 내려받기 묶음, 교정표 3종과 원본 여섯 글자를 함께 보는 화면을 배포했다. Pages 배포 ID는 `cc999cf9-3311-4a49-aaac-89ff79a6fcbb`다.
* [0dcdb39](https://github.com/hslcrb/hanbom-identities/commit/0dcdb39)에서 직접 입력한 짧은 문구가 원본 옆에서 두 줄로 갈라지던 문제를 고쳤다. Pages 배포 ID는 `f536d871-45e9-4b6c-9310-f12dc9f16de0`다. 두 배포 모두 GitHub 푸시에서 시작해 성공했고 운영 도메인은 활성 상태였다.
* [한봄체 미리보기](https://info.hanbom.bi.rhee.life/#type)에 0.700과 2,350자 지원 문구가 뜨고 내려받기 창에 142쪽, 27쪽, 470쪽 PDF가 표시됐다. [값](https://info.hanbom.bi.rhee.life/proof.html#값/전체)은 10번째 글자로 열렸고 선택할 예시가 28개였다. [썼](https://info.hanbom.bi.rhee.life/proof.html#썼/전체)은 1,294번째 글자였으며 원본 여섯 칸과 위아래 ㅆ의 끝선 네 쌍이 표시됐다.

운영 주소의 해당 파일만 캐시를 비웠다. HTML 2개, 아래 나머지 12개의 기본 주소와 `?v=0.700` 주소까지 총 26개 응답이 HTTP 200이었다. 모두 로컬 파일과 길이 및 Adler-32 값이 일치했다. 같은 이름의 다운로드 파일은 다음 판에서 바뀔 수 있다. 당시 파일은 [0dcdb39의 public 폴더](https://github.com/hslcrb/hanbom-identities/tree/0dcdb39/public)에서 찾을 수 있다.

| 파일 | 바이트 | Adler-32 (10진수) |
| --- | ---: | ---: |
| index.html | 13,935 | 3070948615 |
| proof.html | 5,724 | 2994959641 |
| fonts/HanbomDisplay.ttf | 460,500 | 2790051305 |
| fonts/HanbomDisplay.woff2 | 96,132 | 2622292345 |
| Hanbom-Identity.zip | 264,186 | 2848916772 |
| Hanbom-Glyphs.zip | 1,073,989 | 2408974576 |
| Hanbom-Proof.pdf | 272,226 | 745591737 |
| Hanbom-Proof-Large.pdf | 771,184 | 3975287372 |
| main.js | 7,542 | 3107048162 |
| style.css | 17,234 | 2660641755 |
| proof.js | 7,866 | 92095133 |
| proof.css | 7,018 | 229301313 |
| guides.json | 29,363 | 2708385896 |
| Hanbom-Changes.pdf | 438,899 | 107314375 |
