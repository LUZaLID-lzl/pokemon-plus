"""Capture current shared LVGL sequences for the outdoor product film."""
from pathlib import Path
import subprocess,os,json,concurrent.futures,hashlib
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1];BUILD=ROOT/'build/outdoor-v03420';BUILD.mkdir(exist_ok=True)
ENV={**os.environ,'SDL_VIDEODRIVER':'dummy','SDL_RENDER_DRIVER':'software'}
CMD=[str(ROOT/'preview/build/pokemon_plus'),'--assets',str(ROOT/'sdcard/pokemon-plus'),'--intro-seen','--clock','10:08','--seed','42','--frame-step','40']
JOBS=[('shop',['--showcase-film','shop'],144),('care',['--showcase-film','care'],144),('egg',['--showcase-film','egg'],144),('scenes',['--showcase-film','scenes'],144),('training',['--training','search','--training-scene','3','--training-party','3','--showcase-film','training'],680),('fishing',['--fishing','ready','--showcase-film','fishing'],480),('gym-map',['--activity','cerulean-map'],48),('gym-battle',['--activity','cerulean-battle'],192)]
def capture(job):
 name,args,n=job;folder=BUILD/('raw-'+name);folder.mkdir(exist_ok=True)
 with (BUILD/(name+'-capture.log')).open('w') as f:subprocess.run(CMD+args+['--at-ms','1200' if name=='gym-battle' else '1','--frames-dir',str(folder),'--frame-count',str(n)],env=ENV,stdout=f,stderr=subprocess.STDOUT,check=True)
 files=sorted(folder.glob('*.ppm'));assert len(files)==n,(name,len(files))
 trace=[json.loads(l[len('FILM_FRAME '):]) for l in (BUILD/(name+'-capture.log')).read_text().splitlines() if l.startswith('FILM_FRAME ')]
 if name=='care':assert trace[-1]['food']>trace[0]['food'] and not trace[-1]['drop']
 if name=='egg':assert trace[-1]['mode']==0
 if name=='scenes':assert trace[-1]['scene']==3
 if name=='shop':assert trace[-1]['coins']<trace[0]['coins']
 if name=='training':assert any(t['mode']==3 for t in trace)
 if name=='fishing':assert any(t['caught'] for t in trace)
 print('Captured',name,n,'frames',flush=True)
 return name,files,trace
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:results=dict((n,(f,t)) for n,f,t in pool.map(capture,JOBS))
clips={};record={}
for name in ['shop','care','egg','scenes','training','fishing','gym']:
 if name=='gym':sources=[('gym-map',i) for i in range(48)]+[('gym-battle',i) for i in range(36,132)]
 elif name=='training':
  files,trace=results[name];battle=next(t['i'] for t in trace if t['mode']==3)
  sources=[(name,i) for i in range(48)]+[(name,i) for i in range(battle+12,battle+108)]
 elif name=='fishing':
  files,trace=results[name];reel=next(t['i'] for t in trace if t['mode']==2);win=next(t['i'] for t in trace if t['caught']);pre=list(range(0,18))+list(range(max(20,reel-32),reel))+list(range(reel,win));sources=[(name,i) for i in pre+list(range(win,win+144-len(pre)))]
 else:sources=[(name,i) for i in range(144)]
 assert len(sources)==144;target=BUILD/('ui-'+name);target.mkdir(exist_ok=True);hashes=[]
 for i,(origin,index) in enumerate(sources):
  im=Image.open(results[origin][0][index]).convert('RGB');assert im.size==(360,360);im.save(target/f'{i:03d}.png');hashes.append(hashlib.sha256(im.tobytes()).hexdigest())
 assert len(set(hashes))>16,(name,len(set(hashes)))
 record[name]={'frames':144,'uniqueFrames':len(set(hashes)),'sourceFrames':sources,'sourcePixelHashes':hashes};clips[name]=target
(BUILD/'capture-manifest.json').write_text(json.dumps({'version':'0.34.20','nativeFrameStepMs':40,'fps':24,'chapters':record},indent=2)+'\n')
contact=Image.new('RGB',(1440,720),'#11232b');draw=ImageDraw.Draw(contact)
for j,name in enumerate(clips):
 im=Image.open(clips[name]/'110.png');contact.paste(im,(j%4*360,j//4*360));draw.text((j%4*360+14,j//4*360+340),name,fill='#ffffff')
contact.save(BUILD/'screens-contact.png')
print('PASS: seven current LVGL chapters144frames each; purchases/care/egg/scene/fish/capture checked; independent fixture, no device save accessed.',flush=True)
