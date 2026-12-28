# 한봄체 원고 읽기

한봄체는 한봄고등학교 가로 조합의 글자 형태에서 출발한 제목용 서체 시안이다. 자체 원고 형식으로 기록했으므로 .glyphs 확장자는 여기서 일반 텍스트를 뜻한다. Glyphs 앱 프로젝트 파일로 열지 않는다.

* a·b·c.glyphs에는 음절마다 선택한 부품과 네 변의 위치가 있다. 원점은 왼쪽 위, 한 변은 100이다. 예를 들어 `ㄱ07105488`이면 (7, 10)과 (54, 88)이 대각 꼭짓점이다. 종성이 없는 ‘가’에 지정한 실제 값이다.
* masters.ink는 공용 윤곽을 직접 적은 원고다. 괄호의 두 수는 가로와 세로에서 한 획의 두께로 나눈 최소 길이다. M, L, Q, C, Z는 SVG의 절대 경로 명령이다. 숫자는 각 방향의 백분율로 읽는다. a, m, z는 각각 시작점·중심·끝점이며 그 뒤의 수는 획 굵기 단위의 거리다. 예를 들어 z-1은 오른쪽 또는 아래 모서리보다 한 획 안쪽을 뜻한다. @는 하위 윤곽과 그 사각형이다.
* logotype.map은 학교 이름 여섯 글자에 우선 적용한다. 요소 번호와 선분 명령 구간을 직접 골라 원본 경로를 참조한다. 이 부분은 첨부 SVG가 변경되면 재검토가 필요하다.
* check.py는 표준 명부와 원고를 비교한다. compile.py는 명부에서 글자를 만들지 않는다. 적힌 좌표를 읽어 공통 윤곽을 배치하고 겹침 제거, 곡선 변환 및 폰트 저장을 수행한다. 임의의 자모나 누락된 음절을 채우는 기능은 없다.

저장소 루트에서 Python 3.12 환경으로 실행한다.

```sh
python -m pip install -r type/requirements.txt
python type/check.py
python type/compile.py
```

설치용 [TTF](../public/fonts/HanbomDisplay.ttf)와 웹용 [WOFF2](../public/fonts/HanbomDisplay.woff2)는 같은 원고를 사용한다. 지원 범위는 KS X 1001 완성형 한글 2,350자와 공백이다. 영문, 기호, 낱자, 나머지 현대 한글 음절은 다른 폰트와 조합한다. 인쇄나 학교 명의의 자료에 쓰기 전에는 사용 권한과 승인을 별도로 확인해야 한다.

기존 원고의 교정이 끝나면 다음 순서로 다운로드 패키지를 교체하고 파일을 대조한다.

```sh
(cd public && zip -X Hanbom-Identity.zip logos/*.svg fonts/HanbomDisplay.* characters.txt)
python type/verify.py
```
