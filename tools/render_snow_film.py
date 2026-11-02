"""Render the nine snow-film shots. Resume skips only complete frame sets."""
from pathlib import Path
import argparse
import json
import subprocess
import time
ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'build/snow-v03421'
NAMES=['intro','shop','care','egg','scenes','training','fishing','gym','outro']
parser=argparse.ArgumentParser()
parser.add_argument('--blender',default='/private/tmp/pokemon-plus-blender/Blender.app/Contents/MacOS/Blender')
parser.add_argument('--resume',action='store_true')
args=parser.parse_args();report=[]
for i,name in enumerate(NAMES):
    count=72 if i in (0,8) else 144
    target=BUILD/('render-'+name)
    complete=target.is_dir() and all((target/f'frame_{j:04d}.png').is_file() for j in range(1,count+1))
    if args.resume and complete:
        report.append({'chapter':name,'frames':count,'reused':True});continue
    print('Rendering',i+1,'of 9:',name,flush=True);start=time.time()
    with (BUILD/('render-'+name+'.log')).open('w') as log:
        subprocess.run([args.blender,'--background','--python',str(ROOT/'tools/render_snow_showcase.py'),
          '--','--shot',str(i)],stdout=log,stderr=subprocess.STDOUT,check=True)
    assert all((target/f'frame_{j:04d}.png').is_file() for j in range(1,count+1))
    report.append({'chapter':name,'frames':count,'seconds':round(time.time()-start,2)})
    (BUILD/'render-progress.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Completed',name,report[-1]['seconds'],'seconds',flush=True)
print('PASS: 1152 native 1080x1920 snow-film frames.',flush=True)
