"""Blender 4.5: snow-forest product film using actual shared LVGL frames.

Run with Blender --background --python this-file -- --shot 0 --preview.
The enclosure is an appearance approximation, not mechanical CAD.
"""
import argparse
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build/snow-v03421'
parser = argparse.ArgumentParser()
parser.add_argument('--shot', type=int, default=0)
parser.add_argument('--preview', action='store_true')
parser.add_argument('--start', type=int, default=1)
parser.add_argument('--end', type=int)
parser.add_argument('--scale', type=int, default=100)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
SHOT = args.shot
NAMES=['intro','shop','care','egg','scenes','training','fishing','gym','outro']
KIND=NAMES[SHOT]
COUNT=72 if SHOT in (0,8) else 144
args.end=args.end or COUNT
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples = 8
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = args.scale
scene.render.fps = 24
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.frame_start, scene.frame_end = args.start, args.end
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.48,.65,.84,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48
scene.view_settings.view_transform = 'AgX'
scene.render.use_file_extension = True

def material(name, color, rough=.4, metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    return m

metal=material('Champagne anodized aluminium',(.68,.70,.72),.24,.82)
body=material('Graphite sidewall',(.035,.041,.043),.34,.6)
black=material('Polished black bezel',(.009,.012,.014),.17,.25)
cream=material('Ivory ceramic',(.72,.68,.59),.25)
paper=material('Warm paper',(.73,.70,.60),.8)
green=material('Deep green bookcloth',(.035,.10,.078),.85)
clay=material('Terracotta',(.30,.12,.065),.88)
leafmat=material('Living green leaves',(.055,.19,.075),.52)
brass=material('Brushed warm brass',(.43,.25,.085),.28,.8)
coffee=material('Coffee',(.035,.015,.007),.12)

def assign(obj,mat):
    obj.data.materials.append(mat)
    return obj

def bevel(obj,width=.001,segments=3):
    mod=obj.modifiers.new('Soft manufactured edges','BEVEL');mod.width=width;mod.segments=segments
    mod=obj.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return obj

def cube(name,loc,scale,mat,edge=.001):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object;o.name=name;o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    assign(o,mat)
    if edge:bevel(o,edge)
    return o

def cylinder(name,r,depth,loc,mat,vertices=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=loc)
    o=bpy.context.object;o.name=name;assign(o,mat);bevel(o,min(.0006,depth/5))
    for p in o.data.polygons:p.use_smooth=True
    return o

def lathe(name,profile,mat,loc=(0,0,0),n=128):
    verts=[];faces=[]
    for r,z in profile:
        verts.extend((r*math.cos(j*2*math.pi/n),r*math.sin(j*2*math.pi/n),z) for j in range(n))
    for k in range(len(profile)-1):
        for j in range(n):
            a=k*n+j;b=k*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.location=loc;assign(o,mat)
    for p in mesh.polygons:p.use_smooth=True
    return o

def torus(name,major,minor,loc,mat,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=64,minor_segments=12,location=loc,rotation=rot)
    o=bpy.context.object;o.name=name;assign(o,mat)
    for p in o.data.polygons:p.use_smooth=True
    return o

def curve(name,coords,r,mat):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3
    sp=c.splines.new('BEZIER');sp.bezier_points.add(len(coords)-1)
    for p,co in zip(sp.bezier_points,coords):p.co=co;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);scene.collection.objects.link(o);assign(o,mat);return o

def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()

def area(name,loc,energy,color,size,target=(0,0,.02)):
    d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.color=color;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;aim(o,target);return o

# Device: no strap or lugs; proportions and finish based on the saved real photo.
root=bpy.data.objects.new('Photo referenced round device',None);scene.collection.objects.link(root)
root.location=(0,0,.0262);root.rotation_euler=(math.radians(62),0,math.radians(-4))
def local(o):o.parent=root;return o
local(cylinder('Graphite housing',.0278,.008,(0,0,-.004),body))
local(lathe('Champagne rim',[(.027,-.0075),(.028,-.0068),(.028,.0001),(.0277,.0012),(.0264,.0016),(.0259,.0011),(.0259,-.001)],metal))
local(lathe('Gloss black inset bezel',[(.0259,.001),(.0258,.00155),(.0240,.00155),(.0235,.0011)],black))
button=local(cylinder('Small right hand metal button',.002,.002,(.028,.004,-.003),metal,48));button.rotation_euler[1]=math.pi/2
for y in [-.008,.008]:
    notch=local(cube('Case seam detail',(.0277,y,-.004),(.0003,.0018,.0025),black,.0001))

