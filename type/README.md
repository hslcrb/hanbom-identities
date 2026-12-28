# 한봄체 0.300 원고

‘한봄고등학교’는 [가로형 로고](../public/logos/hanbom-fulllogo.svg)의 여섯 글자를 살렸다. [logotype.map](logotype.map)에 각 글자의 중심과 원본에서 읽을 구간을 적었다. 나머지 2,344자는 한 글자씩 [펜 원고](pen/)에 썼다. 글자를 나누어 놓는 규칙이나 공통 자모 파일은 쓰지 않는다.

| 원고 | 첫 글자와 끝 글자 | 원본에서 읽은 글자 | 새로 그린 글자 수 |
| --- | --- | --- | ---: |
| [a.pen](pen/a.pen) | 가–딸 | 고·교·등 | 561 |
| [b.pen](pen/b.pen) | 땀–샤 | 봄 | 563 |
| [d.pen](pen/d.pen) | 샥–짓 | | 564 |
| [c.pen](pen/c.pen) | 징–힝 | 한·학 | 656 |

각 줄의 첫 글자가 그 줄의 이름이다. 이어서 획을 시작하고 꺾고 끝내는 점을 적었다. 예컨대 [가](pen/a.pen#L1)의 첫 점은 (9, 19)이고 [각](pen/a.pen#L2)은 (7, 15)에서 시작한다. 두 글자에서 ㄱ을 고칠 때는 각 줄을 따로 고친다. [점과 곡선 읽는 법](pen/README.md)을 참고하면 된다.

[글자별 SVG 묶음](../public/Hanbom-Glyphs.zip)에는 획의 굵기까지 반영한 최종 윤곽이 들어 있다. 편집기에서 한 글자를 바로 열려면 해당 글자 이름으로 검색한다. 예를 들어 첫 파일은 `0001-가-UAC00.svg`다. SVG는 출력 파일이므로 서체에 반영할 수정은 펜 원고에서 한다.

## 글꼴을 다시 만들려면

저장소 루트에서 Python 3.12와 zip을 사용한다.

```sh
python -m pip install -r type/requirements.txt
python type/check.py
python type/compile.py
python type/export_svg.py
(cd public && zip -X Hanbom-Identity.zip logos/*.svg fonts/HanbomDisplay.* characters.txt)
python type/verify.py
python tests/assets.py
```

[ink.py](ink.py)는 펜 끝을 평평하게 두고 지정한 굵기만큼 선을 넓힌다. [compile.py](compile.py)는 겹친 면을 합치고 1,000단위 글꼴에 맞춰 좌표와 곡선을 변환한다. 빠진 글자가 있으면 검사를 중단한다. [verify.py](verify.py)에서만 글자의 유니코드 값을 초성·중성·종성으로 나눠서 막힌 공간이나 빠진 원이 있는지 확인한다. 이 검사는 원고를 바꾸지 않는다.

[TTF](../public/fonts/HanbomDisplay.ttf)와 [WOFF2](../public/fonts/HanbomDisplay.woff2)는 KS X 1001 한글 2,350자와 공백을 담고 있다. 낱자, 다른 한글 음절, 숫자와 영문 등은 다른 글꼴로 표시된다. 제목용 시안이며 학교의 공식 서체로 지정된 바 없다.

## 원본과 비교하려면

[교정표 PDF](../public/Hanbom-Proof.pdf)의 1쪽은 교명 여섯 글자와 비슷한 글자, 2쪽은 두 버전의 차이, 3~27쪽은 원본 교명과 전체 글자다. 다음 명령은 이전 글꼴을 Git의 `8245785`에서 읽는다. 이력이 없는 복제본에서는 `--old-font` 뒤에 0.200 TTF 경로를 붙이면 된다.

```sh
python -m pip install reportlab==4.4.9
python type/specimen.py --out public/Hanbom-Proof.pdf
```

교정표를 다시 만들고 나서 아래 검사를 실행하면 본문 250줄에서 좌우 글꼴과 크기, 기준선, 문자 순서가 맞는지 확인할 수 있다.

```sh
python -m pip install PyMuPDF==1.26.6
python tests/proof.py
```
