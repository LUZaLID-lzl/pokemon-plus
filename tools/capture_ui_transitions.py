"""Capture actual shared LVGL entrance frames without SDL windows or save files."""
from pathlib import Path
import os
import subprocess
import tempfile
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
output = root / 'docs/screenshots'
env = dict(os.environ, SDL_VIDEODRIVER='dummy', SDL_RENDER_DRIVER='software')
with tempfile.TemporaryDirectory(prefix='pp-ui-entrance-') as temp:
    subprocess.run([str(root / 'preview/build/pokemon_plus'), '--assets',
                    str(root / 'sdcard/pokemon-plus'), '--demo', '--intro-seen',
                    '--transition-smoke', '--frames-dir', temp], env=env, check=True)
    frames = [Image.open(p).convert('RGB') for p in sorted(Path(temp).glob('app-frame-*.ppm'))]
    assert len(frames) == 24
    frames[0].save(output / 'ui-entrance.gif', save_all=True, append_images=frames[1:],
                   duration=[33] * 23 + [1100], loop=0, disposal=2)
    sheet = Image.new('RGB', (1440, 388), '#10212b')
    draw = ImageDraw.Draw(sheet)
    for i, age in enumerate(('000', '140', '260', '600')):
        sheet.paste(Image.open(Path(temp) / f'apps-{age}.ppm'), (360 * i, 0))
        draw.text((360 * i + 150, 369), f'{int(age)} ms', fill='#d9e6d9')
    sheet.save(output / 'ui-entrance-timing.png')
print('PASS: exported 24 actual LVGL frames and four entrance timing samples')
