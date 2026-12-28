# Blender 장면

Blender 4.3.2의 Cycles를 사용했다. 각 .blend를 열고 카메라 뷰에서 F12로 다시 렌더링할 수 있다. 세 장면은 편집용으로 이 폴더에 보관한다. 웹에서는 같은 카메라로 렌더링한 WebP만 내려받는다.

| 장면 | 원본 | 제작 기록 | 웹 출력 |
| --- | --- | --- | --- |
| 천과 자수 | [shield.blend](shield.blend) | [자수](../docs/devlog.md#embroidery) | [WebP](../public/images/shield.webp) |
| 종이 압인 | [seal.blend](seal.blend) | [종이](../docs/seal.md) | [WebP](../public/images/seal.webp) |
| 천 표지 노트 | [book.blend](book.blend) | [노트](../docs/book.md) | [WebP](../public/images/book.webp) |

## 장면을 처음부터 다시 구성하기

저장소 루트에서 실행한다. 명령행에는 Blender와 ImageMagick이 필요하다. Blender 바깥에서 사용하는 Python에는 numpy, scipy, scikit-image, Pillow, CairoSVG를 설치한다. 작업용 폴더를 .work로 가정했다. CPU와 해상도 설정에 따라 렌더링에 수 분이 걸린다.

```sh
mkdir -p .work
python art/stitches.py .work/crest.npz
blender -b --factory-startup -t 3 -P art/shield.py -- .work/crest.npz .work 2304 32
convert .work/shield.png -quality 93 public/images/shield.webp
python art/seal.py --work .work
blender -b --factory-startup -t 2 -P art/book.py -- --blend .work/book.blend
```

공통으로 쓴 재료는 [이번에 제공된 SVG](../public/logos)뿐이다. 바탕 천, 종이, 실, 양장 표지와 조명은 장면마다 따로 구성했다. 로고를 교체할 때는 글꼴의 참조 범위, 자수 바늘땀의 폭, 인쇄판의 색상 분리를 다시 살펴본다.
