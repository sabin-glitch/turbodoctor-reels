# -*- coding: utf-8 -*-
"""rl.py spec.json  — randează grupuri de obiecte ca straturi separate (fundal transparent), din aceeași cameră.
spec: blend, cam, res [w,h], pct, spp, frame?, out (dosar), view_layer?, setup? {path, module, call, args}, groups [{name, obj [modele fnmatch], not?}], only? [nume]
"""
import bpy, sys, json, time, fnmatch, os
spec = json.load(open(sys.argv[-1]))
bpy.ops.wm.open_mainfile(filepath=spec['blend'])
sc = bpy.context.scene
if spec.get('setup'):
    s = spec['setup']; sys.path.insert(0, s['path'])
    mod = __import__(s['module']); getattr(mod, s['call'])(*s.get('args', []))
if spec.get('view_layer'):
    for vl in sc.view_layers: vl.use = (vl.name == spec['view_layer'])
sc.camera = bpy.data.objects[spec['cam']]
r = sc.render; r.engine = 'CYCLES'
r.resolution_x, r.resolution_y = spec['res']; r.resolution_percentage = spec.get('pct', 100)
r.film_transparent = True; r.use_border = False; r.use_motion_blur = False
if spec.get('border'):
    x0, y0, x1, y1 = spec['border']; r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
cy = sc.cycles; cy.device = 'CPU'; cy.samples = spec.get('spp', 24); cy.use_denoising = True
if 'frame' in spec: sc.frame_set(spec['frame'])
if spec.get('vt'): sc.view_settings.view_transform = spec['vt']
for c in bpy.data.collections: c.hide_render = False
obs = [o for o in bpy.data.objects if o.type not in ('CAMERA', 'LIGHT', 'EMPTY')]
def match(n, pats): return any(fnmatch.fnmatchcase(n, p) for p in pats)
os.makedirs(spec['out'], exist_ok=True)
for g in spec['groups']:
    if spec.get('only') and g['name'] not in spec['only']: continue
    out = os.path.join(spec['out'], g['name'] + '.png')
    if os.path.exists(out) and not spec.get('force'): print('exists', out); continue
    n = 0
    for o in obs:
        on = match(o.name, g['obj']) and not match(o.name, g.get('not', []))
        o.hide_render = not on; o.is_holdout = on and match(o.name, g.get('hold', []))
        n += on
    for o in obs:   # obiecte-mască: taie din imagine, fără să apară
        if match(o.name, g.get('holdout', [])): o.hide_render = False; o.is_holdout = True
    t = time.time()
    if g.get('frames'):
        for f in g['frames']:
            fo = os.path.join(spec['out'], '%s_%03d.png' % (g['name'], f))
            if os.path.exists(fo): continue
            sc.frame_set(f); r.filepath = fo; bpy.ops.render.render(write_still=True)
    else:
        r.filepath = out; bpy.ops.render.render(write_still=True)
    print('DONE', g['name'], n, 'obiecte', '%.0fs' % (time.time() - t), flush=True)