screenmat=bpy.data.materials.new('Actual current LVGL framebuffer');screenmat.use_nodes=True
nt=screenmat.node_tree;nt.nodes.clear()
out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission');em.inputs['Strength'].default_value=1.12
tx=nt.nodes.new('ShaderNodeTexImage');kind='home' if SHOT in (0,8) else KIND
tx.image=bpy.data.images.load(str(BUILD/('ui-'+kind)/'000.png'));tx.image.source='SEQUENCE';tx.interpolation='Closest'
tx.image_user.frame_duration=144;tx.image_user.frame_start=1;tx.image_user.frame_offset=72 if SHOT==8 else 0;tx.image_user.use_auto_refresh=True
nt.links.new(tx.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs['Surface'])
verts=[(0,0,.00165)]+[(.0237*math.cos(i*2*math.pi/192),.0237*math.sin(i*2*math.pi/192),.00165) for i in range(192)]
faces=[(0,i+1,(i+1)%192+1) for i in range(192)]
mesh=bpy.data.meshes.new('Circular display with full framebuffer UV');mesh.from_pydata(verts,[],faces);mesh.uv_layers.new()
for poly in mesh.polygons:
    for li in poly.loop_indices:
        v=mesh.vertices[mesh.loops[li].vertex_index].co
        mesh.uv_layers.active.data[li].uv=(v.x/.0474+.5,v.y/.0474+.5)
o=bpy.data.objects.new('Live 360 pixel display',mesh);scene.collection.objects.link(o);assign(o,screenmat);local(o)

# A winter forest terrace, warm cabin windows and snow-covered evergreens.
# Geometry and procedural materials only; no newly generated bitmap artwork.
import random
rng=random.Random(311+SHOT)
snow=material('Powder snow',(.78,.87,.95),.92)
snow.node_tree.nodes.get('Principled BSDF').inputs['Subsurface Weight'].default_value=.06
ice=material('Blue grey ice',(.19,.36,.48),.22,.12)
pine=material('Evergreen needles',(.019,.067,.060),.94)
bark=material('Dark cedar bark',(.065,.039,.026),.96)
wood=material('Weathered cedar tabletop',(.16,.105,.068),.72)
nodes=wood.node_tree.nodes;links=wood.node_tree.links
noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=6
tex=nodes.new('ShaderNodeTexCoord');mapping=nodes.new('ShaderNodeMapping')
mapping.inputs['Scale'].default_value=(1,38,4)
links.new(tex.outputs['Generated'],mapping.inputs[0]);links.new(mapping.outputs[0],noise.inputs[0])
ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.065,.036,.018,1);ramp.color_ramp.elements[1].color=(.25,.17,.10,1)
links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.0003
links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])

def sphere(name,loc,scale,mat,sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc)
    ob=bpy.context.object;ob.name=name;ob.scale=scale;assign(ob,mat)
    for poly in ob.data.polygons:poly.use_smooth=True
    return ob

def cone(name,loc,radius,depth,mat):
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=radius,radius2=0,depth=depth,location=loc)
    ob=bpy.context.object;ob.name=name;assign(ob,mat)
    for poly in ob.data.polygons:poly.use_smooth=True
    return ob

cube('Snow forest floor',(0,1,-.08),(8,8,.06),snow,.008)
for j in range(6):cube('Cedar terrace board',(0,-.23+j*.09,-.014),(.72,.088,.028),wood,.0018)
# Snow settles along the terrace edges, leaving the device on dry wood.
for j in range(20):
    x=rng.uniform(-.33,.33);y=rng.uniform(.16,.24)
    sphere('Soft snow at back of table',(x,y,.001),(.025+rng.random()*.018,.022,.005),snow)
