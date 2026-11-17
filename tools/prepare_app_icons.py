"""Incremental APP-only publishing; all backpack and shop assets are preserved."""
from pathlib import Path
import hashlib,json
from PIL import Image,ImageDraw
from image_binary import write_bin
from app_icon_art import KEYS,STYLE,build_icon,export_app_icons,patch_manifest

root=Path(__file__).resolve().parents[1];runtime=root/'sdcard/pokemon-plus';changed={}


def export(image,kind,name,alpha=False,indexed=None):
    p=runtime/kind/f'{name}.png';p.parent.mkdir(parents=True,exist_ok=True);image.save(p)
    write_bin(image,p.with_suffix('.bin'),alpha,indexed=indexed)
    for f in (p,p.with_suffix('.bin')):
        key=f.relative_to(runtime).as_posix();changed[key]={'path':key,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}


export_app_icons(export)
for p in (runtime/'manifest.json',root/'web/manifest.json'):
    m=json.loads(p.read_text());files={v['path']:v for v in m['files']};files.update(changed)
    m['files']=[files[key] for key in sorted(files)];patch_manifest(m)
    p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
provenance=json.loads((root/'assets/app-icons-bag-20261117.json').read_text())
record={'date':'2026-11-17','style':STYLE,'service':'MobiIoT',
        'serviceBaseUrl':'http://172.16.104.163:8317/v1',
        'model':provenance['model'],
        'attempts':provenance['attempts'],
        'source':'source/app-icons-bag-20261117/apps.png',
        'sourceSha256':hashlib.sha256((root/'assets/source/app-icons-bag-20261117/apps.png').read_bytes()).hexdigest(),
        'reference':'reference/app-icons-bag-style-20261117.png','prompt':'prompts/app-icons-bag-20261117/apps.txt',
        'recipe':{'alphaThreshold':200,'canvas':[32,32],'maxSilhouette':[29,29],'paletteColors':15,'resampling':'nearest','runtimeScaling':False},
        'outputs':list(changed.values())}
(root/'assets/app-icons-bag-20261117.json').write_text(json.dumps(record,indent=2)+'\n')
sheet=Image.new('RGB',(840,316),'#18322f');d=ImageDraw.Draw(sheet)
for i,key in enumerate(KEYS):
    x,y=(i%7)*120,(i//7)*156
    im=build_icon(key).resize((96,96),Image.Resampling.NEAREST);sheet.paste(im,(x+12,y+12),im)
    d.text((x+12,y+120),key,fill='#f3e5c9')
sheet.save(root/'docs/screenshots/app-icons-bag-atlas.png')
print('Published14 native APP icons; backpack/shop assets unchanged')
