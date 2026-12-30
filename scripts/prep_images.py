"""제공 자료 → src/img 정리. python -I scripts/prep_images.py "<자료 폴더>" "<pptx 푼 폴더>"
브랜드 글자가 든 부분은 잘라낸다. 원본이 바뀌면 다시 돌린다."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
SRC, PPT = sys.argv[1], sys.argv[2]
D = os.path.join(SRC, '이미지-20261203T063408Z-1-001', '이미지')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'img')
K = 'KakaoTalk_20261202_161326308'

def save(im, name, w=None, q=82):
    im = im.convert('RGB')
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, name), quality=q, optimize=True); print(name, im.size)

def frac(im, l, t, r, b):  # 비율로 자르기
    W, H = im.size; return im.crop((round(W*l), round(H*t), round(W*r), round(H*b)))

# 로고: 흰 바탕 → 투명, 위쪽 심볼만
logo = Image.open(os.path.join(SRC, '탄탄매트 로고.png')).convert('RGBA')
for c in ((0, 0), (logo.width - 1, 0), (0, logo.height - 1), (logo.width - 1, logo.height - 1)):
    ImageDraw.floodfill(logo, c, (255, 255, 255, 0), thresh=14)   # 바깥 흰 바탕만 투명(타일 안쪽 흰색은 유지)
mark = frac(logo, .13, .10, .87, .75); mark.thumbnail((240, 240)); mark.save(os.path.join(OUT, 'logo.png')); print('logo', mark.size)

fv = Image.open(os.path.join(D, K + '.jpg'))      # 프렌치 바닐라: 왼쪽 생활 사진 / 오른쪽 표면
mg = Image.open(os.path.join(D, K + '_02.png'))   # 미스트 그레이(라인업에 없음 — 생활 사진으로만)
save(frac(fv, .015, .027, .490, .56), 'life-baby.jpg', 1100)
save(frac(mg, 0, 0, 1, .55), 'life-feet.jpg', 1100)
# 컬러 견본·영상·인증서는 2026-12-30 발주처 새 자료로 교체(SITE.md 참고) — 이 스크립트로 만들지 않는다