for side in [-1,1]:
    for j in range(6):sphere('Snow along outer terrace edge',(side*.28,-.20+j*.07,-.001),(.052,.05,.006),snow)

def fir(x,y,h):
    cylinder('Cedar trunk',h*.035,h*.84,(x,y,h*.42-.06),bark,12)
    for k in range(4):
        z=-.025+h*(.24+k*.17);r=h*(.29-k*.046);depth=h*.40
        cone('Evergreen tier',(x,y,z),r,depth,pine)
        cone('Snow cap on evergreen',(x,y,z+depth*.095),r*.85,depth*.81,snow)

for j in range(31):
    fir(-1.65+j*.11,.46+rng.random()*.7,.23+rng.random()*.29)
for x,y,h in [(-.23,.37,.32),(.27,.45,.39),(-.54,.73,.52),(.53,.80,.61)]:fir(x,y,h)
for j in range(12):
    sphere('Snow drift',(-1.1+j*.21,.70+rng.random()*.4,-.031),(.20,.18,.04+rng.random()*.03),snow)

# Distant alpine ridge; a simple silhouette remains soft in the depth of field.
mount=material('Distant glacier',(.28,.43,.55),1)
for j in range(7):cone('Alpine peak',(-1.8+j*.6,2.6,-.12),.59,.88+rng.random()*.4,mount)

# A small wooden cabin provides warm points behind the cold-blue snow.
cabin=material('Cabin timber',(.13,.075,.043),.9)
cube('Distant cabin',(-.35,.80,.038),(.26,.18,.20),cabin,.005)
for side in [-1,1]:
    roof=cube('Cabin roof',(-.35+side*.073,.80,.179),(.18,.23,.017),snow,.004)
    roof.rotation_euler[1]=side*math.radians(32)
warm=bpy.data.materials.new('Warm lit cabin windows');warm.use_nodes=True
wn=warm.node_tree.nodes;wn.clear();wo=wn.new('ShaderNodeOutputMaterial');we=wn.new('ShaderNodeEmission');we.inputs[0].default_value=(1,.39,.095,1);we.inputs[1].default_value=2.2;warm.node_tree.links.new(we.outputs[0],wo.inputs[0])
for x in [-.42,-.32]:
    cube('Amber cabin window',(x,.706,.064),(.034,.002,.044),warm,.0003)
    cube('Window vertical mullion',(x,.704,.064),(.002,.003,.044),bark,0)
    cube('Window horizontal mullion',(x,.704,.064),(.034,.003,.002),bark,0)

# Everyday objects establish scale. A warm mug balances the snowy environment.
lathe('Winter ceramic mug',[(.018,0),(.021,.003),(.021,.038),(.019,.040),(.018,.039),(.017,.006),(.001,.005)],cream,(-.074,.105,.001))
torus('Mug handle',.010,.0023,(-.100,.105,.023),cream,(math.pi/2,0,0))
cylinder('Hot cocoa surface',.0178,.001,(-.074,.105,.033),coffee)
notebook=material('Midnight blue journal',(.018,.056,.085),.87)
cube('Blue travel notebook',(-.112,-.012,.004),(.071,.095,.008),notebook,.0015)
cube('Journal paper',(-.112,-.012,.004),(.069,.093,.005),paper,.0006)
cube('Journal upper cover',(-.112,-.012,.008),(.071,.095,.001),notebook,.0005)

# A compact brass lantern with a warm practical light.
lx,ly=.073,.085
cylinder('Lantern foot',.015,.004,(lx,ly,.002),brass)
cylinder('Lantern upper cap',.014,.003,(lx,ly,.046),brass)
for x in [-.009,.009]:
    for y in [-.009,.009]:cylinder('Lantern frame',.0007,.041,(lx+x,ly+y,.025),brass,12)
cylinder('Lantern warm core',.004,.027,(lx,ly,.025),warm,24)
torus('Lantern carry loop',.009,.0009,(lx,ly,.056),brass,(math.pi/2,0,0))
ld=bpy.data.lights.new('Warm lantern glow','POINT');ld.energy=.20;ld.color=(1,.47,.15);ld.shadow_soft_size=.018
lo=bpy.data.objects.new('Warm lantern glow',ld);scene.collection.objects.link(lo);lo.location=(lx,ly-.006,.026)

