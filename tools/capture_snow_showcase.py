"""Capture real snow-town LVGL UI with a separate host-only film fixture."""
from pathlib import Path
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'build/snow-v03421'
BUILD.mkdir(parents=True,exist_ok=True)
VERSION=re.search(r'set\(PROJECT_VER "([^"]+)"', (ROOT/'CMakeLists.txt').read_text())[1]
source=BUILD/'host-source';source.mkdir(exist_ok=True)
preview=(ROOT/'preview/preview.c').read_text()
assert preview.count('#include "showcase_film.h"')==1
(source/'preview.c').write_text(preview.replace('#include "showcase_film.h"',
    '#include "'+str(ROOT/'preview/showcase_snow.h')+'"'))
(source/'CMakeLists.txt').write_text('''cmake_minimum_required(VERSION 3.16)
project(snow_film_host C)
set(CMAKE_C_STANDARD 11)
find_package(SDL2 REQUIRED)
include("'''+str(ROOT/'preview/sources.cmake')+'''")
list(REMOVE_ITEM PP_PREVIEW_SOURCES "'''+str(ROOT/'preview/preview.c')+'''")
list(REMOVE_ITEM PP_PREVIEW_SOURCES "'''+str(ROOT/'preview/../preview/preview.c')+'''")
add_executable(snow_film preview.c ${PP_PREVIEW_SOURCES})
target_include_directories(snow_film PRIVATE "'''+str(ROOT/'main')+'" "'+str(ROOT/'core')+'" "'+str(ROOT/'preview')+'" "'+str(ROOT/'managed_components/lvgl__lvgl')+'''" ${SDL2_INCLUDE_DIRS})
target_compile_definitions(snow_film PRIVATE LV_CONF_INCLUDE_SIMPLE LV_KCONFIG_IGNORE LV_LVGL_H_INCLUDE_SIMPLE PP_APP_VERSION="'''+VERSION+'''")
target_compile_options(snow_film PRIVATE -Wall -Wextra -Werror)
target_link_libraries(snow_film "'''+str(ROOT/'preview/build/lvgl/lib/liblvgl.a')+'" "'+str(ROOT/'preview/build/lvgl/lib/liblvgl_thorvg.a')+'''" ${SDL2_LIBRARIES} m pthread)
''')
subprocess.run(['cmake','-S',str(source),'-B',str(BUILD/'host-build')],check=True)
subprocess.run(['cmake','--build',str(BUILD/'host-build'),'-j8'],check=True)
ENV={**os.environ,'SDL_VIDEODRIVER':'dummy','SDL_RENDER_DRIVER':'software'}
CMD=[str(BUILD/'host-build/snow_film'),'--assets',str(ROOT/'sdcard/pokemon-plus'),
     '--intro-seen','--clock','10:08','--seed','42','--frame-step','40','--ambient']
JOBS=[('home',['--showcase-film','home'],144),
      ('shop',['--showcase-film','shop'],144),('care',['--showcase-film','care'],144),
      ('egg',['--showcase-film','egg'],144),('scenes',['--showcase-film','scenes'],144),
      ('training',['--training','search','--training-scene','4','--training-party','3','--showcase-film','training'],680),
      ('fishing',['--fishing','ready','--showcase-film','fishing'],480),
      ('gym-map',['--activity','cerulean-map'],48),
      ('gym-battle',['--activity','cerulean-battle'],192)]
def capture(job):
    name,args,n=job;folder=BUILD/('raw-'+name);folder.mkdir(exist_ok=True)
    with (BUILD/(name+'-capture.log')).open('w') as log:
        subprocess.run(CMD+args+['--at-ms','1200' if name=='gym-battle' else '1',
          '--frames-dir',str(folder),'--frame-count',str(n)],env=ENV,stdout=log,stderr=subprocess.STDOUT,check=True)
    files=sorted(folder.glob('*.ppm'));assert len(files)==n,(name,len(files))
    trace=[json.loads(l[len('FILM_FRAME '):]) for l in (BUILD/(name+'-capture.log')).read_text().splitlines() if l.startswith('FILM_FRAME ')]
    if name=='care':assert trace[-1]['food']>trace[0]['food'] and not trace[-1]['drop']
    if name=='egg':assert trace[-1]['mode']==0 and trace[-1]['scene']==5
    if name=='scenes':assert trace[0]['scene']==0 and trace[-1]['scene']==5
    if name=='home':assert all(t['scene']==5 for t in trace)
    if name=='shop':assert trace[-1]['coins']<trace[0]['coins']
    if name=='training':assert any(t['mode']==3 for t in trace)
    if name=='fishing':assert any(t['caught'] for t in trace)
    print('Captured',name,n,flush=True)
    return name,(files,trace)
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    results=dict(pool.map(capture,JOBS))
record={}
for name in ['home','shop','care','egg','scenes','training','fishing','gym']:
    if name=='gym':sources=[('gym-map',i) for i in range(48)]+[('gym-battle',i) for i in range(36,132)]
    elif name=='training':
        battle=next(t['i'] for t in results[name][1] if t['mode']==3)
        sources=[(name,i) for i in range(48)]+[(name,i) for i in range(battle+12,battle+108)]
    elif name=='fishing':
        trace=results[name][1];reel=next(t['i'] for t in trace if t['mode']==2);win=next(t['i'] for t in trace if t['caught'])
        pre=list(range(18))+list(range(max(20,reel-32),reel))+list(range(reel,win))
        sources=[(name,i) for i in pre+list(range(win,win+144-len(pre)))]
    else:sources=[(name,i) for i in range(144)]
    assert len(sources)==144
    target=BUILD/('ui-'+name);target.mkdir(exist_ok=True);hashes=[]
    for i,(origin,index) in enumerate(sources):
        im=Image.open(results[origin][0][index]).convert('RGB');assert im.size==(360,360)
        im.save(target/f'{i:03d}.png');hashes.append(hashlib.sha256(im.tobytes()).hexdigest())
    assert len(set(hashes))>16,(name,len(set(hashes)))
    record[name]={'frames':144,'uniqueFrames':len(set(hashes)),'sourceFrames':sources,'sourcePixelHashes':hashes}
manifest={'version':VERSION,'homeScene':5,'homeSceneName':'雪落小镇','trainingScene':4,
          'trainingSceneName':'霜雪山径','nativeFrameStepMs':40,'chapters':record,
          'fixture':'preview/showcase_snow.h','normalPreviewChanged':False,'deviceSaveAccessed':False}
(BUILD/'capture-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
contact=Image.new('RGB',(1440,760),'#142a3f');d=ImageDraw.Draw(contact)
for j,name in enumerate(record):
    im=Image.open(BUILD/('ui-'+name)/'110.png');contact.paste(im,(j%4*360,j//4*380))
    d.text((j%4*360+12,j//4*380+360),name,fill='white')
contact.save(BUILD/'screens-contact.jpg',quality=95)
print('PASS: current shared UI, snow town / snow training / actual interactions.',flush=True)
