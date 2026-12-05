# -*- coding: utf-8 -*-
"""Rezervorul de motorina cu pompa electrica si sita ei (X-rez) + filtrul de motorina in sectiune (X-filtru). Blender 5.3 (bpy), Cycles.
Model reconstruit, generic (fara cote de producator): rezervor din plastic taiat in planul y = 0, modulul pompei (flansa, vasul de linistire,
pompa electrica cu rotor si paleta, sita), conducta de tur si conducta de retur; filtrul cu element de hartie plisata, pahar de apa si surub de golire.
Camerele sunt ortografice, drepte (privesc spre +Y), deci montajul lucreaza direct in milimetri (nivelul motorinei se taie la montaj).
  python3 rez.py build                  -> out/rez.blend + out/info.json
  python3 rez.py render <plan> <strat> [pct] [spp]   plan: T (rezervor) | P (modulul pompei, prim-plan) | F (filtru);  strat: plate | fuel | pot | dirty | clean
  python3 rez.py queue [pct]            -> toate straturile in out/
Straturile de lichid sunt masti albe (emisie), cu piesele fixe pe holdout; culoarea se pune la montaj."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import lib, scene
from lib import srgb

OUT = os.path.join(HERE, 'out')
PX = -120.0                                   # axa modulului pompei
FX = 1000.0                                   # filtrul sta la x = FX, departe de rezervor
SHOTS = {'T': dict(c=(20.0, 135.0), w=820.0, res=(1640, 1040)), 'P': dict(c=(PX + 12.0, 150.0), w=360.0, res=(1320, 1144)), 'F': dict(c=(FX, 78.0), w=330.0, res=(1188, 1080))}


def rr(x0, x1, z0, z1, r, n=8):
    return lib.rounded_rect(x0, x1, z0, z1, r, n)


def emit(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); e.inputs[1].default_value = 1.0
    o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); return m


def shell_rev(name, ro, ri, z0, z1, bot, c, center, top=0.0):
    """pahar de revolutie: perete ro/ri, fund de grosime bot, capac de grosime top (0 = deschis)."""
    prof = [(0.0, z0), (ro, z0), (ro, z1), (ri if top == 0 else 0.0, z1)]
    if top == 0: prof += [(ri, z0 + bot), (0.0, z0 + bot)]
    else: prof += [(0.0, z1 - top), (ri, z1 - top), (ri, z0 + bot), (0.0, z0 + bot)]
    return lib.revolve(name, prof, 72, c, 'Z', center)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(OUT, exist_ok=True)
    scene.render_settings(samples=40, w=1640, h=1040)
    S = lib.coll('static'); FU = lib.coll('fuel'); PO = lib.coll('pot'); FS = lib.coll('fstatic'); FD = lib.coll('dirty'); FC = lib.coll('clean')
    M = dict(
        tank=lib.mat_plastic('tank', srgb(0x1b1d21), 0.42, bump=(0.9, 0.05)), tank_s=lib.mat_section('tank_s', srgb(0x2a2e35), srgb(0x6b7480), period=5.0, width=0.18),
        pot=lib.mat_plastic('potm', srgb(0xcfd3d6), 0.5), pot_s=lib.mat_section('pot_s', srgb(0xe2e5e8), srgb(0x8a9199), period=4.0, width=0.16),
        alu=lib.mat_metal('alu', srgb(0xb9bec4), 0.32), alu_s=lib.mat_section('alu_s', srgb(0xc9cdd2), srgb(0x5d646d), period=3.0),
        steel=lib.mat_metal('steel', srgb(0x8d939b), 0.28), cu=lib.mat_metal('cu', srgb(0xb8692e), 0.38), dark=lib.mat_metal('darkm', srgb(0x30343a), 0.45),
        blk=lib.mat_plastic('blk', srgb(0x121316), 0.5), blk_s=lib.mat_section('blk_s', srgb(0x23262b), srgb(0x5d646d), period=3.2),
        sock=lib.mat_plastic('sock', srgb(0xe8e2cf), 0.85, bump=(6.0, 0.6)), wht=lib.mat_plastic('wht', srgb(0xf0f0ec), 0.4),
        paper=lib.mat_plastic('paper', srgb(0xd8c48e), 0.9, bump=(3.0, 0.5)), can=lib.mat_metal('can', srgb(0x23415f), 0.36, metal=0.6),
        can_s=lib.mat_section('can_s', srgb(0x8f96a0), srgb(0x4a5059), period=2.6), e=emit('emit'))
    cut = lambda ob, sec: scene.section_cut(ob, 'y', 0.0, +1, sec)
    def fin(ob, mat, sec=None, sm=True):
        ob.data.materials.clear(); ob.data.materials.append(mat)
        if sec is not None: cut(ob, sec)
        if sm: lib.smooth(ob)
        return ob

    # ---------------------------------------------------------------- rezervorul
    o = lib.extrude('tank', rr(-290, 330, 0, 230, 42), -150, 150, 'XZ', S)
    i = lib.extrude('tank_i', rr(-285, 325, 5, 225, 38), -145, 145, 'XZ')
    h = lib.cyl('tank_h', (PX, 0, 215), (PX, 0, 240), 56)                      # gura modulului
    lib.bool_many(o, [i, h]); fin(o, M['tank'], M['tank_s'])
    for x in (-200, 60, 250):                                                   # nervuri pe fund
        fin(lib.box('rib%d' % x, x - 3, x + 3, 6, 140, 5, 16, S), M['tank'], sm=False)
    fin(lib.extrude('fuelT', rr(-285, 325, 5, 225, 38), 0.5, 145, 'XZ', FU), M['e'], sm=False)
    # modulul pompei
    fin(lib.revolve('flange', [(0, 228), (66, 228), (66, 236), (60, 242), (0, 242)], 72, S, 'Z', (PX, 0, 0)), M['blk'], M['blk_s'])
    fin(lib.torus('lock', (PX, 0, 229), (0, 0, 1), 66, 4.5, c=S), M['steel'], M['alu_s'])
    fin(shell_rev('potb', 58, 54.5, 7, 150, 4, S, (PX, 0, 0)), M['pot'], M['pot_s'])
    for dx in (-44, 44):
        fin(lib.cyl('rod%d' % dx, (PX + dx, 26, 150), (PX + dx, 26, 228), 3.2, c=S), M['steel'])
        fin(lib.spring('spr%d' % dx, 150, 228, 228, 6.5, 0.9, 9, c=S), M['steel']).location = (PX + dx, 26, 0)
    # pompa electrica: carcasa, magneti, rotor cu colector, ax, paleta, capace
    fin(shell_rev('pbody', 21, 19, 30, 128, 0.0, S, (PX, 0, 0)), M['alu'], M['alu_s'])
    fin(lib.revolve('pmag', [(15.2, 56), (19, 56), (19, 108), (15.2, 108)], 72, S, 'Z', (PX, 0, 0)), M['dark'], M['blk_s'])
    fin(lib.cyl('prot', (PX, 0, 58), (PX, 0, 106), 13.6, c=S), M['cu'])
    fin(lib.cyl('pcol', (PX, 0, 108), (PX, 0, 116), 7.0, c=S), M['cu'])
    fin(lib.cyl('pshaft', (PX, 0, 34), (PX, 0, 122), 2.6, c=S), M['steel'])
    fin(lib.revolve('pimp', [(3, 38), (16.5, 38), (16.5, 45), (3, 45)], 72, S, 'Z', (PX, 0, 0)), M['wht'], M['pot_s'])
    fin(lib.revolve('pbot', [(6, 30), (21, 30), (21, 37), (18, 37), (18, 33.5), (6, 33.5)], 72, S, 'Z', (PX, 0, 0)), M['blk'], M['blk_s'])
    fin(lib.revolve('ptop', [(5, 118), (19, 118), (19, 124), (21, 124), (21, 128), (9, 128), (9, 136), (5, 136)], 72, S, 'Z', (PX, 0, 0)), M['blk'], M['blk_s'])
    fin(lib.revolve('pin', [(5, 16), (8, 16), (8, 30), (5, 30)], 48, S, 'Z', (PX, 0, 0)), M['blk'], M['blk_s'])
    # sita de pe fundul vasului (aspiratia pompei)
    fin(lib.extrude('sock', rr(PX - 48, PX + 48, 9.5, 17, 3.6), 0.0, 34, 'XZ', S), M['sock'], sm=False)
    # conducta de tur (de la pompa, prin flansa, spre motor) si conducta de retur (din motor, in vas)
    def pipe(name, pts, ro, ri, c, mat, sec):
        a = lib.tube(name, pts, ro, 28, c); b = lib.tube(name + '_i', [pts[0] + Vector((0, 0, -3)) if k == 0 else p for k, p in enumerate(pts)], ri, 20)
        lib.apply_bool(a, b); lib.remove(b); return fin(a, mat, sec)
    tur = [Vector(p) for p in lib.fillet_path([(PX, 0, 132), (PX, 0, 268), (430, 0, 268)], 14)]
    ret = [Vector(p) for p in lib.fillet_path([(430, 0, 296), (PX + 34, 0, 296), (PX + 34, 0, 120)], 14)]
    pipe('tur', tur, 6.5, 4.6, S, M['blk'], M['blk_s']); pipe('ret', ret, 5.6, 3.9, S, M['blk'], M['blk_s'])
    fin(lib.box('conn', PX - 52, PX - 28, 0, 22, 242, 262, S), M['blk'], sm=False)
    # lichidul din vas, din pompa si din conducta de tur (o singura masca)
    fin(lib.revolve('fpot', [(0, 11), (54.5, 11), (54.5, 146), (0, 146)], 72, PO, 'Z', (PX, 0, 0)), M['e'], sm=False)
    fin(lib.tube('ftur', tur, 4.6, 16, PO), M['e'], sm=False); fin(lib.tube('fret', ret, 3.9, 16, PO), M['e'], sm=False)
    for ob in list(PO.objects): scene.section_cut(ob, 'y', 0.5, +1, None)

    # ---------------------------------------------------------------- filtrul de motorina
    C = (FX, 0, 0)
    fin(shell_rev('fcan', 46, 43, 14, 128, 3.0, FS, C), M['can'], M['can_s'])
    fin(lib.revolve('fbowl', [(0, 0), (30, 0), (46, 14), (43, 17), (30, 5), (0, 5)], 72, FS, 'Z', C), M['can'], M['can_s'])
    fin(lib.revolve('fdrain', [(0, -12), (9, -12), (9, -6), (5, -6), (5, 0), (0, 0)], 32, FS, 'Z', C), M['blk'], M['blk_s'])
    fin(lib.revolve('fpaper', [(15, 36), (36, 36), (36, 112), (15, 112)], 96, FS, 'Z', C), M['paper'], M['paper'])
    for z0, z1 in ((30, 36), (112, 118)):
        fin(lib.revolve('fcap%d' % z0, [(11 if z0 > 100 else 0, z0), (37.5, z0), (37.5, z1), (11 if z0 > 100 else 0, z1)], 72, FS, 'Z', C), M['blk'], M['blk_s'])
    fin(lib.revolve('fcore', [(11, 36), (13, 36), (13, 128), (11, 128)], 48, FS, 'Z', C), M['steel'], M['alu_s'])
    hd = lib.extrude('fhead', rr(FX - 62, FX + 62, 128, 166, 6), -40, 40, 'XZ', FS)
    cs = [lib.cyl('c1', (FX - 70, 0, 150), (FX - 30, 0, 150), 5.5), lib.cyl('c2', (FX - 30, 0, 156), (FX - 30, 0, 120), 5.5), lib.cyl('c3', (FX, 0, 120), (FX, 0, 150), 9.0),
          lib.cyl('c4', (FX, 0, 150), (FX + 70, 0, 150), 5.5)]
    lib.bool_many(hd, cs); fin(hd, M['alu'], M['alu_s'], sm=False)
    for s, nm in ((-1, 'fin'), (1, 'fout')):
        pts = [Vector((FX + s * 60, 0, 150)), Vector((FX + s * 160, 0, 150))]
        pipe(nm, pts if s > 0 else pts[::-1], 8.0, 5.5, FS, M['blk'], M['blk_s'])
    # mastile: partea murdara (intrare, in jurul hartiei, paharul) si partea curata (miezul, iesirea)
    d = lib.revolve('fd', [(0, 5.5), (30, 5.5), (43, 17), (43, 128), (0, 128)], 72, FD, 'Z', C)
    d2 = [lib.cyl('d1', (FX - 160, 0, 150), (FX - 30, 0, 150), 5.5, c=FD), lib.cyl('d2', (FX - 30, 0, 156), (FX - 30, 0, 126), 5.5, c=FD)]
    for ob in [d] + d2: fin(ob, M['e'], sm=False)
    cl = [lib.cyl('k1', (FX, 0, 36), (FX, 0, 150), 11.0, c=FC), lib.cyl('k2', (FX, 0, 150), (FX + 160, 0, 150), 5.5, c=FC)]
    for ob in cl: fin(ob, M['e'], sm=False)
    for ob in list(FD.objects) + list(FC.objects): scene.section_cut(ob, 'y', 0.5, +1, None)

    # ---------------------------------------------------------------- camerele (ortografice, drepte) si informatiile pentru montaj
    info = {}
    for k, s in SHOTS.items():
        cd = bpy.data.cameras.new('CAM_' + k); cd.type = 'ORTHO'; cd.ortho_scale = s['w']; cd.clip_start = 10; cd.clip_end = 6000
        co = bpy.data.objects.new('CAM_' + k, cd); bpy.context.scene.collection.objects.link(co)
        co.location = (s['c'][0], -2500.0, s['c'][1]); co.rotation_euler = (math.pi / 2, 0, 0); co['yaw'] = 0.0
        info[k] = dict(cx=s['c'][0], cz=s['c'][1], w=s['w'], res=s['res'])
    info['T'].update(px=PX, tank=[-285, 325, 5, 225], pot=[PX - 54.5, PX + 54.5, 11, 146], tur=[list(p) for p in tur], ret=[list(p) for p in ret], sock=[PX - 48, PX + 48, 9.5, 17])
    info['P'].update(px=PX, pot=[PX - 54.5, PX + 54.5, 11, 146], sock=[PX - 48, PX + 48, 9.5, 17])
    info['F'].update(fx=FX, paper=[15, 36, 36, 112], can=[43, 17, 128], inl=[FX - 160, 150], out=[FX + 160, 150])
    json.dump(info, open(os.path.join(OUT, 'info.json'), 'w'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'rez.blend')); print('saved', len(bpy.data.objects), 'objects')


LAY = {'T': dict(plate=(['static'], []), fuel=(['fuel'], ['static']), pot=(['pot'], ['static'])),
       'P': dict(plate=(['static'], []), fuel=(['fuel'], ['static']), pot=(['pot'], ['static'])),
       'F': dict(plate=(['fstatic'], []), dirty=(['dirty'], ['fstatic']), clean=(['clean'], ['fstatic']))}


def render(shot, layer, pct=100, spp=None):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'rez.blend'))
    sc = bpy.context.scene; vis, hold = LAY[shot][layer]
    for lc in sc.view_layers[0].layer_collection.children:
        lc.exclude = lc.name not in vis + hold; lc.holdout = lc.name in hold
    sc.camera = bpy.data.objects['CAM_' + shot]; scene.world_studio(0.0); scene.sun_lights(0.0)
    sc.render.resolution_x, sc.render.resolution_y = SHOTS[shot]['res']; sc.render.resolution_percentage = pct
    mask = layer != 'plate'
    sc.cycles.samples = spp or (8 if mask else 40); sc.view_settings.view_transform = 'Standard' if mask else 'AgX'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    sc.render.filepath = os.path.join(OUT, '%s_%s.png' % (shot, layer)); bpy.ops.render.render(write_still=True); print('DONE', shot, layer, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'build': build()
    elif a[0] == 'render': render(a[1], a[2], int(a[3]) if len(a) > 3 else 100, int(a[4]) if len(a) > 4 else None)
    elif a[0] == 'queue':
        for s in LAY:
            for l in LAY[s]:
                if not os.path.exists(os.path.join(OUT, '%s_%s.png' % (s, l))): render(s, l, int(a[1]) if len(a) > 1 else 100)
