"""Lay out the winter film cover using native type over its rendered plates."""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build/snow-v03421'
OUT = ROOT / 'docs/videos/snow-v03421'
CN = '/System/Library/Fonts/Hiragino Sans GB.ttc'
EN = '/System/Library/Fonts/Supplemental/Avenir Next.ttc'
records = []
for aspect, width in [('3x4', 1440), ('9x16', 1080)]:
    im = Image.open(BUILD / f'cover-plate-{aspect}.png').convert('RGBA')
    assert im.size == (width, 1920)
    s = width / 1440
    margin = round(98 * s)
    layer = Image.new('RGBA', im.size)
    d = ImageDraw.Draw(layer)
    # Keep the real device and its screen untouched by the title treatment.
    for y in range(650):
        alpha = round(110 * max(0, 1 - max(0, y - 400) / 250))
        d.line((0, y, width, y), fill=(7, 29, 40, alpha))
    font = lambda size, bold=False: ImageFont.truetype(CN, round(size * s), index=2 if bold else 0)
    latin = lambda size: ImageFont.truetype(EN, round(size * s))
    d.text((margin, 78), 'POKÉMON PLUS', font=latin(30), fill='#f4f7f6')
    d.line((margin, 142, margin + round(54*s), 142), fill='#edd4a5', width=3)
    d.text((margin + round(76*s), 125), 'WINTER COMPANION', font=latin(21), fill='#dcebf0')
    title_size = 140 if aspect == '3x4' else 146
    for y, text, color in [(184, '把伙伴，', '#f8fbfa'), (354 if aspect == '3x4' else 320, '带进冬天。', '#f4ddaf')]:
        bbox = d.textbbox((margin, y), text, font=font(title_size, True), stroke_width=1)
        assert bbox[2] < width - margin, (aspect, text, bbox)
        d.text((margin, y), text, font=font(title_size, True), fill=color,
               stroke_width=1, stroke_fill=color)
    sub_y = 550 if aspect == '3x4' else 485
    sub_color = '#284653' if aspect == '3x4' else '#edf5f6'
    d.text((margin + 3, sub_y), '雪落小镇里的随身伙伴', font=font(33), fill=sub_color)
    d.line((margin, 1632, margin + round(54*s), 1632), fill='#54717e', width=3)
    d.text((margin, 1666), '一枚圆屏，装下一整个冬天。', font=font(41), fill='#244756')
    d.text((margin, 1753), '照料  /  历练  /  钓鱼  /  道馆', font=font(27), fill='#526c78')
    d.text((margin, 1844), '设备与雪景为三维渲染 · 屏幕为实际游戏画面', font=font(18), fill='#657a82')
    final = Image.alpha_composite(im, layer).convert('RGB')
    stem = f'cover-winter-{aspect}'
    final.save(OUT / f'{stem}.png', optimize=True)
    final.save(OUT / f'{stem}.jpg', quality=96, subsampling=0)
    records.append({'aspect': aspect, 'width': width, 'height': 1920,
                    'pngSha256': hashlib.sha256((OUT / f'{stem}.png').read_bytes()).hexdigest(),
                    'sourcePlate': f'build/snow-v03421/cover-plate-{aspect}.png'})
(OUT / 'cover-verification.json').write_text(json.dumps({
    'title': '把伙伴，带进冬天。', 'screenSource': 'ui-home/070.png; actual shared LVGL snow town',
    'covers': records, 'visualReview': 'pending'
}, ensure_ascii=False, indent=2) + '\n')
print('Created 3:4 and 9:16 winter cover images.')
