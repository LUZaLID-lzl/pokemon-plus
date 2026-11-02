"""Compose the snow film, restrained captions, original winter score and QA."""
from pathlib import Path
import argparse
import hashlib
import json
import math
import subprocess
import wave
import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'build/snow-v03421';OUT=ROOT/'docs/videos/snow-v03421'
OUT.mkdir(parents=True,exist_ok=True)
FPS=24;OVERLAP=6
NAMES=['intro','shop','care','egg','scenes','training','fishing','gym','outro']
COUNTS=[72,144,144,144,144,144,144,144,72]
STARTS=[0]
for count in COUNTS[:-1]:STARTS.append(STARTS[-1]+count-OVERLAP)
LENGTH=STARTS[-1]+COUNTS[-1];DURATION=LENGTH/FPS
TITLES=[('雪落时，','一起出发。'),('出发之前，','备好小惊喜。'),('一颗树果，','暖一点冬天。'),
        ('放下一枚蛋，','种下新期待。'),('换片风景，','走进雪落小镇。'),('踏过霜雪，','与伙伴并肩。'),
        ('在湖畔，','等一次惊喜。'),('下一场挑战，','一起上场。'),('小小的圆屏，','长长的陪伴。')]
SUBS=['冬日里的随身伙伴','商店购买 · 趣味抽奖','使用物品 · 伙伴回应','放置宠物蛋 · 摇动启动',
      '实际切换至雪落小镇','霜雪山径 · 三宠历练','抛竿 · 咬钩 · 收获','华蓝道馆 · 编队对战','把伙伴，带进每一天。']
LABELS=['WINTER WITH YOU','BEFORE WE GO','A LITTLE CARE','A NEW BEGINNING','SNOW TOWN',
        'INTO THE SNOW','WAIT FOR A BITE','READY TO BATTLE','POKÉMON PLUS']
FONT='/System/Library/Fonts/Hiragino Sans GB.ttc'
def font(n):return ImageFont.truetype(FONT,n)
TITLE=font(64);SUB=font(27);MINI=font(20)
BRAND=ImageFont.truetype('/System/Library/Fonts/Supplemental/Avenir Next.ttc',25)
LAYERS=[]
for shot in range(9):
    layer=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(layer)
    for y in range(590):d.line((0,y,1079,y),fill=(8,27,43,round(95*max(0,1-y/590))))
    d.text((78,95),'POKÉMON PLUS  /  WINTER FILM',font=BRAND,fill=(230,242,252,250))
    d.line((80,157,124,157),fill=(237,202,140,255),width=3)
    d.text((140,144),LABELS[shot],font=BRAND,fill=(230,242,252,240))
    for row,line in enumerate(TITLES[shot]):
        d.text((77,204+row*88),line,font=TITLE,fill=(253,253,249,255),stroke_width=1,stroke_fill=(22,46,65,32))
    d.text((80,405),SUBS[shot],font=SUB,fill=(225,237,247,255))
    if shot==8:
        d.text((80,1645),'一枚圆屏，装下一整个冬天。',font=font(32),fill=(22,47,67,245))
    else:
        for j in range(9):
            x=80+j*36;d.rounded_rectangle((x,1690,x+23,1693),radius=1,
              fill=(35,68,90,235) if j==shot else (35,68,90,60))
        d.text((80,1730),'与你，一起看雪。',font=SUB,fill=(28,57,78,240))
    d.text((80,1825),'三维场景渲染 · 实际游戏运行画面',font=MINI,fill=(36,61,79,180))
    LAYERS.append(layer)

def frame(shot,index):
    im=Image.open(BUILD/('render-'+NAMES[shot])/f'frame_{index+1:04d}.png').convert('RGBA')
    assert im.size==(1080,1920),(shot,index,im.size)
    layer=LAYERS[shot];alpha=min(1,(index+1)/10)
    if alpha<1:
        layer=layer.copy();layer.putalpha(layer.getchannel('A').point(lambda a:round(a*alpha)))
    return Image.alpha_composite(im,layer).convert('RGB')

parser=argparse.ArgumentParser();parser.add_argument('--preview',action='store_true');args=parser.parse_args()
if args.preview:
    frame(0,50).save(OUT/'composition-preview.jpg',quality=95)
    print(OUT/'composition-preview.jpg');raise SystemExit

# Original bell and felt-piano score. All sound is synthesized locally.
rate=48000;n=int(DURATION*rate);audio=np.zeros((n,2),dtype=np.float64)
rng=np.random.default_rng(311)
def note(start,midi,length,gain,pan=.5,kind='piano'):
    at=int(start*rate);count=min(int(length*rate),n-at)
    if count<=0:return
    u=np.arange(count)/rate;hz=440*2**((midi-69)/12)
    if kind=='pad':
        env=np.minimum(1,u/.65)*np.minimum(1,(length-u)/.8)
        v=(np.sin(2*np.pi*hz*u)+.09*np.sin(2*np.pi*hz*2*u))*env*gain
    elif kind=='bell':
        env=(1-np.exp(-u*150))*np.exp(-u/1.4)*np.minimum(1,(length-u)/.15)
        v=(np.sin(2*np.pi*hz*u)+.22*np.sin(2*np.pi*hz*2.76*u)+.08*np.sin(2*np.pi*hz*5.4*u))*env*gain
    else:
        env=(1-np.exp(-u*65))*np.exp(-u/.9)*np.minimum(1,(length-u)/.2)
        v=(np.sin(2*np.pi*hz*u)+.18*np.sin(2*np.pi*hz*2*u)+.035*np.sin(2*np.pi*hz*3*u))*env*gain
    audio[at:at+count,0]+=v*math.sqrt(1-pan);audio[at:at+count,1]+=v*math.sqrt(pan)
