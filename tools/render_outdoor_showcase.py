"""Blender 4.5: render real LVGL animation into a photo-referenced device.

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
BUILD = ROOT / 'build/outdoor-v03420'
parser = argparse.ArgumentParser()
parser.add_argument('--shot', type=int, default=0)
parser.add_argument('--preview', action='store_true')
parser.add_argument('--start', type=int, default=1)
parser.add_argument('--end', type=int, default=144)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
SHOT = args.shot
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.eevee.taa_render_samples = 8
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.frame_start, scene.frame_end = args.start, args.end
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.64,.77,.88,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.32
scene.view_settings.view_transform = 'AgX'
scene.render.use_file_extension = True

def material(name, color, rough=.4, metal=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    return m

metal=material('Champagne anodized aluminium',(.68,.62,.48),.24,.82)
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
tx=nt.nodes.new('ShaderNodeTexImage');kind=['shop','care','egg','scenes','training','fishing','gym'][SHOT]
tx.image=bpy.data.images.load(str(BUILD/('ui-'+kind)/'000.png'));tx.image.source='SEQUENCE';tx.interpolation='Closest'
tx.image_user.frame_duration=144;tx.image_user.frame_start=1;tx.image_user.use_auto_refresh=True
nt.links.new(tx.outputs['Color'],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs['Surface'])
verts=[(0,0,.00165)]+[(.0237*math.cos(i*2*math.pi/192),.0237*math.sin(i*2*math.pi/192),.00165) for i in range(192)]
faces=[(0,i+1,(i+1)%192+1) for i in range(192)]
mesh=bpy.data.meshes.new('Circular display with full framebuffer UV');mesh.from_pydata(verts,[],faces);mesh.uv_layers.new()
for poly in mesh.polygons:
    for li in poly.loop_indices:
        v=mesh.vertices[mesh.loops[li].vertex_index].co
        mesh.uv_layers.active.data[li].uv=(v.x/.0474+.5,v.y/.0474+.5)
o=bpy.data.objects.new('Live 360 pixel display',mesh);scene.collection.objects.link(o);assign(o,screenmat);local(o)


# Outdoor settings, modelled geometry and physically lit materials.
# Existing project albedo is reused; no newly generated raster artwork.
wood=material('Pale outdoor oak',(.45,.30,.17),.65)
n=wood.node_tree.nodes;l=wood.node_tree.links;bs=n.get('Principled BSDF')
im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(ROOT/'assets/source/lifestyle-v03328/oak.png'))
uv=n.new('ShaderNodeTexCoord');mapping=n.new('ShaderNodeMapping');mapping.inputs['Scale'].default_value=(3,1.1,1)
l.new(uv.outputs['Generated'],mapping.inputs[0]);l.new(mapping.outputs[0],im.inputs[0]);l.new(im.outputs['Color'],bs.inputs['Base Color'])
bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.00035;l.new(im.outputs['Color'],bump.inputs['Height']);l.new(bump.outputs[0],bs.inputs['Normal'])
stone=material('Warm weathered stone',(.105,.135,.095),.94)
ns=stone.node_tree.nodes;ls=stone.node_tree.links;ps=ns.get('Principled BSDF');noise=ns.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=110;noise.inputs['Detail'].default_value=3
b=ns.new('ShaderNodeBump');b.inputs['Strength'].default_value=.3;b.inputs['Distance'].default_value=.001;ls.new(noise.outputs['Fac'],b.inputs['Height']);ls.new(b.outputs[0],ps.inputs['Normal'])
cloth=material('Natural linen',(.56,.55,.41),.98)
ground=material('Woodland ground',(.09,.135,.064),1)
bark=material('Tree bark',(.085,.055,.031),.97)
moss=material('Cushion moss',(.15,.26,.085),.93)
watermat=material('Lake water',(.09,.25,.23),.19,.2)
wn=watermat.node_tree.nodes;wl=watermat.node_tree.links;wbs=wn.get('Principled BSDF');wno=wn.new('ShaderNodeTexNoise');wno.inputs['Scale'].default_value=30;wno.inputs['Detail'].default_value=2;wbu=wn.new('ShaderNodeBump');wbu.inputs['Strength'].default_value=.22;wbu.inputs['Distance'].default_value=.005;wl.new(wno.outputs['Fac'],wbu.inputs['Height']);wl.new(wbu.outputs[0],wbs.inputs['Normal'])
# A restrained backdrop keeps screen and enclosure dominant in the frame.
cube('Ground plane',(0,.25,-.065),(4,4,.03),ground,.003)
if SHOT in (3,4,6):
    cube('Mossy stone ledge',(0,0,-.013),(.66,.46,.026),stone,.009)
else:
    for j in range(6):cube('Deck board',(0,-.23+j*.09,-.014),(.72,.088,.028),wood,.002)
if SHOT==5:
    cube('Water beyond the dock',(0,.8,-.040),(3,1.3,.005),watermat,.001)

# Background treeline. Leaves are actual geometry; wind subtly changes silhouette.
import random
random.seed(21+SHOT)
for j in range(20):
    x=-1.8+j*.19;y=.55+random.random()*.65;h=.18+random.random()*.21
    cylinder('Distant tree trunk',.012,h,(x,y,h/2-.06),bark,12)
    crownmat=material('Foliage %02d'%j,(.045+random.random()*.06,.13+random.random()*.11,.045+random.random()*.06),.95)
    for k in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.13+random.random()*.09,location=(x+random.uniform(-.05,.05),y,h-.07+k*.055))
        o=bpy.context.object;o.name='Soft distant foliage';o.scale=(1,1,.9);assign(o,crownmat)
        for f,delta in [(1,-.015),(72,.015),(144,-.01)]:o.location.x=x+delta; o.keyframe_insert('location',frame=f)

# Nearby ferns and reeds supply depth without covering the display.
def fern(x,y,z=0,scale=1):
    for j in range(6):
        a=j*2.399;h=(.035+(j%3)*.012)*scale
        end=Vector((x+math.cos(a)*.045*scale,y+math.sin(a)*.045*scale,z+h))
        start=Vector((x,y,z));curve('Fern stem',[start,(start+end)/2+Vector((0,0,.012*scale)),end],.00035*scale,leafmat)
        for k in range(2,7):
            u=k/7;mid=start.lerp(end,u)+Vector((0,0,.01*scale*math.sin(u*math.pi)))
            for sign in [-1,1]:
                side=Vector((-math.sin(a)*sign,math.cos(a)*sign,0));tip=mid+side*(.009*(1-u)+.004)*scale+Vector((0,.001,.001))
                edge=Vector((math.cos(a),math.sin(a),0))*.0028*scale
                me=bpy.data.meshes.new('Fern leaflet');me.from_pydata([mid,mid+side*.004*scale+edge,tip,mid+side*.004*scale-edge],[],[(0,1,2,3)])
                ob=bpy.data.objects.new('Fern leaflet',me);scene.collection.objects.link(ob);assign(ob,leafmat)
                for f,v in [(1,-.018),(72,.018),(144,-.015)]:ob.rotation_euler[1]=v;ob.keyframe_insert('rotation_euler',frame=f)
for x,y,z,scale in [(-.12,.12,0,1.6),(.14,.17,0,1.8),(-.19,.22,0,2.2)]:fern(x,y,z,scale)

# Small everyday objects establish plausible outdoor places, without turning it
# into a watch or adding an invented strap to the photo-referenced device.
if SHOT in (0,1,2):
    notebookmat=material('Sage journal',(.16,.26,.20),.86)
    cube('Pocket notebook',(-.094,.025,.005),(.080,.112,.010),notebookmat,.002)
    cube('Notebook paper edges',(-.094,.025,.0055),(.077,.108,.007),paper,.0008)
    cube('Notebook cover',(-.094,.025,.010),(.080,.112,.001),notebookmat,.0008)
    cube('Folded linen',(.098,.034,.002),(.085,.10,.004),cloth,.002)
    lathe('Outdoor ceramic cup',[(.018,0),(.021,.003),(.021,.038),(.019,.040),(.018,.039),(.017,.006),(.001,.005)],cream,(.097,.076,.004))
    cylinder('Tea surface',.0178,.001,(.097,.076,.036),material('Amber tea',(.11,.055,.015),.12))
    torus('Cup handle',.010,.0023,(.123,.076,.025),cream,(math.pi/2,0,0))
elif SHOT in (3,4):
    for j in range(18):
        a=j*2.399;x=math.cos(a)*(.07+j*.004);y=.06+math.sin(a)*.045
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.008,location=(x,y,-.001))
        o=bpy.context.object;o.scale=(1.4,.9,.4);assign(o,moss if j%3 else stone)
elif SHOT==5:
    for j in range(12):
        x=.10+(j%3)*.014;y=.18+(j//3)*.035;h=.10+(j%4)*.014
        curve('Waterside reed',[(x,y,-.03),(x+.009,y+.012,h*.5),(x+.018,y+.025,h)],.0006,leafmat)
    line=material('Fishing line',(.52,.55,.48),.6)
    curve('Resting fishing rod',[(-.13,.02,.008),(-.12,.14,.012),(-.10,.28,.025)],.0014,bark)
    curve('Fine fishing line',[(-.10,.28,.025),(-.06,.42,-.023)],.00015,line)
else:
    cube('Forest green journal',(-.10,.032,.007),(.082,.118,.014),green,.002)
    for j in range(3):
        cylinder('Small terrace pebble',.011+j*.002,.005,(.10+j*.021,.035+j*.028,.002),stone,12)

# Broad daylight, shaped by nearby leaves. Warm the final challenge chapter.
area('Large sky key',(-.16,-.08,.29),8.5 if SHOT!=6 else 6.5,(1,.91,.72) if SHOT!=6 else (1,.72,.44),.23)
area('Soft open-sky fill',(.20,.04,.22),3.8,(.63,.80,1),.22)
area('Rim reflection strip',(-.08,.13,.18),4.2,(1,.96,.83),.11)
sun_data=bpy.data.lights.new('Afternoon sun','SUN');sun_data.energy=1.0 if SHOT!=6 else .7;sun_data.angle=math.radians(4)
sun=bpy.data.objects.new('Afternoon sun',sun_data);scene.collection.objects.link(sun);sun.rotation_euler=(math.radians(24),math.radians(-18),math.radians(-28))

camdata=bpy.data.cameras.new('Outdoor portrait camera');cam=bpy.data.objects.new('Outdoor portrait camera',camdata);scene.collection.objects.link(cam);scene.camera=cam
camdata.lens=63;camdata.sensor_width=36;camdata.sensor_fit='HORIZONTAL'
focus=bpy.data.objects.new('Screen focus',None);scene.collection.objects.link(focus);focus.location=(0,-.001,.029)
camdata.dof.use_dof=True;camdata.dof.focus_object=focus;camdata.dof.aperture_fstop=14
for f in [1,72,144]:
    t=(f-1)/143;start=[-5,5,-4,6,-6,5,-4][SHOT];angle=math.radians(start+(7 if start<0 else -7)*t)
    distance=.155-.006*t
    cam.location=(math.sin(angle)*distance,-math.cos(angle)*distance,.115-.004*t)
    aim(cam,(0,.002,.031));cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
# Capture camera-space screen position for QA; no arbitrary pasted screen layer.
scene.render.image_settings.color_mode='RGB';scene.render.image_settings.compression=20
scene.render.film_transparent=False
output=BUILD/('render-'+kind);output.mkdir(exist_ok=True)
scene.render.filepath=str(output/'frame_')
scene.frame_set(80 if args.preview else args.start)
bpy.ops.wm.save_as_mainfile(filepath=str(BUILD/('shot-'+kind+'.blend')))
if args.preview:
    scene.render.filepath=str(BUILD/('preview-'+kind+'.png'));bpy.ops.render.render(write_still=True)
else:bpy.ops.render.render(animation=True)
