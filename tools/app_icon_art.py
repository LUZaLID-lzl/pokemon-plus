"""Native APP icons derived from the generated backpack-style master sheet."""
from functools import lru_cache
from pathlib import Path
import json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
KEYS=('travel','training','battle','warehouse','scenes','fishing','steps','tarot',
      'hospital','badges','legend','settings','pokedex','collection')
STYLE='backpack-items-20261117'


def clean_cell(image):
    """Binary alpha plus component cleanup; keep separate functional pieces."""
    w,h=image.size
    pixels=list(image.convert('RGBA').getdata())
    visible={i for i,(r,g,b,a) in enumerate(pixels)
             if a>=200 and not (r>235 and b>235 and g<80)}
    groups=[]
    while visible:
        n=visible.pop();group=[n];queue=[n]
        while queue:
            n=queue.pop();x,y=n%w,n//w
            for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)):
                xx,yy=x+dx,y+dy
                if 0<=xx<w and 0<=yy<h:
                    q=yy*w+xx
                    if q in visible:
                        visible.remove(q);group.append(q);queue.append(q)
        groups.append(group)
    if not groups:raise ValueError('Empty icon cell')
    largest=max(map(len,groups))
    keep={n for g in groups if len(g)>=max(20,largest//150) for n in g}
    image.putdata([(*c[:3],255) if i in keep else (0,0,0,0) for i,c in enumerate(pixels)])
    box=image.getbbox()
    assert box and box[0]>0 and box[1]>0 and box[2]<w and box[3]<h,box
    return image.crop(box),box


@lru_cache(maxsize=14)
def build_icon(key,root=ROOT):
    if key not in KEYS:raise ValueError(key)
    source=Image.open(root/'assets/source/app-icons-bag-20261117/apps.png').convert('RGBA')
    layout=json.loads((root/'assets/source/app-icons-bag-20261117/layout.json').read_text())
    index=KEYS.index(key);column,row=index%4,index//4
    xs,ys=layout['columns'],layout['rows']
    image,_=clean_cell(source.crop((xs[column],ys[row],xs[column+1],ys[row+1])))
    image.thumbnail((29,29),Image.Resampling.NEAREST)
    mask=image.getchannel('A')
    opaque=[c[:3] for c in image.getdata() if c[3]]
    samples=Image.new('RGB',(len(opaque),1));samples.putdata(opaque)
    palette=samples.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    image=image.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE).convert('RGBA')
    image.putalpha(mask)
    image.putdata([c if c[3] else (0,0,0,0) for c in image.getdata()])
    canvas=Image.new('RGBA',(32,32));canvas.alpha_composite(image,((32-image.width)//2,(32-image.height)//2))
    assert len(set(canvas.getdata()))<=16
    assert set(canvas.getchannel('A').getdata())=={0,255}
    return canvas


def export_app_icons(export,root=ROOT):
    for key in KEYS:export(build_icon(key,root),'app-icons',key,True,indexed=True)


def patch_manifest(manifest):
    manifest['appMenu']['icons']={key:f'app-icons/{key}.png' for key in KEYS}
    manifest['appMenu']['iconStyle']=STYLE