if KIND=='fishing':
    cube('Frozen lake beyond terrace',(0,1,-.036),(3,1.3,.007),ice,.001)
    for j in range(8):curve('Fracture in frozen lake',[(.06*j-.24,.48,-.031),(.07*j-.25,.61,-.031),(.08*j-.28,.75,-.031)],.00018,snow)
    curve('Resting fishing rod',[(.11,-.04,.004),(.14,.08,.009),(.18,.25,.019)],.0012,bark)
    curve('Resting fishing line',[(.18,.25,.019),(.22,.43,-.028)],.00012,paper)

# Individually animated snowflakes at several depths. They pass in front of and
# behind the real 3D device; depth of field softens the closest flakes.
flake=material('Airborne white snow',(.90,.96,1),.8)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1)
prototype=bpy.context.object;flake_mesh=prototype.data;assign(prototype,flake)
bpy.data.objects.remove(prototype,do_unlink=True)
for j in range(900):
    ob=bpy.data.objects.new('Falling snow %03d'%j,flake_mesh);scene.collection.objects.link(ob)
    x=rng.uniform(-.18,.18) if j<600 else rng.uniform(-.43,.43)
    y=rng.uniform(-.12,.30) if j<600 else rng.uniform(.30,1.1)
    phase=rng.uniform(0,.49)
    if abs(x)<.039 and y<.045:y+=.20  # keep dense snowfall away from the display
    radius=rng.uniform(.00035,.00105)
    ob.scale=(radius,radius,radius*.72);ob.location=(x,y,0)
    speed=rng.uniform(.032,.070)
    ob.driver_add('location',2).driver.expression=f'.44-((frame/24*{speed:.7f}+{phase:.7f})%.49)'
    ob.driver_add('location',0).driver.expression=f'{x:.7f}+.008*sin(frame/31+{j:.1f})'

area('Cloudy winter sky',(-.15,-.10,.31),6.3,(.74,.85,1),.30)
area('Blue snow bounce',(.21,-.03,.16),2.2,(.48,.69,1),.24)
area('Silver case highlight',(-.065,.12,.19),4.0,(.89,.95,1),.10)
area('Warm terrace reflection',(.13,.12,.12),.85,(1,.64,.31),.08)

camdata=bpy.data.cameras.new('Winter portrait camera');cam=bpy.data.objects.new('Winter portrait camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
camdata.lens=63;camdata.sensor_width=36;camdata.sensor_fit='HORIZONTAL'
focus=bpy.data.objects.new('Device screen focus',None);scene.collection.objects.link(focus);focus.location=(0,-.001,.029)
camdata.dof.use_dof=True;camdata.dof.focus_object=focus;camdata.dof.aperture_fstop=18
distances=[.190,.145,.124,.137,.142,.127,.147,.129,.158]
angles=[(-9,-3),(6,2),(-4,1),(4,-2),(-3,3),(-5,0),(7,2),(-2,3),(-2,5)]
for f in [1,COUNT//2,COUNT]:
    t=(f-1)/(COUNT-1);a=math.radians(angles[SHOT][0]+(angles[SHOT][1]-angles[SHOT][0])*t)
    distance=distances[SHOT]+(.025*t if SHOT==8 else -.007*t)
    cam.location=(math.sin(a)*distance,-math.cos(a)*distance,.031+distance*.54)
    aim(cam,(0,.002,.031));cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
for ob in [cam]:
    if ob.animation_data:
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:kp.interpolation='BEZIER'

scene.render.image_settings.color_mode='RGB';scene.render.image_settings.compression=15
output=BUILD/('render-'+KIND);output.mkdir(exist_ok=True)
scene.render.filepath=str(output/'frame_')
scene.frame_set(min(100,COUNT) if args.preview else args.start)
bpy.ops.wm.save_as_mainfile(filepath=str(BUILD/('shot-'+KIND+'.blend')))
if args.preview:
    scene.render.filepath=str(BUILD/('preview-'+KIND+'.png'));bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
