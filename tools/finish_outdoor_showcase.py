"""Edit seven actual3D shots into the40.5second outdoor showcase."""
from pathlib import Path
import subprocess,json,math,wave,hashlib,argparse
import numpy as np
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1];BUILD=ROOT/'build/outdoor-v03420';OUT=ROOT/'docs/videos/outdoor-v03420';OUT.mkdir(parents=True,exist_ok=True)
FPS=24;FRAMES=144;OVERLAP=6;LENGTH=FRAMES*7-OVERLAP*6;DURATION=LENGTH/FPS
NAMES=['shop','care','egg','scenes','training','fishing','gym']
TITLES=[('出发前，','备点小惊喜'),('一颗树果，','拉近距离'),('把新的期待，','放进宠物蛋'),('换一片风景，','继续同行'),('带着伙伴，','结伴去历练'),('在湖边，','等一次心动'),('下一站，','道馆见')]
SUBS=['商店补给 · 趣味抽奖','场景内使用物品','放置宠物蛋 · 摇动启动','多种场景自由切换','结伴探索 · 途中遭遇','等待咬钩 · 收杆与收获','三宠编队 · 道馆对战']
PLACES=['林间野餐桌','林间野餐桌','林间野餐桌','森林休憩点','森林休憩点','湖边木栈道','傍晚林间露台']
FONT='/System/Library/Fonts/Hiragino Sans GB.ttc';font=lambda n:ImageFont.truetype(FONT,n)
TITLE=font(70);SUB=font(29);MINI=font(22);BRAND=ImageFont.truetype('/System/Library/Fonts/Supplemental/Avenir Next.ttc',29)
# Restrained header shading makes white type legible over real foliage.
shade=Image.new('RGBA',(1080,1920));sd=ImageDraw.Draw(shade)
for y in range(650):sd.line((0,y,1079,y),fill=(9,30,24,round(72*max(0,1-y/650))))
LAYERS=[]
for shot in range(7):
 layer=shade.copy();d=ImageDraw.Draw(layer)
 d.text((84,114),'POKÉMON PLUS',font=BRAND,fill=(235,238,220,255))
 d.text((85,191),f'0{shot+1} / 07  ·  {PLACES[shot]}',font=MINI,fill=(222,232,210,235))
 for row,line in enumerate(TITLES[shot]):
  y=247+row*94;d.text((84,y+2),line,font=TITLE,fill=(7,26,22,66));d.text((82,y),line,font=TITLE,fill=(250,248,231,255))
 d.line((86,463,135,463),fill=(215,231,192,255),width=3)
 d.text((84,488),SUBS[shot],font=SUB,fill=(226,233,214,250))
 for j in range(7):
  x=86+j*45;d.rounded_rectangle((x,1698,x+28,1702),radius=2,fill=(51,80,65,230) if j==shot else (71,93,77,75))
 d.text((84,1745),'把伙伴，带进每一段日常。',font=SUB,fill=(39,68,54,235))
 d.text((84,1826),'三维场景渲染 · 游戏运行画面',font=MINI,fill=(49,75,62,175))
 LAYERS.append(layer)
def frame(shot,index):
 im=Image.open(BUILD/('render-'+NAMES[shot])/f'frame_{index+1:04d}.png').convert('RGBA')
 assert im.size==(1080,1920)
 layer=LAYERS[shot]
 alpha=min(1,(index+1)/14)
 if alpha<1:
  layer=layer.copy();layer.putalpha(layer.getchannel('A').point(lambda a:round(a*alpha)))
 return Image.alpha_composite(im,layer).convert('RGB')
parser=argparse.ArgumentParser();parser.add_argument('--preview',action='store_true');args=parser.parse_args()
if args.preview:
 im=frame(0,30);im.save(OUT/'composition-preview.jpg',quality=95);print(OUT/'composition-preview.jpg');raise SystemExit
# Original warm plucked/piano score. No external samples or copyrighted music.
rate=48000;n=int(DURATION*rate);audio=np.zeros((n,2),dtype=np.float64);rng=np.random.default_rng(24)
def note(start,midi,length,gain,pan=.5,pad=False):
 at=int(start*rate);count=min(int(length*rate),n-at)
 if count<=0:return
 u=np.arange(count)/rate;hz=440*2**((midi-69)/12)
 if pad:
  env=np.minimum(1,u/.7)*np.minimum(1,(length-u)/.9);v=(np.sin(2*np.pi*hz*u)+.12*np.sin(2*np.pi*hz*2*u))*env*gain
 else:
  env=(1-np.exp(-u*90))*np.exp(-u/1.0)*np.minimum(1,(length-u)/.2);v=(np.sin(2*np.pi*hz*u)+.25*np.sin(2*np.pi*hz*2*u)+.05*np.sin(2*np.pi*hz*4*u))*env*gain
 audio[at:at+count,0]+=v*math.sqrt(1-pan);audio[at:at+count,1]+=v*math.sqrt(pan)
