# -*- coding: utf-8 -*-
"""Plansa "RP": rampa comuna cu senzorul de presiune, regulatorul, conductele si injectoarele, din modelul motorului (blender_motor4/out/motor4.blend,
ramura claude/motor-4-cilindri). Camera noua, ortografica, landscape, pe stratul A_motor (sectiunea longitudinala).
  python3 rampa.py <motor4_dir> <out_dir> [pct] [spp]   ->  rp.png + rp.json (puncte normalizate pe plansa)"""
import sys, os, json, math
MD, OUT = sys.argv[1], sys.argv[2]; pct = int(sys.argv[3]) if len(sys.argv) > 3 else 100; spp = int(sys.argv[4]) if len(sys.argv) > 4 else 24
sys.path.insert(0, MD)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import render as R

bpy.ops.wm.open_mainfile(filepath=os.path.join(MD, 'out', 'motor4.blend'))
sc = bpy.context.scene; R.setup_shot('A_motor', spp, pct)
cd = bpy.data.cameras.new('CAM_RP'); cd.type = 'ORTHO'; cd.ortho_scale = 560.0; cd.clip_start = 10; cd.clip_end = 8000
co = bpy.data.objects.new('CAM_RP', cd); sc.collection.objects.link(co)
yaw, pitch = math.radians(0.0), math.radians(9.0)
d = Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), -math.sin(pitch)))
co.location = Vector((-2.0, 0.0, 372.0)) - d * 2500.0; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
sc.render.resolution_x, sc.render.resolution_y = 2000, 1100
R.goto(sc, 0.0); sc.render.filepath = os.path.join(OUT, 'rp.png'); bpy.context.view_layer.update()
def P(x, y, z):
    v = world_to_camera_view(sc, co, Vector((x, y, z))); return [round(v.x, 5), round(1.0 - v.y, 5)]
pts = dict(rail0=P(-193, 0, 420), rail1=P(183, 0, 420), rail=P(0, 0, 420), senzor=P(-216, 0, 432), regulator=P(208, 0, 434), pompa=P(-178, -56, 300),
           mm=abs(P(100, 0, 420)[0] - P(0, 0, 420)[0]) / 100.0)
for i, x in enumerate((-158, -70, 18, 106)):
    pts['line%d' % (i + 1)] = [P(x, 0, 408), P(x, 0, 330)]; pts['inj%d' % (i + 1)] = P(x + 40, 0, 392); pts['injc%d' % (i + 1)] = P(x + 40, 0, 300)
json.dump(dict(pts=pts, res=[2000, 1100]), open(os.path.join(OUT, 'rp.json'), 'w'))
bpy.ops.render.render(write_still=True); print('DONE rp', flush=True)