chords=[[50,57,62,66],[43,50,55,59],[45,52,57,61],[47,54,59,62],[43,50,55,59],
        [50,57,62,66],[47,54,59,62],[45,52,57,61],[50,57,62,66]]
melodies=[[86,81],[78,81,83,81],[78,74,76,78],[81,85,86,85],[79,83,86,83],
          [81,86,88,86],[83,81,78,76],[81,85,88,86],[86,81]]
for j,chord in enumerate(chords):
    start=STARTS[j]/FPS;length=COUNTS[j]/FPS
    for k,m in enumerate(chord):note(start+.05*k,m,length+.3,.013 if k else .021,.32+k*.12,'pad')
    for beat in range(int(length/.72)):
        note(start+.18+beat*.72,chord[1+beat%3]+12,1.6,.026,.3+.4*(beat%2))
    for k,m in enumerate(melodies[j]):
        note(start+.35+k*(length-.6)/len(melodies[j]),m,2.1,.045,.35+.1*(k%3),'bell')
for sec in [3.5,9.3,15.0,17.2,24.7,28.0,36.0,40.0]:
    note(sec,93,.35,.013,.6,'bell')
    note(sec+.09,98,.42,.009,.4,'bell')
# Low winter wind, slowly modulated and kept underneath the melody.
wind=rng.normal(0,.009,n);wind=np.convolve(wind,np.ones(160)/160,mode='same')
t=np.arange(n)/rate;wind*=.55+.2*np.sin(t*.7)+.15*np.sin(t*1.23)
audio+=wind[:,None]
audio*= (np.minimum(1,t/.65)*np.minimum(1,(DURATION-t)/1.2))[:,None]
audio*=min(.65/max(float(abs(audio).max()),1e-6),.065/max(float(np.sqrt(np.mean(audio**2))),1e-6))
score=OUT/'original-winter-score.wav'
with wave.open(str(score),'wb') as w:
    w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate)
    w.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())

video=OUT/'pokemon-plus-snow-1080x1920.mp4'
cmd=['/opt/homebrew/bin/ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo',
     '-pix_fmt','rgb24','-s','1080x1920','-framerate',str(FPS),'-i','pipe:0','-i',str(score),
     '-map','0:v','-map','1:a','-vf',f'fade=t=in:st=0:d=0.25,fade=t=out:st={DURATION-.55}:d=0.55',
     '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
     '-t',str(DURATION),'-movflags','+faststart',str(video)]
with (BUILD/'encode.log').open('w') as log:
    process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log)
    try:
        for g in range(LENGTH):
            shot=max(i for i,start in enumerate(STARTS) if start<=g);local=g-STARTS[shot]
            im=frame(shot,local)
            if shot and local<OVERLAP:
                prev=frame(shot-1,COUNTS[shot-1]-OVERLAP+local)
                im=Image.blend(prev,im,(local+1)/(OVERLAP+1))
            process.stdin.write(im.tobytes())
            if g%144==0:print('Encoding',g,'/',LENGTH,flush=True)
        process.stdin.close();assert process.wait()==0
    except BaseException:
        process.kill();process.wait();raise
probe=json.loads(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_streams',
      '-show_format','-of','json',str(video)],text=True))
v=next(s for s in probe['streams'] if s['codec_type']=='video')
assert (v['width'],v['height'],int(v['nb_frames']))==(1080,1920,LENGTH)
assert abs(float(probe['format']['duration'])-DURATION)<.1
frame(2,110).save(OUT/'poster.jpg',quality=95)
contact=Image.new('RGB',(1080,2016),'#dce7ef');d=ImageDraw.Draw(contact)
for j in range(9):
    im=frame(j,50 if j in (0,8) else 132 if j==4 else 110);im.thumbnail((360,640))
    x=j%3*360;y=j//3*672;contact.paste(im,(x,y))
    d.text((x+12,y+646),f'{STARTS[j]/FPS:05.2f}s  {SUBS[j]}',font=font(15),fill='#23455f')
contact.save(OUT/'storyboard.jpg',quality=95)
manifest=json.loads((BUILD/'capture-manifest.json').read_text())
source_paths=['core/game.c','core/training.c','core/training_job.c','main/game_ui.c','preview/preview.c']
report={'version':manifest['version'],'fps':FPS,'width':1080,'height':1920,'durationSeconds':DURATION,
        'frames':LENGTH,'rendered3DFrames':sum(COUNTS),'snowflakesPerShot':900,
        'videoSha256':hashlib.sha256(video.read_bytes()).hexdigest(),
        'chapters':[{'name':name,'startSeconds':STARTS[j]/FPS,'title':''.join(TITLES[j]),
                     'features':SUBS[j]} for j,name in enumerate(NAMES)],
        'screenSource':'Current shared LVGL; isolated offline snow fixture, real pointer events. Snow town 5, snow training 4. Fishing and gym retain their actual game environments.',
        'snow':'Actual game snow effects on home; 900 animated 3D flakes per shot outside the device.',
        'physicalDeviceVideo':False,'firmwareChanged':False,'deviceSaveAccessed':False,
        'appearanceReference':'assets/reference/courtyard-watch-20261022.png',
        'music':'Original locally synthesized winter bells, piano, pad and soft wind; no external samples',
        'audioPeak':float(abs(audio).max()),'audioRms':float(np.sqrt(np.mean(audio**2))),
        'productionSourceSha256':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in source_paths},
        'ffprobe':probe}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS:',video,DURATION,'seconds;',LENGTH,'frames;',report['videoSha256'],flush=True)