chords=[[45,52,57,60],[41,48,53,57],[48,55,60,64],[43,50,55,59],[50,57,62,65],[43,50,55,62],[45,52,57,60]]
melody=[[76,79,81,79],[76,72,74,76],[72,76,79,76],[74,77,81,79],[77,81,84,81],[74,79,77,74],[72,76,79,81]]
for j,chord in enumerate(chords):
 start=j*(FRAMES-OVERLAP)/FPS
 for k,midi in enumerate(chord):note(start+.06*k,midi,6,.014 if k else .022,.36+k*.09,True)
 for beat in range(8):note(start+.18+beat*.69,chord[1+beat%3]+12,1.4,.024,.3+.4*(beat%2))
 for beat,midi in enumerate(melody[j]):note(start+.4+beat*1.35,midi,2,.055,.4+.1*(beat%3))
 # Quiet two-note chapter chime.
 if j:note(start,84,.5,.023,.5)
for time0 in [.8,7.05,12.3,20.4,30.2,32.1,36.7]:
 note(time0,91,.12,.012,.6)
t=np.arange(n)/rate;fade=np.minimum(1,t/.5)*np.minimum(1,(DURATION-t)/1.0)
# Soft deterministic air, kept below the melody.
noise=rng.normal(0,.0016,n);air=np.convolve(noise,np.ones(96)/96,mode='same')
audio+=air[:,None];audio*=fade[:,None];peak=float(abs(audio).max());rms=float(np.sqrt(np.mean(audio**2)));audio*=min(.60/max(peak,1e-6),.065/max(rms,1e-6))
score=OUT/'original-score.wav'
with wave.open(str(score),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(rate);w.writeframes((np.clip(audio,-1,1)*32767).astype('<i2').tobytes())
video=OUT/'pokemon-plus-outdoor-1080x1920.mp4'
cmd=['/opt/homebrew/bin/ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-framerate',str(FPS),'-i','pipe:0','-i',str(score),'-map','0:v','-map','1:a','-vf',f'fade=t=in:st=0:d=0.25,fade=t=out:st={DURATION-.45}:d=0.45','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(DURATION),'-movflags','+faststart',str(video)]
with (BUILD/'encode.log').open('w') as log:
 process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=log)
 written=0
 try:
  for global_frame in range(LENGTH):
   shot=min(6,global_frame//(FRAMES-OVERLAP));local=global_frame-shot*(FRAMES-OVERLAP)
   im=frame(shot,local)
   if shot>0 and local<OVERLAP:
    prev=frame(shot-1,FRAMES-OVERLAP+local);im=Image.blend(prev,im,(local+1)/(OVERLAP+1))
   process.stdin.write(im.tobytes());written+=1
   if global_frame%144==0:print('Encoding',global_frame,'/',LENGTH,flush=True)
  process.stdin.close();assert process.wait()==0
 except BaseException:
  process.kill();raise
assert written==LENGTH
probe=json.loads(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)],text=True))
v=next(s for s in probe['streams'] if s['codec_type']=='video');assert v['width']==1080 and v['height']==1920 and int(v['nb_frames'])==LENGTH;assert abs(float(probe['format']['duration'])-DURATION)<.1
frame(1,110).save(OUT/'poster.jpg',quality=95)
contact=Image.new('RGB',(1080,1000),'#e7e9df');draw=ImageDraw.Draw(contact)
for j in range(7):
 im=frame(j,110);im.thumbnail((270,480));contact.paste(im,(j%4*270,j//4*500))
 draw.text((j%4*270+12,j//4*500+480),f'0{j+1} {SUBS[j].split(" · ")[0]}',font=font(16),fill='#234635')
contact.save(OUT/'storyboard.jpg',quality=95)
report={'version':'0.34.20','fps':FPS,'width':1080,'height':1920,'durationSeconds':DURATION,'frames':LENGTH,'rendered3DFrames':1008,'videoSha256':hashlib.sha256(video.read_bytes()).hexdigest(),'chapters':[{'name':name,'title':' '.join(TITLES[j]),'startSeconds':j*(FRAMES-OVERLAP)/FPS,'features':SUBS[j]} for j,name in enumerate(NAMES)],'ffprobe':probe,'physicalDeviceVideo':False,'appearanceReference':'assets/reference/courtyard-watch-20261022.png','screenSource':'Current shared LVGL renderer, separate deterministic offline fixture; real pointer events; edited native footage as listed in build/outdoor-v03420/capture-manifest.json','music':'Original locally synthesized score, no external samples','firmwareChanged':False,'deviceSaveAccessed':False,'audioPeak':float(abs(audio).max()),'audioRms':float(np.sqrt(np.mean(audio**2)))}
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('PASS:',video,'duration',DURATION,'seconds;',LENGTH,'frames; H264/AAC; SHA256',report['videoSha256'],flush=True)
