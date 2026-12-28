# 한봄체 원고 읽기

한봄체는 한봄고등학교 가로 조합의 글자 형태에서 출발한 제목용 서체 시안이다. 자체 원고 형식으로 기록했으므로 .glyphs 확장자는 여기서 일반 텍스트를 뜻한다. Glyphs 앱 프로젝트 파일로 열지 않는다.

* a·b·c.glyphs에는 음절마다 선택한 부품과 네 변의 위치가 있다. 원점은 왼쪽 위, 한 변은 100이다. 예를 들어 `ㄱ07105488`이면 (7, 10)과 (54, 88)이 대각 꼭짓점이다. 종성이 없는 ‘가’에 지정한 실제 값이다.
* masters.ink는 공용 윤곽을 직접 적은 원고다. 괄호의 두 수는 가로와 세로에서 한 획의 두께로 나눈 최소 길이다. M, L, Q, C, Z는 SVG의 절대 경로 명령이다. 숫자는 각 방향의 백분율로 읽는다. a, m, z는 각각 시작점·중심·끝점이며 그 뒤의 수는 획 굵기 단위의 거리다. 예를 들어 z-1은 오른쪽 또는 아래 모서리보다 한 획 안쪽을 뜻한다. @는 하위 윤곽과 그 사각형이다.
* logotype.map은 학교 이름 여섯 글자에 우선 적용한다. 요소 번호와 선분 명령 구간을 직접 골라 원본 경로를 참조한다. 이 부분은 첨부 SVG가 변경되면 재검토가 필요하다.
* alternates.txt에는 별도로 그린 획을 쓸 글자를 적었다. 예를 들어 `앓 2 ㅀ30`은 ‘앓’의 세 번째 자리에 놓인 ㅀ에서 ㅎ의 지름을 30으로 그린 모양을 고른다는 뜻이다. 첫 자리는 0이다.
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

검사에서 44자의 두 원, 421자의 ㅣ, 가로모음 위아래에 같은 자음이 있는 32자, ㅎ 아래에 ㅗ·ㅛ·ㅜ·ㅠ와 받침이 들어간 56자를 실제 글꼴에서 잰다. [측정 방법과 예](../docs/glyph-review.md)도 함께 읽을 수 있다.

## 교정표를 다시 조판하려면

[교정표 PDF](../public/Hanbom-Proof.pdf)는 이미 만든 두 글꼴을 같은 크기로 보여 준다. 다음 명령으로 0.100과 0.200을 비교하는 12쪽짜리 문서를 `.work/Hanbom-Proof.pdf`에 저장한다. 예전 글꼴은 Git의 `f4a7bca` 커밋에서 읽는다. 이력이 없는 복제본에서는 `--old-font` 뒤에 0.100 TTF의 경로를 지정한다.

```sh
python -m pip install reportlab==4.4.9
python type/specimen.py
```
