"""Capture native LVGL APP icons and refresh current documentation previews."""
from pathlib import Path
import os,subprocess,tempfile
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];out=root/'docs/screenshots'
cmd=[str(root/'preview/build/pokemon_plus'),'--assets',str(root/'sdcard/pokemon-plus'),'--intro-seen','--at-ms','1200']
env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_RENDER_DRIVER='software')
with tempfile.TemporaryDirectory(prefix='pp-bag-style-icons-') as temp:
 for name,args in [('page-1',['--demo','--page','1']),('legend-apps',['--legend','apps'])]:
  p=Path(temp)/(name+'.ppm');subprocess.run(cmd+args+['--screenshot',str(p)],env=env,check=True,stdout=subprocess.DEVNULL);Image.open(p).save(out/(name+'.png'))
sheet=Image.new('RGB',(1080,392),'#102a2d');d=ImageDraw.Draw(sheet)
for i,name in enumerate(('page-2','page-1','legend-apps')):
 sheet.paste(Image.open(out/(name+'.png')),(i*360,0));d.text((i*360+100,371),('BAG STYLE REFERENCE','APP 1 / 2','APP 2 / 2')[i],fill='#f4e5c8')
sheet.save(out/'app-icons-bag-preview.png')
for name,tiles in {
 'contact-sheet.png':[('page-1',360,0)],
 'legend-contact-sheet.png':[('legend-apps',0,0)],
 'menu-design-preview.png':[('page-1',0,0),('legend-apps',360,0)],
 'menu-background-preview.png':[('page-1',0,0)],
 'nav-controls-preview.png':[('page-1',0,0)],
}.items():
 p=out/name
 if p.exists():
  im=Image.open(p).convert('RGB')
  for tile,x,y in tiles:im.paste(Image.open(out/(tile+'.png')),(x,y))
  im.save(p)
print('PASS: captured actual two-page APP and refreshed current preview panels')
