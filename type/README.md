# 한봄체 0.700 원고

‘한봄고등학교’는 [가로형 로고](../public/logos/hanbom-fulllogo.svg)의 여섯 글자를 살렸다. [logotype.map](logotype.map)에 각 글자의 중심과 원본에서 읽을 구간을 적었다. 나머지 2,344자는 한 글자씩 [펜 원고](pen/)에 썼다. 글자를 나누어 놓는 규칙이나 공통 자모 파일은 쓰지 않는다.

| 원고 | 첫 글자와 끝 글자 | 원본에서 읽은 글자 | 새로 그린 글자 수 |
| --- | --- | --- | ---: |
| [a.pen](pen/a.pen) | 가–딸 | 고·교·등 | 561 |
| [b.pen](pen/b.pen) | 땀–샤 | 봄 | 563 |
| [d.pen](pen/d.pen) | 샥–짓 | | 564 |
| [c.pen](pen/c.pen) | 징–힝 | 한·학 | 656 |

각 줄의 첫 글자가 그 줄의 이름이다. 이어서 획을 시작하고 꺾고 끝내는 점을 적었다. 예컨대 [가](pen/a.pen#L1)의 첫 점은 (10, 17)이고 [각](pen/a.pen#L2)은 (8, 14)에서 시작한다. 두 글자에서 ㄱ을 고칠 때는 두 줄에서 해당 좌표를 고친다. [점과 곡선 읽는 법](pen/README.md)을 참고하면 된다.

[글자별 SVG 묶음](../public/Hanbom-Glyphs.zip)에는 획의 굵기까지 반영한 최종 윤곽이 들어 있다. 편집기에서 한 글자를 바로 열려면 해당 글자 이름으로 검색한다. 예를 들어 첫 파일은 `0001-가-UAC00.svg`다. SVG는 출력 파일이므로 서체에 반영할 수정은 펜 원고에서 한다.

## 글꼴을 다시 만들려면

저장소 루트에서 Python 3.12와 zip을 사용한다.

```sh
python -m pip install -r type/requirements.txt
python type/check.py
python type/compile.py
python type/terminals.py --guides
python type/export_svg.py
(cd public && zip -X Hanbom-Identity.zip logos/*.svg fonts/HanbomDisplay.* characters.txt)
python type/verify.py
python type/terminals.py
python tests/assets.py
```

[ink.py](ink.py)는 펜 끝을 평평하게 두고 지정한 굵기만큼 선을 넓힌다. [compile.py](compile.py)는 겹친 면을 합치고 1,000단위 글꼴에 맞춰 좌표와 곡선을 변환한다. 빠진 글자가 있으면 검사를 중단한다. [verify.py](verify.py)와 [terminals.py](terminals.py)는 검사할 때 글자의 유니코드 값을 초성·중성·종성으로 나눠서 막힌 공간, 빠진 원, 각 획의 끝면을 확인한다. 이 검사는 원고를 바꾸지 않는다.

[TTF](../public/fonts/HanbomDisplay.ttf)와 [WOFF2](../public/fonts/HanbomDisplay.woff2)는 KS X 1001 한글 2,350자와 공백을 담고 있다. 낱자, 다른 한글 음절, 숫자와 영문 등은 다른 글꼴로 표시된다. 제목용 시안이며 학교의 공식 서체로 지정된 바 없다.

## 원본과 비교하려면

[교정표 PDF](../public/Hanbom-Proof.pdf)의 1쪽은 교명 여섯 글자와 비슷한 글자, 2쪽은 두 버전의 차이, 3~27쪽은 원본 교명과 전체 글자다. 다음 명령은 이전 글꼴을 Git의 `905bbc3`에서 읽는다. 이력이 없는 복제본에서는 `--old-font` 뒤에 0.600 TTF 경로를 붙이면 된다.

```sh
python -m pip install reportlab==4.4.9
python type/specimen.py --out public/Hanbom-Proof.pdf
python type/specimen.py --large --out public/Hanbom-Proof-Large.pdf
python type/specimen.py --changes --out public/Hanbom-Changes.pdf
```

교정표를 다시 만들고 나서 아래 검사를 실행하면 본문 250줄에서 좌우 글꼴과 크기, 기준선, 문자 순서가 맞는지 확인할 수 있다.

```sh
python -m pip install PyMuPDF==1.26.6
python tests/proof.py
python tests/proof.py --large
python tests/changes.py
```

[확대 교정표](../public/Hanbom-Proof-Large.pdf)는 470쪽이다. 한 쪽에 다섯 줄씩 교명 원본 여섯 글자와 비교할 한 글자를 114pt로 조판한다. 두 번째 검사는 2,350줄의 순서, 기준선, 크기, 유니코드와 47개 책갈피를 확인한다.

0.400에서는 원을 펜으로 그리는 과정에서만 임시로 해상도를 네 배 높였다. 원고에 적힌 위치와 지름은 그대로 쓴다. 완성한 글꼴에서 원 안쪽을 둘러가며 반지름을 재고, 짝을 이루는 획의 폭과 높이도 비교한다. [실제 교정 내용](../docs/review-0400.md)을 보면 원고를 편집한 글자와 변환 차이만 있는 글자를 구별할 수 있다.

서로 떨어진 바깥 윤곽의 간격은 아래와 같이 재현할 수 있다. 100칸 기준 2칸 미만인 글자와 측정값을 출력한다. 접합부나 안쪽 공간은 별도로 확인한다.

```sh
python -m pip install numpy scipy
python type/spacing.py
mkdir -p .work
git show fe8a778:public/fonts/HanbomDisplay.ttf > .work/HanbomDisplay-0300.ttf
python type/spacing.py .work/HanbomDisplay-0300.ttf
```

## 0.500의 획 끝 검사

[terminals.py](terminals.py)는 완성한 글자에서 ㅅ·ㅈ·ㅊ 계열의 두 획이 갈라지는 점, 좌우 대칭, 펜 굵기, 끝점의 높이와 방향을 확인한다. TTF에서 같은 윤곽을 따라가며 실제로 수직인 직선이 그 자리에 남았는지도 확인한다. ㅈ·ㅊ에서는 가로획 양쪽과 비교한다. ㅆ·ㅉ에서는 네 발의 높이도 비교한다.

`--guides`를 붙이면 검사를 통과한 다음 [guides.json](../public/guides.json)에 측정값을 기록한다. 일반 실행은 기존 파일과 대조만 한다. 글자 하나에 한 쌍 이상이 들어간다. 순서대로 왼쪽 x, 오른쪽 x, 두 발의 바닥 y, 끝면의 길이다. 가로획이 있으면 위쪽 y가 하나 더 붙는다. 웹과 PDF에서는 이 값을 읽어 비교선을 그린다. 글꼴 제작에는 이 파일이 필요하지 않다.

`차`의 값은 `[[70,590,850,120,200]]`이다. 왼쪽 위를 원점으로 하고 한 변을 1,000으로 봤을 때 가로획은 y=200에서 시작한다. 두 발의 끝면은 x=70과 590에 있고 각각 y=730부터 850까지 이어진다. [원고의 100칸 표기와 수정 전후 비교](../docs/glyph-review.md#review-0500)도 참고할 수 있다.

## 0.600의 쌍자음과 커닝

아래의 `check_forks.py` 명령은 0.600을 배포한 [905bbc3](https://github.com/hslcrb/hanbom-identities/tree/905bbc3)에서 실행한다. 현재 판의 비교 명령은 아래 0.700 절에 있다.

[원고의 F 표기](pen/README.md#획-양쪽을-따로-그릴-때)를 사용한 면은 548개다. 두 획의 안팎을 직접 그렸다. ㅉ 위의 가로획은 기존 펜 선을 쓴다. [check_forks.py](check_forks.py)는 0.500 TTF에서 같은 네 끝면을 찾고 두 판의 안쪽 꼭짓점 높이를 비교한다.

```sh
python type/check_forks.py --rows
python -m pip install uharfbuzz==0.57.0
python type/check_kerning.py
```

첫 명령의 출력 순서는 글자, 이전 높이, 새 높이, 두 판에서 같은 발끝의 높이다. ‘썼’처럼 쌍자음이 위아래 모두 있으면 두 줄이 나온다. 이전판 TTF를 가지고 있다면 이 명령도 `--old-font` 옵션을 지원한다. [312자 비교표](../docs/changes-0600.pdf)의 원고 대조 검사에는 Git의 이전판 이력이 필요하다.

[kerning.py](kerning.py)는 완성한 윤곽의 양옆 여백을 읽어서 OpenType GPOS에 글자쌍 간격을 기록한다. `kern`을 끄면 한 글자의 기본 폭은 1,000이고 공백은 330이다. `check_kerning.py`는 TTF와 WOFF2의 간격 정보가 일치하는지 확인하고 HarfBuzz로 한글의 모든 두 글자 조합을 조판한다. [개발기](../docs/devlog.md#kern-0600)에 한봄고등학교의 간격과 교정한 낱말을 정리했다.

## 0.700의 2,350자 대조

[글자별 검토표](../docs/review-0700/)에는 원본, 유지, 수정 가운데 하나와 살펴본 부분을 기록했다. 현재 TTF를 만든 다음 저장소 루트에서 다음을 실행한다.

```sh
python type/check_review.py
python type/check_review.py --rows
python -m pip install uharfbuzz==0.57.0
python type/check_kerning.py
```

첫 명령은 0.600과 비교해 각 글자의 원고, TTF의 실제 점과 곡선, 검토표의 상태가 일치하는지 확인한다. 원본 SVG와 교명 여섯 글자는 바뀌지 않아야 한다. ㅆ과 ㅉ에서는 획 끝의 위치와 안쪽의 갈림도 비교한다. 보고서에서 받침이 바뀐 글자 수는 받침을 그린 선만 비교해 센다. 두 번째 명령은 자세한 수치를 보여 준다.

Git 이력이 없는 경우 [0.600 소스](https://github.com/hslcrb/hanbom-identities/archive/905bbc36bd8e072fea46e9fa3f0b0630d07900fa.zip)를 풀고 그 루트를 `--old-root` 뒤에 지정한다. 비교 PDF의 제작과 `tests/changes.py`는 이전 폴더의 `public/fonts/HanbomDisplay.ttf`를 `--old-font`로 받는다. 0.700의 [수정 전후 142쪽](../public/Hanbom-Changes.pdf)은 한 줄에 교명 여섯 글자, 0.600, 0.700을 순서대로 실었다. 이 문서에 들어간 두 판의 모든 한글 윤곽을 원래 TTF와 비교한다.
