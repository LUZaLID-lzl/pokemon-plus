"""Render clean winter-cover plates from the film's existing care-shot scene.

Blender --background --python tools/render_snow_cover.py
Requires the snow-film capture and care-shot build assets.
"""
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build/snow-v03421'
bpy.ops.wm.open_mainfile(filepath=str(BUILD / 'shot-care.blend'))
scene = bpy.context.scene
scene.frame_set(100)
scene.camera.data.lens = 58
scene.camera.data.shift_y = .04
texture = next(n for n in bpy.data.materials['Actual current LVGL framebuffer'].node_tree.nodes
               if n.type == 'TEX_IMAGE')
texture.image = bpy.data.images.load(str(BUILD / 'ui-home/070.png'), check_existing=False)
texture.image.source = 'FILE'
scene.eevee.taa_render_samples = 64
scene.render.resolution_percentage = 100
for name, width, height in [('3x4', 1440, 1920), ('9x16', 1080, 1920)]:
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.filepath = str(BUILD / f'cover-plate-{name}.png')
    bpy.ops.render.render(write_still=True)
