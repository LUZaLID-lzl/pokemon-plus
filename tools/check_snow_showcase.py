"""Validate the deliverable itself: full decode, sampled chapters, audio, sources."""
from pathlib import Path
import hashlib
import json
import subprocess
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageStat

ROOT=Path(__file__).resolve().parents[1];BUILD=ROOT/'build/snow-v03421'
OUT=ROOT/'docs/videos/snow-v03421';video=OUT/'pokemon-plus-snow-1080x1920.mp4'
report=json.loads((OUT/'verification.json').read_text())
ffmpeg='/opt/homebrew/bin/ffmpeg';decoded=BUILD/'decoded';decoded.mkdir(exist_ok=True)
result=subprocess.run([ffmpeg,'-v','error','-i',str(video),'-f','null','-'],capture_output=True,text=True,check=True)
assert not result.stderr,result.stderr
assert hashlib.sha256(video.read_bytes()).hexdigest()==report['videoSha256']
samples=[];dynamics=[]
for j,chapter in enumerate(report['chapters']):
    start=chapter['startSeconds'];end=report['chapters'][j+1]['startSeconds'] if j<8 else report['durationSeconds']
    images=[]
    for k,sec in enumerate([start+.7,end-.7]):
        target=decoded/f'{j:02d}-{k}.png'
        subprocess.run([ffmpeg,'-v','error','-y','-ss',str(sec),'-i',str(video),'-frames:v','1',str(target)],check=True)
        im=Image.open(target).convert('RGB');assert im.size==(1080,1920)
        stat=ImageStat.Stat(im);assert sum(stat.mean)/3>8 and max(stat.stddev)>8
        samples.append({'chapter':chapter['name'],'seconds':sec,'file':str(target.relative_to(ROOT))})
        images.append(np.array(im,dtype=np.int16))
    diff=float(np.abs(images[0]-images[1]).mean());assert diff>.4,(chapter['name'],diff)
    dynamics.append({'chapter':chapter['name'],'sampleMeanAbsolutePixelDifference':diff})
audio=subprocess.check_output([ffmpeg,'-v','error','-i',str(video),'-vn','-f','f32le','-ac','2','-ar','48000','pipe:1'])
pcm=np.frombuffer(audio,dtype='<f4');peak=float(abs(pcm).max());rms=float(np.sqrt(np.mean(pcm**2)))
assert .01<rms<.3 and peak<.98
before=json.loads((BUILD/'production-before.json').read_text())
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in before.items())
contact=Image.new('RGB',(1440,1404),'#e3edf3');draw=ImageDraw.Draw(contact)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Avenir Next.ttc',15)
for j,sample in enumerate(samples):
    im=Image.open(ROOT/sample['file']);im.thumbnail((240,426))
    x=j%6*240;y=j//6*468;contact.paste(im,(x,y+28))
    draw.text((x+8,y+5),f"{sample['chapter']} {sample['seconds']:.2f}s",font=font,fill='#183b53')
contact.save(OUT/'encoded-contact.jpg',quality=95)
qa={'fullDecode':'passed','sha256':'passed','sampleCount':len(samples),'samples':samples,
    'chapterDynamics':dynamics,'encodedAudioPeak':peak,'encodedAudioRms':rms,
    'productionSourcesUnchanged':True,'productionSourceBeforeSha256':before,
    'visualReview':'pending','bytes':video.stat().st_size}
report['qa']=qa
(OUT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
(BUILD/'final-checks.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
print('PASS: full decode; 18 nonblack samples; 9 dynamic chapters; audio no clipping; production unchanged.',flush=True)
