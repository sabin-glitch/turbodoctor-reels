"""Turbo Doctor - the AdBlue (SCR) parts in Blender: the dosing injector, the AdBlue tank with its delivery unit, the NOx sensor.

Units: 1 BU = 1 mm. Every part is built twice, cut by the plane y = 0: the back half (y >= 0) goes in collection <part>, the front half
in <part>_front. Exterior = both, section = the back half only (the camera looks from the -Y side). Internal pieces have no front half.

  python adblue.py build inj|tank|nox          -> out/<part>.blend
  python adblue.py shot <part> <shot> [spp] [pct] [out]     (shots: SHOTS below; RGBA PNG, transparent film)
  python adblue.py shots <part> [shot ...]     -> every shot of a part not yet on disk (out/<part>_<shot>.png)
  python adblue.py info <part>                 -> out/<part>_info.json (camera matrices + 2D anchors for the labels)
"""
import bpy, bmesh, math, json, os, sys, time, random
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from kit import *
from kit import _p

OUT = os.environ.get('ADB_OUT', os.path.join(HERE, 'out'))
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920


# =========================================================================== generic helpers
def rz(name, prof, segs=96):
    """(r, z) closed polygon revolved around Z."""
    return revolve_z(name, prof, segs=segs)


def ringz(name, r0, r1, z0, z1, segs=96, x=0.0, y=0.0):
    ob = rz(name, [(r0, z0), (r1, z0), (r1, z1), (r0, z1)], segs)
    if x or y: ob.data.transform(Matrix.Translation((x, y, 0.0)))
    return ob


def tz(ob, v):
    ob.data.transform(Matrix.Translation(Vector(v))); return ob


def rotz(ob, ang, about=(0, 0, 0)):
    a = Vector(about)
    ob.data.transform(Matrix.Translation(a) @ Matrix.Rotation(ang, 4, 'Z') @ Matrix.Translation(-a)); return ob


def arc_z(name, prof, a0, a1, segs=48):
    """(r, z) closed polygon revolved around Z from angle a0 to a1 (radians), with flat end caps."""
    n = len(prof); V = []; F = []
    for k in range(segs + 1):
        a = a0 + (a1 - a0) * k / segs; ca, sa = math.cos(a), math.sin(a)
        for r, z in prof: V.append((r * ca, r * sa, z))
    for k in range(segs):
        for i in range(n):
            j = (i + 1) % n
            F.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
    F.append(list(range(n))[::-1]); F.append([segs * n + i for i in range(n)])
    return mesh_obj(name, V, F)


def tube_path(name, pts, r_out, r_in=0.0, segs=40):
    o = sweep(name, pts, [r_out] * len(pts), segs=segs)
    if r_in > 0:
        P = [Vector(p) for p in pts]
        e0 = P[0] - (P[1] - P[0]).normalized() * 0.4; e1 = P[-1] + (P[-1] - P[-2]).normalized() * 0.4
        c = sweep(name + '_c', [tuple(e0)] + pts + [tuple(e1)], [r_in] * (len(pts) + 2), segs=segs)
        apply_bool(o, c); bpy.data.objects.remove(c, do_unlink=True)
    return o


def bend_path(p0, d0, L0, R, d1, L1, n=10):
    """straight L0 along d0, a bend of radius R turning to d1, straight L1."""
    p0, d0, d1 = Vector(p0), Vector(d0).normalized(), Vector(d1).normalized()
    pts = [p0, p0 + d0 * L0]
    ax = d0.cross(d1); ang = d0.angle(d1)
    ctr = pts[-1] + (ax.cross(d0)).normalized() * R
    for k in range(1, n + 1):
        q = Matrix.Rotation(ang * k / n, 3, ax) @ (pts[1] - ctr)
        pts.append(ctr + q)
    pts.append(pts[-1] + d1 * L1)
    return [tuple(p) for p in pts]


def helix(name, rc, rw, z0, z1, turns, segs=12, x=0.0, y=0.0):
    n = int(turns * 24) + 1
    pts = [(x + rc * math.cos(2 * PI * turns * k / (n - 1)), y + rc * math.sin(2 * PI * turns * k / (n - 1)), z0 + (z1 - z0) * k / (n - 1)) for k in range(n)]
    return sweep(name, pts, [rw] * n, segs=segs)


def boxc(name, c, s):
    return box(name, c[0] - s[0] / 2, c[0] + s[0] / 2, c[1] - s[1] / 2, c[1] + s[1] / 2, c[2] - s[2] / 2, c[2] + s[2] / 2)


def rbox(name, c, s, r, axis='z', n=6):
    """box with rounded edges around one axis (extruded rounded rectangle)."""
    if axis == 'z':
        o = extrude(name, rrect(c[0], c[1], s[0] / 2, s[1] / 2, r, n), 'z', c[2] - s[2] / 2, c[2] + s[2] / 2)
    elif axis == 'x':
        o = extrude(name, rrect(c[1], c[2], s[1] / 2, s[2] / 2, r, n), 'x', c[0] - s[0] / 2, c[0] + s[0] / 2)
    else:
        o = extrude(name, rrect(c[0], c[2], s[0] / 2, s[2] / 2, r, n), 'y', c[1] - s[1] / 2, c[1] + s[1] / 2)
    return o


def droplets(name, pts_r, sub=1):
    bm = bmesh.new()
    for p, r in pts_r:
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r, matrix=Matrix.Translation(Vector(p)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


# =========================================================================== materials
M = {}


def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    return m, m.node_tree, m.node_tree.nodes['Principled BSDF']


def mat_surf(name, col, rough, metal=0.0, bump=0.0, bscale=1.0, bdist=0.05, detail=6.0, tint2=None, tscale=0.05, tlo=0.40, thi=0.66, bevel=0.0,
             rvar=0.0, stretch=None, coat=0.0, sss=0.0):
    m, nt, b = _mat(name)
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat
    tc = _p(nt, 'ShaderNodeTexCoord'); vec = tc.outputs['Object']
    if stretch is not None:
        mp = _p(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); vec = mp.outputs['Vector']
    if bump or rvar:
        nz = _p(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bscale; nz.inputs['Detail'].default_value = detail
        nt.links.new(vec, nz.inputs['Vector'])
        if bump:
            bp = _p(nt, 'ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = bdist
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        if rvar:
            rr = _p(nt, 'ShaderNodeMapRange'); rr.inputs[3].default_value = max(0.02, rough - rvar); rr.inputs[4].default_value = min(1.0, rough + rvar)
            nt.links.new(nz.outputs['Fac'], rr.inputs[0]); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
    if tint2 is not None:
        nz2 = _p(nt, 'ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = tscale; nz2.inputs['Detail'].default_value = 4.0
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
        mx = _p(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*tint2, 1)
        mr = _p(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = tlo; mr.inputs[2].default_value = thi
        nt.links.new(nz2.outputs['Fac'], mr.inputs[0]); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if bevel: add_bevel(m, bevel)
    m['col'] = list(col)
    return m


def mat_liquid(name, col, strength=1.0, alpha=0.80):
    """graphic liquid: black principled base + emission in the convention colour, mixed with transparent."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    nt = m.node_tree; nt.nodes.clear()
    pb = _p(nt, 'ShaderNodeBsdfPrincipled'); pb.inputs['Base Color'].default_value = (0, 0, 0, 1); pb.inputs['Roughness'].default_value = 0.18
    pb.inputs['Emission Color'].default_value = (*col, 1); pb.inputs['Emission Strength'].default_value = strength
    tr = _p(nt, 'ShaderNodeBsdfTransparent')
    mx = _p(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2])
    out = _p(nt, 'ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    m['col'] = list(col); m['liquid'] = 1
    return m


def cut_of(key, period, ang=45.0, tone=0.42):
    """matte hatched cut face derived from a surface material (colour darkened to ~0.42, darker lines)."""
    nm = key + '_cut'
    if nm in M: return M[nm]
    src = M[key]
    if src.get('liquid'): M[nm] = src; return src
    c = Vector(src['col']); lum = 0.3 * c.x + 0.6 * c.y + 0.1 * c.z
    base = c * tone if lum > 0.3 else c * 0.5 + Vector((0.20, 0.20, 0.21))      # dark plastics get a lighter cut so the hatching reads
    if key in ('brass', 'copper'): base = c * 0.62
    if key in ('filter', 'ceramic', 'zirconia', 'zirconia2', 'talc', 'porous'): base = c * 0.74     # light materials stay light in the cut
    line = base * 0.45
    M[nm] = mat_section(nm, tuple(base), tuple(line), ang, period, 0.2, axes='XZ')
    return M[nm]


PALETTE = {
    'ss':       dict(col=(0.62, 0.62, 0.60), rough=0.30, metal=1.0, bump=0.06, bscale=2.0, bdist=0.02, tint2=(0.52, 0.50, 0.46), tscale=0.08, bevel=0.15, rvar=0.06, stretch=(1, 1, 0.1)),
    'ss_hot':   dict(col=(0.50, 0.46, 0.40), rough=0.36, metal=1.0, tint2=(0.36, 0.30, 0.34), tscale=0.12, bevel=0.12),
    'ss_mv':    dict(col=(0.80, 0.80, 0.78), rough=0.25, metal=1.0, bevel=0.1),
    'steel_mv': dict(col=(0.56, 0.56, 0.58), rough=0.35, metal=1.0, bevel=0.1),
    'steel':    dict(col=(0.40, 0.40, 0.42), rough=0.42, metal=1.0, bevel=0.1),
    'zinc':     dict(col=(0.72, 0.70, 0.62), rough=0.30, metal=1.0, bevel=0.2, rvar=0.05, bscale=3.0),
    'copper':   dict(col=(0.80, 0.42, 0.22), rough=0.32, metal=1.0, bump=0.35, bscale=6.0, bdist=0.03, detail=2.0),
    'brass':    dict(col=(0.80, 0.62, 0.30), rough=0.28, metal=1.0),
    'plastic':  dict(col=(0.035, 0.035, 0.04), rough=0.42, bump=0.10, bscale=8.0, bdist=0.02, bevel=0.3),
    'plastic_gy': dict(col=(0.30, 0.31, 0.33), rough=0.45, bevel=0.2),
    'bobbin':   dict(col=(0.20, 0.20, 0.22), rough=0.5),
    'rubber':   dict(col=(0.025, 0.025, 0.027), rough=0.6, bevel=0.15),
    'rubber_gn': dict(col=(0.08, 0.30, 0.12), rough=0.55, bevel=0.1),
    'graphite': dict(col=(0.17, 0.17, 0.18), rough=0.7, bump=0.4, bscale=4.0, bdist=0.02),
    'filter':   dict(col=(0.86, 0.86, 0.84), rough=0.8, bump=0.6, bscale=12.0, bdist=0.03, detail=2.0),
    'clip':     dict(col=(0.10, 0.42, 0.24), rough=0.45, bevel=0.2),
    'hdpe':     dict(col=(0.045, 0.045, 0.048), rough=0.55, bump=0.25, bscale=0.8, bdist=0.06, tint2=(0.038, 0.038, 0.041), tscale=0.02, bevel=0.6),
    'hdpe_in':  dict(col=(0.10, 0.10, 0.11), rough=0.7),
    'cap_blue': dict(col=(0.02, 0.13, 0.55), rough=0.38, bevel=0.4, coat=0.2),
    'alu':      dict(col=(0.80, 0.80, 0.82), rough=0.38, metal=1.0, bump=0.08, bscale=3.0, bdist=0.02, bevel=0.2),
    'ptc':      dict(col=(0.18, 0.18, 0.20), rough=0.5, metal=0.0),
    'ceramic':  dict(col=(0.88, 0.86, 0.80), rough=0.75, bump=0.25, bscale=20.0, bdist=0.01),
    'zirconia2': dict(col=(0.84, 0.80, 0.68), rough=0.6, bump=0.2, bscale=30.0, bdist=0.005),
    'zirconia': dict(col=(0.93, 0.91, 0.84), rough=0.6, bump=0.2, bscale=30.0, bdist=0.005),
    'talc':     dict(col=(0.76, 0.76, 0.72), rough=0.95, bump=0.8, bscale=25.0, bdist=0.02),
    'braid':    dict(col=(0.16, 0.16, 0.16), rough=0.85, bump=0.9, bscale=6.0, bdist=0.12, detail=1.0, tint2=(0.12, 0.12, 0.12), tscale=1.4),
    'sleeve':   dict(col=(0.03, 0.03, 0.033), rough=0.62, bump=0.6, bscale=4.0, bdist=0.12, detail=1.0),
    'label':    dict(col=(0.85, 0.85, 0.82), rough=0.5),
    'pt':       dict(col=(0.70, 0.70, 0.72), rough=0.35, metal=1.0),
    'electrode': dict(col=(0.62, 0.60, 0.55), rough=0.55, metal=0.6),
    'heater':   dict(col=(0.85, 0.62, 0.25), rough=0.4, metal=0.8),
    'porous':   dict(col=(0.70, 0.66, 0.58), rough=0.9, bump=0.8, bscale=40.0, bdist=0.01),
    'dark':     dict(col=(0.006, 0.006, 0.006), rough=1.0),
}
LIQ = {'adblue': ((0.10, 0.48, 1.0), 1.0, 0.80), 'coolant': ((1.0, 0.22, 0.62), 0.9, 0.80), 'adblue_s': ((0.30, 0.66, 1.0), 2.2, 0.95),
       'gas': ((1.0, 0.55, 0.12), 1.2, 0.55), 'gas_c': ((1.0, 0.50, 0.10), 1.4, 0.92), 'nox_c': ((1.0, 0.82, 0.10), 1.5, 0.92), 'air_c': ((0.55, 0.85, 1.0), 1.2, 0.85), 'o2': ((0.35, 0.85, 1.0), 1.6, 0.9), 'nox': ((1.0, 0.45, 0.10), 1.6, 0.9), 'air': ((0.80, 0.90, 1.0), 0.8, 0.45)}


def mats():
    if M: return M
    for k, v in PALETTE.items():
        v = dict(v); col = v.pop('col'); rough = v.pop('rough'); M[k] = mat_surf(k, col, rough, **v)
    for k, (col, s, a) in LIQ.items(): M[k] = mat_liquid(k, col, s, a)
    return M


PERIOD = {'inj': 0.9, 'nox': 0.7, 'tank': 4.0, 'cell': 3.0, 'ans': 3.0}


def finish(ob, key, part, coll, front=None, cut=True, ang=34, period=None, hatch=45.0):
    """material + section material, cut at y = 0; the back half goes to coll, an optional front half to front."""
    mm = mats(); per = period or PERIOD[part]
    cm = cut_of(key, per, hatch) if cut else mm[key]
    if front is not None:
        f = dup(ob, ob.name + '_f')
        if cut_plane(f, 'y-'):
            f.data.materials.clear(); f.data.materials.append(mm[key]); smooth(f, ang); move_to(f, front)
        else: bpy.data.objects.remove(f, do_unlink=True)
    if cut:
        if not cut_plane(ob, 'y+'):
            bpy.data.objects.remove(ob, do_unlink=True); return None
    me = ob.data; me.materials.clear(); me.materials.append(mm[key]); me.materials.append(cm)
    for p in me.polygons:
        if abs(p.center.y) < 2e-3 and p.normal.y < -0.98: p.material_index = 1
    smooth(ob, ang); move_to(ob, coll)
    return ob


# =========================================================================== 1. AdBlue injector (dosing valve, water cooled, two-hole)
"""Close-coupled two-hole dosing valve of the VW 2.0 TDI EA288 type (N474, Bosch construction): a solenoid valve like a petrol injector,
inside a stainless coolant jacket on the low-temperature coolant circuit; AdBlue enters at the top through a filter, the armature lifts
the needle off the seat and the fluid leaves through two holes; mounted with a gasket and one clamp on the inlet funnel of the exhaust.
Axis Z, nozzle tip at z = 0 pointing down. Coolant spigots at +x (y = +-8, side by side), electrical connector at -x."""
INJ_SPIG = [(+1, 38.0), (-1, 38.0)]          # (side in y, height)


def build_inj():
    C = {k: new_coll(k) for k in ('inj', 'inj_front', 'inj_liq', 'inj_mount', 'inj_mount_front', 'inj_spray')}
    I, F, L = C['inj'], C['inj_front'], C['inj_liq']
    # --- nozzle body (seat, sac, two spray holes) + flange
    noz = rz('inj_nozzle', [(0.0, 0.0), (2.2, 0.0), (3.6, 0.9), (3.6, 6.2), (8.5, 6.2), (11.6, 9.0), (21.0, 9.0), (21.6, 9.6), (21.6, 12.4), (21.0, 13.0),
                            (15.15, 13.0), (15.15, 14.0), (5.0, 14.0), (5.0, 15.5), (0.0, 15.5)], 96)
    bore = rz('inj_bore', [(0.0, 0.55), (0.55, 0.55), (0.55, 1.15), (2.6, 2.2), (2.6, 16.0), (0.0, 16.0)], 64)
    apply_bool(noz, bore); bpy.data.objects.remove(bore, do_unlink=True)
    for s in (+1, -1):                       # the two spray holes, in the XZ plane (the section shows both)
        a = math.radians(14.0) * s; d = Vector((math.sin(a), 0.0, -math.cos(a)))
        h = cyl('inj_hole', tuple(Vector((0, 0, 0.9)) - d * 0.0), tuple(Vector((0, 0, 0.9)) + d * 3.0), 0.32, segs=16)
        apply_bool(noz, h); bpy.data.objects.remove(h, do_unlink=True)
    finish(noz, 'ss_hot', 'inj', I, F)
    # --- valve tube (needle guide) up to the coil
    finish(ringz('inj_vtube', 2.6, 5.0, 15.5, 49.0, 64), 'ss', 'inj', I)
    # --- coolant jacket: inner wall, outer shell (deep drawn), bottom and top rings, guide rib between the spigots
    finish(ringz('inj_jin', 5.0, 6.6, 14.0, 46.0, 96), 'ss', 'inj', I)
    shell = rz('inj_jshell', [(15.2, 13.0), (16.0, 13.0), (16.0, 44.5), (15.4, 46.0), (15.4, 47.5), (14.6, 47.5), (14.6, 46.2), (15.2, 44.6)], 128)
    for side, z in INJ_SPIG:
        h = cyl('h', (12.0, side * 8.2, z), (20.0, side * 8.2, z), 3.3, segs=32)
        apply_bool(shell, h); bpy.data.objects.remove(h, do_unlink=True)
    finish(shell, 'ss', 'inj', I, F)
    finish(ringz('inj_jbot', 6.6, 15.15, 14.0, 14.6, 96), 'ss', 'inj', I)
    finish(ringz('inj_jtop', 6.6, 15.2, 44.6, 46.2, 96), 'ss', 'inj', I)
    # guide insert (U-shaped flow): coolant comes in on the outside, goes down, turns under the insert near the hot nozzle end, rises inside
    finish(ringz('inj_guide', 10.5, 11.2, 17.2, 44.6, 128), 'ss', 'inj', I)
    finish(ringz('inj_coolant', 6.6, 10.5, 14.6, 44.6, 128), 'coolant', 'inj', L)
    finish(ringz('inj_coolant2', 10.5, 15.2, 14.6, 17.2, 128), 'coolant', 'inj', L)
    finish(ringz('inj_coolant3', 11.2, 15.2, 17.2, 44.6, 128), 'coolant', 'inj', L)
    # --- coolant spigots: radial out, bend up, hose bead
    for k, (side, z) in enumerate(INJ_SPIG):
        y = side * 8.2; p0 = (13.5, y, z)
        pts = bend_path(p0, (1, 0, 0), 9.0, 5.5, (0.25, 0, 1), 16.0, 12)
        finish(tube_path(f'inj_spig{k}', pts, 3.2, 2.3, 40), 'ss', 'inj', I, F)
        end = Vector(pts[-1]); dd = (Vector(pts[-1]) - Vector(pts[-2])).normalized()
        bead = torus_x(f'inj_bead{k}', 0.0, 3.25, 0.75, seg=40, seg2=12)
        bead.data.transform(Matrix.Translation(end - dd * 5.0) @ rot_from_x(dd)); finish(bead, 'ss', 'inj', I, F)
        q = pts[:-1] + [tuple(Vector(pts[-1]) - dd * 1.2)]
        finish(sweep(f'inj_cool_s{k}', q, [2.3] * len(q), segs=32), 'coolant', 'inj', L)
    # --- coil assembly: yoke, bobbin, winding, guide sleeve, pole core, armature, needle + ball, spring, adjusting sleeve
    finish(rz('inj_yoke', [(5.6, 46.2), (13.6, 46.2), (13.6, 73.0), (5.6, 73.0), (5.6, 71.2), (11.6, 71.2), (11.6, 48.8), (5.6, 48.8)], 96), 'steel', 'inj', I)
    finish(rz('inj_bobbin', [(5.95, 48.8), (11.6, 48.8), (11.6, 50.0), (7.0, 50.0), (7.0, 70.0), (11.6, 70.0), (11.6, 71.2), (5.95, 71.2)], 96), 'bobbin', 'inj', I)
    finish(ringz('inj_coil', 7.0, 11.6, 50.0, 70.0, 96), 'copper', 'inj', I)
    finish(ringz('inj_sleeve', 5.25, 5.95, 48.0, 74.5, 64), 'ss', 'inj', I)
    finish(ringz('inj_core', 1.5, 5.2, 60.4, 75.0, 64), 'steel', 'inj', I)
    arm = ringz('inj_arm', 1.25, 5.0, 50.4, 60.0, 64)
    for xh in (3.3, -3.3):
        h = cyl('h', (xh, 0.0, 50.0), (xh, 0.0, 60.5), 0.7, segs=16); apply_bool(arm, h); bpy.data.objects.remove(h, do_unlink=True)
    finish(arm, 'steel_mv', 'inj', I, hatch=-45.0)
    ndl = rz('inj_needle', [(0.0, 1.45), (0.5, 1.5), (1.15, 2.2), (1.2, 3.4), (1.2, 52.0), (0.0, 52.0)], 32)
    ball = rz('inj_ball', [(0.0, 0.92)] + [(1.45 * math.sin(math.radians(a)), 2.37 - 1.45 * math.cos(math.radians(a))) for a in range(10, 180, 10)] + [(0.0, 3.82)], 40)
    apply_bool(ndl, ball, 'UNION'); bpy.data.objects.remove(ball, do_unlink=True)
    finish(ndl, 'ss_mv', 'inj', I, hatch=-45.0)
    finish(helix('inj_spring', 0.95, 0.28, 60.2, 67.6, 6.0, 10), 'steel', 'inj', I)
    finish(ringz('inj_adj', 0.55, 1.45, 67.8, 75.5, 32), 'ss', 'inj', I)
    # --- overmould (black plastic) with ribs, connector housing, pins
    om = rz('inj_om', [(13.6, 46.4), (15.0, 46.4), (15.0, 72.5), (14.0, 75.5), (9.5, 77.5), (6.2, 78.0), (6.2, 79.5), (4.9, 79.5), (4.9, 75.2),
                       (5.95, 75.2), (5.95, 73.0), (13.6, 73.0)], 128)
    conn = rbox('inj_conn', (-25.6, 0.0, 63.0), (22.8, 17.0, 15.0), 2.2, 'x')
    neck = rbox('inj_cneck', (-15.6, 0.0, 63.0), (3.6, 12.0, 11.0), 1.5, 'x')
    om = union('inj_om', [om, conn, neck])
    sock = rbox('sock', (-28.5, 0.0, 63.0), (18.0, 13.6, 11.6), 1.6, 'x'); apply_bool(om, sock); bpy.data.objects.remove(sock, do_unlink=True)
    for zr in (52.0, 58.0, 64.0, 70.0):     # shallow grip ribs on the far side
        g = ringz('g', 14.9, 15.6, zr - 0.6, zr + 0.6, 128); cutb = box('cb', -40, 2.0, -40, 40, 0, 100); apply_bool(g, cutb); bpy.data.objects.remove(cutb, do_unlink=True)
        apply_bool(om, g, 'UNION'); bpy.data.objects.remove(g, do_unlink=True)
    lock = box('inj_lock', -33.0, -24.0, -4.0, 4.0, 70.4, 72.4); apply_bool(om, lock, 'UNION'); bpy.data.objects.remove(lock, do_unlink=True)
    pins = [cyl(f'inj_pin{k}', (-35.0, 0.0, zp), (-13.7, 0.0, zp), 0.75, segs=20) for k, zp in enumerate((60.2, 65.8))]
    for pin in pins:
        tmp = dup(pin, 'tmp'); apply_bool(om, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(om, 'plastic', 'inj', I, F)
    for pin in pins:
        finish(pin, 'brass', 'inj', I)
    # --- AdBlue inlet spigot (stainless, quick-connector end), filter, O-ring
    finish(rz('inj_inlet', [(3.9, 74.8), (4.9, 74.8), (4.9, 88.0), (6.1, 88.6), (6.1, 90.4), (4.9, 91.0), (4.9, 96.6), (4.4, 97.2), (3.9, 97.2)], 64), 'ss', 'inj', I, F)
    flt = rz('inj_filter', [(2.0, 79.0), (3.85, 79.0), (3.85, 89.0), (2.0, 89.0)], 48)
    finish(flt, 'filter', 'inj', I)
    o = torus_x('inj_oring', 0.0, 5.9, 0.9, seg=64, seg2=12); o.data.transform(Matrix.Translation((0, 0, 80.6)) @ rot_from_x((0, 0, 1)))
    finish(o, 'rubber', 'inj', I, F)
    # --- AdBlue inside: inlet bore (around the filter), core bore, armature space, along the needle, seat + sac
    liq = rz('inj_adblue', [(0.0, 0.6), (0.55, 0.6), (0.55, 1.15), (2.6, 2.2), (2.6, 49.0), (5.25, 49.0), (5.25, 60.2), (1.5, 60.2), (1.5, 75.0),
                            (3.9, 75.2), (3.9, 95.8), (0.0, 95.8)], 64)
    for nm in ('inj_needle', 'inj_arm', 'inj_spring', 'inj_adj', 'inj_filter'):
        ob = bpy.data.objects.get(nm)
        if ob:
            tmp = dup(ob, 'tmp'); tmp.data.materials.clear(); apply_bool(liq, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(liq, 'adblue', 'inj', L)
    # --- mounting: inlet funnel stub with flange, gasket, clamp + bolt  (collection inj_mount)
    MI, MF = C['inj_mount'], C['inj_mount_front']
    fun = rz('mnt_funnel', [(10.0, -34.0), (12.2, -34.0), (12.2, -6.0), (21.5, -2.5), (22.0, -2.0), (22.0, 5.4), (11.8, 5.4), (8.9, 3.0), (8.9, 1.0), (10.0, -4.0)], 128)
    finish(fun, 'ss_hot', 'inj', MI, MF)
    finish(rz('mnt_gasket', [(9.1, 5.5), (21.4, 5.5), (21.4, 6.15), (9.1, 6.15)], 128), 'graphite', 'inj', MI, MF)
    clamp = arc_z('mnt_clamp', [(20.4, 3.2), (24.6, 3.2), (24.6, 13.6), (20.4, 13.6), (20.4, 12.6), (23.4, 12.6), (23.4, 4.4), (20.4, 4.4)], math.radians(28), math.radians(332), 80)
    ears = [box('e1', 23.0, 34.0, 7.6, 9.6, 3.2, 13.6), box('e2', 23.0, 34.0, -9.6, -7.6, 3.2, 13.6)]
    clamp = union('mnt_clamp', [clamp] + ears)
    hb = cyl('hb', (28.5, -12, 8.4), (28.5, 12, 8.4), 3.3, segs=24); apply_bool(clamp, hb); bpy.data.objects.remove(hb, do_unlink=True)
    finish(clamp, 'zinc', 'inj', MI, MF)
    for o2 in hexbolt('mnt_bolt', (28.5, -9.6, 8.4), (0, -1, 0), af=10.0, h=4.6, shank=(22.0, 3.0)):
        finish(o2, 'zinc', 'inj', MI, MF)
    # --- the two spray jets (graphic droplets), collection inj_spray
    rnd = random.Random(7); D = []
    for s in (+1, -1):
        a = math.radians(14.0) * s; ax = Vector((math.sin(a), 0.0, -math.cos(a)))
        u, v, _ = frame_of(ax)
        for i in range(520):
            t = rnd.random() ** 0.8; L = 3.0 + t * 95.0; spread = math.radians(2.5 + 6.5 * t)
            ph = rnd.random() * 2 * PI; rr = math.tan(spread) * L * math.sqrt(rnd.random())
            p = Vector((0, 0, 0.9)) + ax * L + (u * math.cos(ph) + v * math.sin(ph)) * rr
            D.append((tuple(p), 0.12 + 0.30 * (1 - t) * rnd.random() + 0.08))
    sp = droplets('inj_spray', D); sp.data.materials.append(mats()['adblue_s']); move_to(sp, C['inj_spray'])


# =========================================================================== 2. AdBlue tank with the delivery unit
"""Plastic (HDPE) tank of about 13 litres under the floor, VW MQB type (Passat B8): filler pipe with the blue cap, non-return flap at the
bottom of the filler pipe, breather line, a baffle against sloshing. In the floor, held by a bayonet ring, the delivery unit: filter,
PTC heater, temperature sender, ultrasonic level sender with its sound duct; under it, bolted on with rubber grommets, the delivery module
with two solenoid diaphragm pumps (supply pump and return pump), the electrical connector and the outlet to the heated line.
Tank floor at z = 0, delivery unit axis at x = -60, y = 0. Cut plane y = 0 (through the unit and the filler pipe)."""
UX = -60.0           # delivery unit axis
LEVEL = 104.0        # AdBlue level in the section


def cut_plane(ob, keep, at=0.0, eps=0.0):
    B = 1500.0
    c = box('cutter', -B, B, -B, at - eps, -B, B) if keep == 'y+' else box('cutter', -B, B, at, B, -B, B)
    apply_bool(ob, c); bpy.data.objects.remove(c, do_unlink=True)
    return len(ob.data.polygons) > 0


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear(); old = ob.data; ob.data = me; bpy.data.meshes.remove(old)
    return ob


def bez(P0, P1, P2, P3, n):
    P0, P1, P2, P3 = map(Vector, (P0, P1, P2, P3))
    return [tuple((1 - t) ** 3 * P0 + 3 * (1 - t) ** 2 * t * P1 + 3 * (1 - t) * t * t * P2 + t ** 3 * P3) for t in [k / (n - 1) for k in range(n)]]


def star(cx, cy, r0, r1, n):
    return [(cx + (r1 if k % 2 == 0 else r0) * math.cos(PI * k / n), cy + (r1 if k % 2 == 0 else r0) * math.sin(PI * k / n)) for k in range(2 * n)]


def tank_outer(name):
    a = box(name, -190, 190, -140, 140, 0, 165)
    w = extrude('w', [(95, 175), (205, 175), (205, 118), (132, 118)], 'y', -150, 150); apply_bool(a, w); bpy.data.objects.remove(w, do_unlink=True)
    parts = [a, box('r1', -172, 70, 38, 52, 160, 171), box('r2', -172, 70, -52, -38, 160, 171), box('r3', -110, -96, -120, 120, 160, 170),
             box('lip', -196, 196, -146, 146, 78, 84)]
    a = union(name, parts)
    bv = a.modifiers.new('bv', 'BEVEL'); bv.width = 15.0; bv.segments = 5; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(25)
    apply_mods(a)
    return a


def pump_unit(prefix, x, I, per):
    """one solenoid diaphragm pump, vertical axis, in the delivery module."""
    z0 = -60.0
    finish(rz(prefix + '_yoke', [(12.8, z0 + 2), (14.8, z0 + 2), (14.8, -27.0), (12.8, -27.0)], 64), 'steel', 'tank', I, period=per) and None
    for ob in [bpy.data.objects.get(prefix + '_yoke')]:
        if ob: tz(ob, (x, 0, 0))
    O = [(rz(prefix + '_ybot', [(0.0, z0), (14.8, z0), (14.8, z0 + 2), (0.0, z0 + 2)], 64), 'steel', 45.0),
         (ringz(prefix + '_coil', 7.4, 12.4, z0 + 4, -30.0, 64), 'copper', 45.0),
         (ringz(prefix + '_bob', 6.6, 7.4, z0 + 3, -29.0, 48), 'bobbin', 45.0),
         (rz(prefix + '_plunger', [(0.0, -52.0), (6.2, -52.0), (6.2, -33.0), (2.2, -31.5), (2.2, -26.0), (0.0, -26.0)], 48), 'steel_mv', -45.0),
         (helix(prefix + '_spring', 3.6, 0.55, z0 + 2.2, -52.2, 4.0, 10), 'steel', 45.0),
         (rz(prefix + '_head', [(0.0, -27.0), (16.0, -27.0), (16.0, -17.0), (0.0, -17.0)], 64), 'plastic_gy', 45.0),
         (ringz(prefix + '_dia', 0.0, 12.0, -27.6, -26.4, 64), 'rubber', 45.0)]
    for ob, key, hh in O:
        tz(ob, (x, 0, 0))
    ch = rz('ch', [(0.0, -26.4), (11.0, -26.4), (9.0, -24.0), (0.0, -24.0)], 48); tz(ch, (x, 0, 0))
    head = O[5][0]; apply_bool(head, ch); liq = ch
    for xv in (-5.0, 5.0):
        v = cyl('v', (x + xv, 0, -24.5), (x + xv, 0, -16.0), 1.6, segs=24); apply_bool(head, v); bpy.data.objects.remove(v, do_unlink=True)
    for ob, key, hh in O:
        finish(ob, key, 'tank', I, period=per, hatch=hh)
    for xv in (-5.0, 5.0):          # check valves (small discs) in the inlet and outlet passages
        finish(ringz(prefix + '_cv', 0.0, 1.5, -21.6, -20.6, 24, x=x + xv), 'rubber_gn', 'tank', I, period=per)
    return liq


def build_tank():
    C = {k: new_coll(k) for k in ('tank', 'tank_front', 'tank_liq', 'tank_cap')}
    T, F, L = C['tank'], C['tank_front'], C['tank_liq']
    mm = mats(); per = 1.4
    # --- shell
    outer = tank_outer('tank_outer')
    shell = dup(outer, 'tank_shell'); inner = dup(outer, 'inner')
    inner.data.transform(Matrix.Translation((0, 0, 82.5)) @ Matrix.Diagonal(((380 - 7.2) / 380, (280 - 7.2) / 280, (165 - 7.2) / 165, 1)) @ Matrix.Translation((0, 0, -82.5)))
    apply_bool(shell, inner); bpy.data.objects.remove(inner, do_unlink=True)
    holes = [cyl('h1', (UX, 0, -5), (UX, 0, 8), 75.0, segs=128), cyl('h2', (40, 0, 150), (40, 0, 180), 20.5, segs=64), cyl('h3', (10, 70, 150), (10, 70, 180), 4.0, segs=24)]
    bool_many(shell, holes)
    # tabs with steel bushings
    tabs = []
    for (tx, ty, ang) in ((-206, -96, 0.0), (-206, 96, 0.0), (206, 0, 0.0)):
        tb = rbox('tank_tab', (tx, ty, 81.0), (40, 34, 6.0), 6.0, 'z'); hb = cyl('hb', (tx, ty, 70), (tx, ty, 90), 8.6, segs=32)
        apply_bool(tb, hb); bpy.data.objects.remove(hb, do_unlink=True); tabs.append(tb)
        finish(ringz('tank_bush', 5.0, 8.6, 74.0, 90.0, 40, x=tx, y=ty), 'zinc', 'tank', T, F)
        finish(ringz('tank_grom', 8.6, 13.0, 76.0, 87.0, 40, x=tx, y=ty), 'rubber', 'tank', T, F)
    shell = union('tank_shell', [shell] + tabs)
    # filler spigot + breather spigot welded on the top
    sp = ringz('tank_fspig', 17.4, 21.5, 160.0, 186.0, 64, x=40.0); shell = union('tank_shell', [shell, sp])
    hb = cyl('hb', (40, 0, 150), (40, 0, 190), 17.4, segs=64); apply_bool(shell, hb); bpy.data.objects.remove(hb, do_unlink=True)
    bs = ringz('tank_bspig', 2.8, 4.6, 160.0, 178.0, 24, x=10.0, y=70.0); shell = union('tank_shell', [shell, bs])
    hb = cyl('hb', (10, 70, 150), (10, 70, 182), 2.8, segs=24); apply_bool(shell, hb); bpy.data.objects.remove(hb, do_unlink=True)
    finish(shell, 'hdpe', 'tank', T, F, ang=40)
    # --- baffle with flow holes
    bf = box('tank_baffle', 98.5, 101.5, -128, 128, 3.0, 112.0)
    for zz in (22.0,):
        for yy in (-70.0, 0.0, 70.0):
            hb = cyl('hb', (90, yy, zz), (110, yy, zz), 13.0, segs=32); apply_bool(bf, hb); bpy.data.objects.remove(hb, do_unlink=True)
    finish(bf, 'hdpe_in', 'tank', T)
    # --- filler insert with the spring-loaded non-return flap
    finish(ringz('tank_finsert', 14.5, 17.4, 128.0, 186.0, 64, x=40.0), 'plastic_gy', 'tank', T)
    flap = rz('tank_flap', [(0.0, -1.2), (15.0, -1.2), (15.0, 1.2), (0.0, 1.2)], 48)
    flap.data.transform(Matrix.Translation((40.0 - 15.0, 0, 127.0)) @ Matrix.Rotation(math.radians(-14), 4, 'Y') @ Matrix.Translation((15.0, 0, 0)))
    finish(flap, 'plastic_gy', 'tank', T)
    finish(cyl('tank_hinge', (25.0, -10, 127.5), (25.0, 10, 127.5), 1.6, segs=16), 'steel', 'tank', T)
    # --- filler hose (rubber) up to the filler head, hose clamps; filler head; blue cap (whole)
    path = bez((40, 0, 184), (40, 0, 300), (88, 0, 300), (88, 0, 420), 28)
    finish(tube_path('tank_fhose', path, 22.5, 18.0, 64), 'rubber', 'tank', T, F)
    for k, pp in enumerate((path[1], path[-3])):
        dd = (Vector(path[path.index(pp) + 1]) - Vector(pp)).normalized()
        cl = torus_x(f'tank_hclamp{k}', 0.0, 23.0, 1.6, seg=64, seg2=10); cl.data.transform(Matrix.Translation(Vector(pp)) @ rot_from_x(dd))
        finish(cl, 'zinc', 'tank', T, F)
    head = rz('tank_head', [(17.5, 408.0), (24.0, 408.0), (24.0, 438.0), (30.0, 440.0), (30.0, 452.0), (25.5, 452.0), (25.5, 468.0), (21.5, 468.0), (21.5, 452.0), (17.5, 446.0)], 96)
    tz(head, (88, 0, 0)); finish(head, 'plastic', 'tank', T, F)
    finish(ringz('tank_magnet', 21.6, 23.9, 438.0, 448.0, 64, x=88.0), 'steel', 'tank', T)
    cap = rz('tank_cap', [(0.0, 452.5), (26.5, 452.5), (28.5, 454.5), (28.5, 470.0), (27.0, 474.0), (0.0, 475.0)], 96)
    for k in range(24):
        a = 2 * PI * k / 24; g = box('g', 27.6, 31.0, -1.3, 1.3, 455.0, 472.0); g.data.transform(Matrix.Rotation(a, 4, 'Z')); apply_bool(cap, g, 'UNION'); bpy.data.objects.remove(g, do_unlink=True)
    tz(cap, (88, 0, 0)); finish(cap, 'cap_blue', 'tank', C['tank_cap'], cut=False)
    # breather line with the expansion section
    bpath = bez((10, 70, 176), (10, 70, 260), (80, 40, 330), (80, 30, 420), 30)
    finish(tube_path('tank_bline', bpath, 4.5, 2.9, 24), 'plastic', 'tank', T, F)
    mid = bpath[14]; dd = (Vector(bpath[15]) - Vector(bpath[13])).normalized()
    ex = cyl('tank_bexp', tuple(Vector(mid) - dd * 26), tuple(Vector(mid) + dd * 26), 9.0, segs=40); finish(ex, 'plastic', 'tank', T, F)
    # --- delivery unit (GX19): flange, bayonet ring, neck through the floor, base plate, filter, heater, column, transducer, sound duct, NTC
    finish(rz('du_flange', [(0.0, -13.0), (84.0, -13.0), (84.0, -3.0), (75.0, -3.0), (75.0, -1.0), (0.0, -1.0)], 128), 'plastic', 'tank', T, F)
    tz(bpy.data.objects['du_flange'], (UX, 0, 0)); tz(bpy.data.objects['du_flange_f'], (UX, 0, 0))
    ring = rz('du_bayonet', [(77.0, -9.0), (92.0, -9.0), (92.0, -5.0), (84.5, -5.0), (84.5, -0.2), (77.0, -0.2)], 128)
    for k in range(8):
        lg = box('lg', 90.0, 99.0, -5.0, 5.0, -9.0, -5.0); lg.data.transform(Matrix.Rotation(2 * PI * k / 8 + 0.2, 4, 'Z')); apply_bool(ring, lg, 'UNION'); bpy.data.objects.remove(lg, do_unlink=True)
    tz(ring, (UX, 0, 0)); finish(ring, 'plastic_gy', 'tank', T, F)
    o = torus_x('du_seal', 0.0, 79.0, 1.8, seg=128, seg2=12); o.data.transform(Matrix.Translation((UX, 0, -1.4)) @ rot_from_x((0, 0, 1))); finish(o, 'rubber', 'tank', T, F)
    du = [(rz('du_neck', [(66.0, -1.0), (74.8, -1.0), (74.8, 3.6), (70.0, 10.0), (66.0, 10.0)], 128), 'plastic'),
          (ringz('du_base', 0.0, 66.0, -1.0, 10.0, 128), 'plastic'),
          (rz('du_column', [(0.0, 10.0), (14.0, 10.0), (14.0, 34.0), (12.0, 36.0), (0.0, 36.0)], 96), 'plastic'),
          (ringz('du_duct', 8.6, 10.6, 40.0, 154.0, 48), 'plastic'),
          (ringz('du_transd', 0.0, 8.5, 36.0, 40.5, 48), 'ceramic')]
    for ob, key in du: tz(ob, (UX, 0, 0))
    duct = du[3][0]
    for k in range(4):         # fluid entry holes at the bottom of the duct, vent at the top
        a = 2 * PI * k / 4 + PI / 4; d = Vector((math.cos(a), math.sin(a), 0))
        hb = cyl('hb', tuple(Vector((UX, 0, 46)) + d * 6), tuple(Vector((UX, 0, 46)) + d * 14), 2.4, segs=16); apply_bool(duct, hb); bpy.data.objects.remove(hb, do_unlink=True)
    hb = cyl('hb', (UX - 14, 0, 149), (UX + 14, 0, 149), 2.0, segs=16); apply_bool(duct, hb); bpy.data.objects.remove(hb, do_unlink=True)
    for ob, key in du: finish(ob, key, 'tank', T, period=per if key != 'plastic' else 2.4)
    # heater: aluminium core ring with stacked fins (a radiator around the pick-up), PTC elements in the core
    prof = [(24.0, 10.0), (30.0, 10.0)]
    for k in range(8):
        z0 = 14.0 + k * 6.0; prof += [(30.0, z0), (43.0, z0 + 0.4), (43.0, z0 + 2.0), (30.0, z0 + 2.4)]
    prof += [(30.0, 64.0), (24.0, 64.0)]
    heat = rz('du_heater', prof, 96); tz(heat, (UX, 0, 0))
    ptcs = [boxc('du_ptc', (UX + sx * 27.0, 0, 37.0), (3.2, 9.0, 30.0)) for sx in (-1, 1)]
    for p_ in ptcs:
        tmp = dup(p_, 'tmp'); apply_bool(heat, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(heat, 'alu', 'tank', T, period=per)
    for p_ in ptcs: finish(p_, 'ptc', 'tank', T, period=per)
    # filter: pleated fleece ring around the heater, with top and bottom end caps
    flt = ringz('du_filter', 49.0, 60.0, 12.0, 40.0, 128, x=UX)
    for k in range(48):        # pleat grooves on the outside
        a = 2 * PI * k / 48 + PI / 48; g = box('g', 58.8, 61.0, -0.9, 0.9, 13.0, 39.0); g.data.transform(Matrix.Translation((UX, 0, 0)) @ Matrix.Rotation(a, 4, 'Z'))
        apply_bool(flt, g); bpy.data.objects.remove(g, do_unlink=True)
    finish(flt, 'filter', 'tank', T, period=per)
    finish(ringz('du_fcap', 47.0, 62.0, 40.0, 42.4, 96, x=UX), 'plastic', 'tank', T, period=2.4)
    finish(ringz('du_fcap2', 47.0, 62.0, 10.0, 12.0, 96, x=UX), 'plastic', 'tank', T, period=2.4)
    ntc = rz('du_ntc', [(0.0, 10.0), (2.4, 10.0), (2.4, 50.0), (1.6, 51.6), (0.0, 51.6)], 24); tz(ntc, (UX + 18.5, 0, 0))
    finish(ntc, 'ss', 'tank', T, period=per)
    # --- delivery module (pumps) under the unit
    PZ = -38.0; per2 = 1.0
    box_o = rbox('dm_box', (UX, 0, PZ), (136, 106, 48), 10.0, 'z'); box_i = rbox('bi', (UX, 0, PZ), (131, 101, 43), 8.0, 'z'); apply_bool(box_o, box_i); bpy.data.objects.remove(box_i, do_unlink=True)
    ch = cyl('ch', (UX + 40, 0, -15.0), (UX + 40, 0, -11.0), 3.0, segs=24); apply_bool(box_o, ch); bpy.data.objects.remove(ch, do_unlink=True)
    finish(box_o, 'plastic', 'tank', T, F, period=2.0)
    l1 = pump_unit('dm_p1', UX - 32.0, T, per2)
    l2 = pump_unit('dm_p2', UX + 30.0, T, per2)
    dmp = rz('dm_damper', [(0.0, -58.0), (9.0, -58.0), (9.0, -40.0), (0.0, -40.0)], 48); tz(dmp, (UX + 2.0, 0, 0))
    finish(dmp, 'plastic_gy', 'tank', T, period=per2)
    finish(ringz('dm_dmem', 0.0, 8.0, -41.0, -40.0, 48, x=UX + 2.0), 'rubber', 'tank', T, period=per2)
    # suction / pressure channels (AdBlue) between the unit and the pumps
    chans = [tube_path('dm_ch1', [(UX + 40, 0, -1.0), (UX + 40, 0, -16.0), (UX - 37, 0, -16.0), (UX - 37, 0, -24.0)], 1.6, 0, 16),
             tube_path('dm_ch2', [(UX - 27, 0, -24.0), (UX - 27, 0, -18.5), (UX + 25, 0, -18.5), (UX + 25, 0, -24.0)], 1.4, 0, 16)]
    # outlet with quick connector + heated line, electrical connector (both at y = +28, whole in the section)
    finish(cyl('dm_outlet', (UX + 66, 28, PZ), (UX + 84, 28, PZ), 4.4, segs=32), 'ss', 'tank', T, F, period=per2)
    finish(rbox('dm_qc', (UX + 96, 28, PZ), (24, 15, 15), 4.0, 'x'), 'plastic', 'tank', T, F, period=per2)
    finish(box('dm_qclip', UX + 90, UX + 96, 20.0, 36.0, PZ + 7.0, PZ + 9.5), 'clip', 'tank', T, F, period=per2)
    lpath = bez((UX + 107, 28, PZ), (UX + 150, 28, PZ), (UX + 190, 50, PZ - 10), (UX + 250, 90, PZ - 18), 20)
    finish(tube_path('dm_line', lpath, 6.0, 2.0, 24), 'sleeve', 'tank', T, F, period=per2)
    finish(rbox('dm_conn', (UX - 80, 28, PZ + 2), (26, 22, 18), 3.0, 'x'), 'plastic', 'tank', T, F, period=per2)
    finish(box('dm_lock', UX - 90, UX - 76, 22.0, 34.0, PZ + 11.0, PZ + 13.0), 'plastic', 'tank', T, F, period=per2)
    for k, (bx, by) in enumerate(((-55.0, 40.0), (55.0, 40.0), (0.0, -44.0))):
        for o2 in hexbolt(f'dm_bolt{k}', (UX + bx, by, PZ - 24.0 - 3.0), (0, 0, -1), af=10.0, h=5.0, shank=(52.0, 3.0)):
            finish(o2, 'zinc', 'tank', T, F, period=per2)
        finish(ringz(f'dm_grom{k}', 3.1, 7.5, PZ - 27.0, PZ - 21.0, 32, x=UX + bx, y=by), 'rubber', 'tank', T, F, period=per2)
    # --- AdBlue: tank inside below the level, minus everything that stands in it; pump chambers + channels
    liq = dup(outer, 'tank_adblue')
    cz = 82.5; sx, sy, sz = (380 - 7.4) / 380, (280 - 7.4) / 280, (165 - 7.4) / 165
    liq.data.transform(Matrix.Translation((0, 0, cz)) @ Matrix.Diagonal((sx, sy, sz, 1)) @ Matrix.Translation((0, 0, -cz)))
    top = box('top', -400, 400, -400, 400, LEVEL, 600); apply_bool(liq, top); bpy.data.objects.remove(top, do_unlink=True)
    for nm in ('tank_shell', 'tank_baffle', 'tank_finsert', 'tank_flap', 'du_neck', 'du_base', 'du_column', 'du_heater', 'du_duct', 'du_transd', 'du_filter',
               'du_fcap', 'du_fcap2', 'du_ptc', 'du_ntc'):
        for ob in [o for o in bpy.data.objects if o.name == nm or o.name.startswith(nm + '.')]:
            if ob.name.endswith('_f'): continue
            tmp = dup(ob, 'tmp'); tmp.data.materials.clear(); cutp = cyl('cp', (0, 0, 0), (0, 0, 1), 1, 8)
            apply_bool(liq, tmp); bpy.data.objects.remove(tmp, do_unlink=True); bpy.data.objects.remove(cutp, do_unlink=True)
    finish(liq, 'adblue', 'tank', L, ang=50)
    for o in chans + [l1, l2]: finish(o, 'adblue', 'tank', L)
    bpy.data.objects.remove(outer, do_unlink=True)


# =========================================================================== 3. NOx sensor (probe + cable + control unit)
"""NOx sensor of the type fitted before and after the SCR catalyst (Continental / NGK construction): probe with an M20 x 1.5 thread
(pre-greased) and a 22 mm hex, a double protective tube with gas holes, a planar zirconia element held in ceramic insulators and a talc
seal, contact clips, a woven-fibre cable, and the control unit (aluminium housing, two mounting bores, integrated 5-pin connector).
Probe axis Z, tip at z = 0. The element itself stays whole in the section. Collection nox_cell: a schematic, magnified section of the
element tip (two chambers, diffusion barriers, pump electrodes, reference air duct, heater), built away from the sensor at x = 1000."""
CU = Vector((70.0, 46.0, 235.0))         # control unit centre


def hexz(name, af, z0, z1, ch=1.0):
    hx = extrude(name, [(af / math.sqrt(3) * math.cos(PI / 3 * k), af / math.sqrt(3) * math.sin(PI / 3 * k)) for k in range(6)], 'z', z0, z1)
    R = af / math.sqrt(3)
    c = rz('hc', [(0.0, z0 - 0.1), (af / 2 - 0.2, z0 - 0.1), (R + 0.2, z0 + ch + 0.8), (R + 0.2, z1 - ch - 0.8), (af / 2 - 0.2, z1 + 0.1), (0.0, z1 + 0.1)], 64)
    apply_bool(hx, c, 'INTERSECT'); bpy.data.objects.remove(c, do_unlink=True)
    return hx


def build_nox():
    C = {k: new_coll(k) for k in ('nox', 'nox_front', 'nox_gas', 'nox_cell', 'nox_cell_gas')}
    N, F, G = C['nox'], C['nox_front'], C['nox_gas']
    # --- protective tubes
    ot = rz('nox_otube', [(1.4, 0.0), (5.6, 0.0), (7.2, 1.6), (7.2, 26.0), (6.7, 26.0), (6.7, 2.0), (5.3, 0.5), (1.4, 0.5)], 96)
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8; d = Vector((math.cos(a), math.sin(a), 0))
        h = cyl('h', tuple(d * 5.5 + Vector((0, 0, 18.5))), tuple(d * 8.5 + Vector((0, 0, 18.5))), 1.0, segs=16); apply_bool(ot, h); bpy.data.objects.remove(h, do_unlink=True)
    finish(ot, 'ss_hot', 'nox', N, F)
    it = rz('nox_itube', [(0.9, 2.2), (4.2, 2.2), (5.0, 3.2), (5.0, 26.5), (4.6, 26.5), (4.6, 3.4), (4.0, 2.6), (0.9, 2.6)], 96)
    for k in range(6):
        a = 2 * PI * k / 6; d = Vector((math.cos(a), math.sin(a), 0))
        h = cyl('h', tuple(d * 3.6 + Vector((0, 0, 6.0))), tuple(d * 6.0 + Vector((0, 0, 6.0))), 0.7, segs=12); apply_bool(it, h); bpy.data.objects.remove(h, do_unlink=True)
    finish(it, 'ss', 'nox', N, F)
    # --- metal shell: thread (rings), gasket, hex, upper sleeve with crimp, grommet
    prof = [(7.4, 24.0), (8.6, 24.0)]
    z = 25.0
    while z < 36.0:
        prof += [(9.3, z), (10.0, z + 0.45), (10.0, z + 0.6), (9.3, z + 1.05)]; z += 1.5
    prof += [(8.6, 36.2), (7.4, 36.2)]
    finish(rz('nox_thread', prof, 96), 'graphite', 'nox', N, F)
    finish(rz('nox_shell', [(4.9, 24.0), (7.4, 24.0), (7.4, 37.8), (8.5, 37.8), (8.5, 80.0), (8.0, 80.6), (4.6, 80.6), (4.6, 58.0), (7.6, 58.0), (7.6, 26.0), (4.9, 26.0)], 96),
           'ss', 'nox', N, F)
    finish(ringz('nox_gasket', 9.0, 13.4, 36.2, 37.8, 96), 'steel', 'nox', N, F)
    hx = hexz('nox_hex', 22.0, 37.8, 48.0, 1.0)
    hb = cyl('hb', (0, 0, 36), (0, 0, 50), 8.49, segs=96); apply_bool(hx, hb); bpy.data.objects.remove(hb, do_unlink=True)
    finish(hx, 'zinc', 'nox', N, F)
    for zc in (55.0, 70.0):
        g = rz('g', [(8.3, zc - 1.2), (9.0, zc - 1.2), (9.0, zc + 1.2), (8.3, zc + 1.2)], 96)
        sh = bpy.data.objects['nox_shell']; apply_bool(sh, g); bpy.data.objects.remove(g, do_unlink=True)
        sf = bpy.data.objects.get('nox_shell_f')
        if sf:
            g = rz('g', [(8.3, zc - 1.2), (9.0, zc - 1.2), (9.0, zc + 1.2), (8.3, zc + 1.2)], 96); apply_bool(sf, g); bpy.data.objects.remove(g, do_unlink=True)
    finish(rz('nox_grommet', [(2.6, 76.0), (4.6, 76.0), (4.6, 80.6), (7.8, 80.6), (7.8, 84.0), (6.0, 90.0), (3.6, 92.0), (2.6, 92.0)], 64), 'rubber', 'nox', N, F)
    # --- inside: insulators, talc seal, element (whole), contact clips, wires
    finish(rz('nox_ins1', [(2.3, 20.0), (4.5, 20.0), (4.5, 26.1), (7.55, 26.1), (7.55, 31.0), (2.3, 31.0)], 64), 'ceramic', 'nox', N, hatch=-45.0)
    finish(ringz('nox_talc', 2.3, 7.55, 31.0, 40.0, 64), 'talc', 'nox', N)
    finish(ringz('nox_ins2', 2.3, 7.55, 40.0, 57.8, 64), 'ceramic', 'nox', N, hatch=-45.0)
    finish(ringz('nox_ins3', 2.3, 4.55, 57.8, 74.0, 64), 'ceramic', 'nox', N, hatch=-45.0)
    el = boxc('nox_elem', (0, 0, 33.5), (4.2, 1.4, 61.0))
    finish(el, 'zirconia', 'nox', N, cut=False)
    finish(boxc('nox_elem_tip', (0, 0, 7.2), (4.7, 1.9, 8.4)), 'porous', 'nox', N, cut=False)
    finish(boxc('nox_elem_trace', (0, 0.72, 50.0), (0.5, 0.06, 22.0)), 'pt', 'nox', N, cut=False)
    for k, xc in enumerate((-1.4, 1.4)):
        for sy in (1, -1):
            cl = boxc(f'nox_clip{k}{sy}', (xc, sy * 0.95, 66.0), (0.9, 0.35, 14.0)); finish(cl, 'brass', 'nox', N, cut=False)
    for k, (xw, yw) in enumerate(((-1.6, 1.2), (0.0, 1.6), (1.6, 1.2), (-1.0, -1.4), (1.0, -1.4))):
        finish(cyl(f'nox_wire{k}', (xw, yw, 72.0), (xw * 0.6, yw * 0.6, 92.5), 0.45, segs=12), 'copper', 'nox', N)
    # --- gas inside the tubes (graphic), collection nox_gas
    gas = rz('nox_gasv', [(0.0, 0.5), (1.4, 0.5), (5.3, 0.5), (6.7, 2.0), (6.7, 24.0), (0.0, 24.0)], 96)
    for nm in ('nox_itube', 'nox_elem', 'nox_elem_tip'):
        tmp = dup(bpy.data.objects[nm], 'tmp'); apply_bool(gas, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(gas, 'gas', 'nox', G)
    # --- cable: from the grommet up to the control unit
    cab = bez((0, 0, 88), (0, 0, 150), (-70, 30, 200), (CU.x - 64, CU.y, CU.z + 4), 40)
    finish(sweep('nox_cable', cab, [3.4] * len(cab), segs=24), 'braid', 'nox', N, F)
    # --- control unit: aluminium housing with ribs, cover, mounting tabs, cable boot, connector, label
    hx0 = CU
    body = rbox('nox_cu', tuple(hx0), (84, 22, 58), 5.0, 'y')
    lid = rbox('nox_culid', tuple(hx0 + Vector((0, -12.2, 0))), (78, 2.6, 52), 4.0, 'y')
    body = union('nox_cu', [body, lid])
    for k in range(5):
        rb = box('rb', hx0.x - 30 + k * 15 - 1.2, hx0.x - 30 + k * 15 + 1.2, hx0.y + 10.8, hx0.y + 13.0, hx0.z - 24, hx0.z + 24)
        apply_bool(body, rb, 'UNION'); bpy.data.objects.remove(rb, do_unlink=True)
    for sx in (-1, 1):
        tb = rbox('tb', tuple(hx0 + Vector((sx * 50.0, 6.0, -18.0))), (20, 4, 18), 4.0, 'y')
        hb = cyl('hb', tuple(hx0 + Vector((sx * 53.0, 0, -18.0))), tuple(hx0 + Vector((sx * 53.0, 12, -18.0))), 3.4, segs=24)
        apply_bool(tb, hb); bpy.data.objects.remove(hb, do_unlink=True); apply_bool(body, tb, 'UNION'); bpy.data.objects.remove(tb, do_unlink=True)
    finish(body, 'alu', 'nox', N, cut=False)
    for sx in (-1, 1):
        finish(ringz('nox_cubush', 3.0, 4.6, 0.0, 5.0, 24), 'zinc', 'nox', N, cut=False)
        ob = bpy.data.objects['nox_cubush']; ob.data.transform(Matrix.Translation(hx0 + Vector((sx * 53.0, 3.6, -18.0))) @ rot_from_x((0, 1, 0)) @ Matrix.Rotation(-PI / 2, 4, 'Y')); ob.name = f'nox_cubush{sx}'
    boot = rz('nox_boot', [(0.0, 0.0), (8.0, 0.0), (8.0, 4.0), (5.0, 14.0), (3.6, 18.0), (0.0, 18.0)], 48)
    boot.data.transform(Matrix.Translation(hx0 + Vector((-42.0, 0, 4.0))) @ rot_from_x((-1, 0, 0)) @ Matrix.Rotation(PI / 2, 4, 'Y'))
    finish(boot, 'rubber', 'nox', N, cut=False)
    conn = rbox('nox_conn', tuple(hx0 + Vector((50.0, 0.0, 6.0))), (18, 18, 30), 6.0, 'x')
    sock = rbox('sock', tuple(hx0 + Vector((56.0, 0.0, 6.0))), (14, 13, 25), 5.0, 'x'); apply_bool(conn, sock); bpy.data.objects.remove(sock, do_unlink=True)
    finish(conn, 'plastic', 'nox', N, cut=False)
    for k in range(5):
        finish(cyl(f'nox_cpin{k}', tuple(hx0 + Vector((48.0, 0, -4.0 + k * 5.0))), tuple(hx0 + Vector((60.0, 0, -4.0 + k * 5.0))), 0.6, segs=12), 'brass', 'nox', N, cut=False)
    finish(box('nox_label', hx0.x - 30, hx0.x + 26, hx0.y - 13.8, hx0.y - 13.4, hx0.z - 14, hx0.z + 18), 'label', 'nox', N, cut=False)
    for k in range(6):
        finish(box(f'nox_lbar{k}', hx0.x - 26, hx0.x - 26 + (44 if k % 2 == 0 else 30), hx0.y - 13.9, hx0.y - 13.75, hx0.z + 12 - k * 4.0, hx0.z + 13.4 - k * 4.0), 'dark', 'nox', N, cut=False)
    build_cell(C['nox_cell'], C['nox_cell_gas'])


def build_cell(K, KG):
    """schematic section of the element tip, magnified (not to scale): layers along Z, element axis along X (tip at x = 0), width along Y."""
    X0 = 1000.0; Wd = 30.0
    def lay(name, x0, x1, z0, z1, key, hatch=45.0, holes=()):
        b = box(name, X0 + x0, X0 + x1, -Wd / 2, Wd / 2, z0, z1)
        for (hx0, hx1, hz0, hz1) in holes:
            c = box('c', X0 + hx0, X0 + hx1, -Wd / 2 + 3.0, Wd / 2 - 3.0, hz0, hz1); apply_bool(b, c); bpy.data.objects.remove(c, do_unlink=True)
        return finish(b, key, 'cell', K, hatch=hatch)
    L = 70.0
    lay('cell_heat', 0, L, 0, 7, 'ceramic', 45.0, holes=[(6 + k * 9, 9 + k * 9, 2.6, 4.6) for k in range(6)])     # alumina with the heater
    for k in range(6):
        finish(box(f'cell_htr{k}', X0 + 6 + k * 9, X0 + 9 + k * 9, -Wd / 2 + 4, Wd / 2 - 4, 2.6, 4.6), 'heater', 'cell', K)
    lay('cell_z1', 0, L, 7, 11, 'zirconia', -45.0)
    lay('cell_z2', 0, L, 11, 17, 'zirconia2', 45.0, holes=[(14.0, L + 1, 12.0, 17.0)])       # reference air duct (open at the far end)
    lay('cell_z3', 0, L, 17, 21, 'zirconia', -45.0)
    lay('cell_sp', 0, L, 21, 27, 'zirconia2', 45.0, holes=[(4.0, 24.0, 21.0, 27.0), (28.0, 44.0, 21.0, 27.0), (-1.0, 4.0, 21.0, 27.0), (24.0, 28.0, 21.0, 27.0)])
    lay('cell_top', 0, L, 27, 32, 'zirconia', -45.0)
    finish(box('cell_db1', X0 + 0.0, X0 + 4.0, -Wd / 2 + 3, Wd / 2 - 3, 21.0, 27.0), 'porous', 'cell', K)       # diffusion barriers
    finish(box('cell_db2', X0 + 24.0, X0 + 28.0, -Wd / 2 + 3, Wd / 2 - 3, 21.0, 27.0), 'porous', 'cell', K)
    for nm, (x0, x1, z0, z1) in (('cell_e_out', (5.0, 23.0, 32.0, 33.4)), ('cell_e_in', (5.0, 23.0, 25.6, 27.0)), ('cell_e_aux', (29.0, 43.0, 25.6, 27.0)),
                                 ('cell_e_ref', (30.0, 42.0, 15.8, 17.0))):
        finish(box(nm, X0 + x0, X0 + x1, -Wd / 2 + 4, Wd / 2 - 4, z0, z1), 'electrode', 'cell', K)
    finish(box('cell_e_meas', X0 + 31.0, X0 + 41.0, -Wd / 2 + 4, Wd / 2 - 4, 21.0, 22.2), 'pt', 'cell', K)
    for nm, key, (x0, x1, z0, z1) in (('cell_g1', 'gas_c', (4.0, 24.0, 21.0, 25.6)), ('cell_g2', 'nox_c', (28.0, 44.0, 22.2, 25.6)), ('cell_air', 'air_c', (14.0, L, 12.0, 15.8))):
        g = box(nm, X0 + x0, X0 + x1, -Wd / 2 + 3, Wd / 2 - 3, z0, z1)
        for o in [o for o in K.objects if o.name.startswith('cell_e')]:
            tmp = dup(o, 'tmp'); apply_bool(g, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
        finish(g, key, 'cell', KG)
    # stand the element up (tip at the bottom, like the probe): x -> z, layers along -x
    R = Matrix.Translation((X0, 0, 0)) @ Matrix.Rotation(-PI / 2, 4, 'Y') @ Matrix.Translation((-X0, 0, 0))
    for o in list(K.objects) + list(KG.objects): o.data.transform(R)


# =========================================================================== 4. the whole system (A-ans): exhaust line + injector + mixer + SCR + NOx sensors + tank
"""Assembly for the films: vertical exhaust line (gases flow down): inlet pipe from the turbocharger with the upstream NOx sensor, oxidation
catalyst (DOC), mixing pipe with the AdBlue injector (appended from inj.blend, at 45 degrees) and the mixer vanes, SCR catalyst + ammonia slip
catalyst, outlet pipe with the downstream NOx sensor; the tank (appended from tank.blend) at the lower left with the heated line up to the
injector. Gas volume with the colour along the line (NOx orange -> with ammonia -> clean), spray, white deposits (collection ans_dep)."""
INJ_P = Vector((44.0, 0.0, 300.0))                 # injector tip (on the mixing pipe wall)
INJ_U = Vector((0.70711, 0.0, 0.70711))            # injector axis, tip -> top
TANK_O = Vector((-450.0, 40.0, -360.0))           # tank origin in the assembly


def mat_channels(name, col, pitch, wall_frac=0.16):
    """cut face of a honeycomb brick: straight channels along Z (stripes in X)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85
    tc = _p(nt, 'ShaderNodeTexCoord'); sx = _p(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    m1 = _p(nt, 'ShaderNodeMath', operation='MULTIPLY'); m1.inputs[1].default_value = 1.0 / pitch; nt.links.new(sx.outputs['X'], m1.inputs[0])
    fr = _p(nt, 'ShaderNodeMath', operation='FRACT'); nt.links.new(m1.outputs[0], fr.inputs[0])
    lt = _p(nt, 'ShaderNodeMath', operation='LESS_THAN'); lt.inputs[1].default_value = 1.0 - wall_frac; nt.links.new(fr.outputs[0], lt.inputs[0])
    mx = _p(nt, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*[c * 1.0 for c in col], 1); mx.inputs[7].default_value = (*[c * 0.35 for c in col], 1)
    nt.links.new(lt.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    m['col'] = list(col)
    return m


def mat_gas_grad(name):
    """graphic gas inside the exhaust line: colour along Z (orange NOx -> violet with ammonia after the injector -> pale green clean)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    nt = m.node_tree; nt.nodes.clear()
    tc = _p(nt, 'ShaderNodeTexCoord'); sx = _p(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sx.inputs[0])
    mr = _p(nt, 'ShaderNodeMapRange'); mr.inputs[1].default_value = -60.0; mr.inputs[2].default_value = 560.0; nt.links.new(sx.outputs['Z'], mr.inputs[0])
    cr = _p(nt, 'ShaderNodeValToRGB'); el = cr.color_ramp.elements
    el[0].position = 0.0; el[0].color = (0.55, 1.0, 0.70, 1); el[1].position = 1.0; el[1].color = (1.0, 0.50, 0.10, 1)
    e2 = el.new(0.20); e2.color = (0.55, 1.0, 0.70, 1)
    e3 = el.new(0.36); e3.color = (0.62, 0.55, 1.0, 1)
    e4 = el.new(0.58); e4.color = (1.0, 0.50, 0.10, 1)
    nt.links.new(mr.outputs[0], cr.inputs[0])
    pb = _p(nt, 'ShaderNodeBsdfPrincipled'); pb.inputs['Base Color'].default_value = (0, 0, 0, 1)
    nt.links.new(cr.outputs[0], pb.inputs['Emission Color']); pb.inputs['Emission Strength'].default_value = 0.9
    tr = _p(nt, 'ShaderNodeBsdfTransparent'); mx = _p(nt, 'ShaderNodeMixShader'); mx.inputs[0].default_value = 0.55
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2])
    out = _p(nt, 'ShaderNodeOutputMaterial'); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m['col'] = [1.0, 0.5, 0.1]; m['liquid'] = 1
    return m


def append_part(part, colls, M_, prefix):
    """append the objects of some collections of out/<part>.blend, transform them with M_, put them in new collections prefix+name."""
    path = os.path.join(OUT, part + '.blend'); out = {}
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c in colls]
    for c in dst.collections:
        nc = new_coll(prefix + c.name); out[c.name] = nc
        for ob in list(c.objects):
            ob.data = ob.data.copy(); ob.data.transform(M_); ob.matrix_world = Matrix.Identity(4)
            nc.objects.link(ob)
        bpy.data.collections.remove(c)
    return out


def nox_probe_simple(name, tip, d, cab_end, coll, front):
    """NOx probe as on the car (hex, thread, sleeve, boot, cable to a control unit box); tip at `tip`, axis d pointing out of the pipe."""
    d = Vector(d).normalized(); Mx = Matrix.Translation(tip) @ rot_from_x(d)
    def rx(nm, prof, segs=48):
        o = revolve_x(nm, prof, segs); o.data.transform(Mx); return o
    parts = [(rx(name + '_tube', [(0.0, 0.0), (0.0, 6.6), (26.0, 7.2), (26.0, 0.0)]), 'ss_hot'),
             (rx(name + '_thread', [(24.0, 0.0), (24.0, 9.8), (36.0, 9.8), (36.0, 0.0)]), 'graphite'),
             (rx(name + '_sleeve', [(46.0, 0.0), (46.0, 8.4), (80.0, 8.4), (80.0, 0.0)]), 'ss'),
             (rx(name + '_boot', [(80.0, 0.0), (80.0, 7.6), (90.0, 5.8), (94.0, 3.6), (94.0, 0.0)]), 'rubber')]
    hx = prism_x(name + '_hex', 6, 11.0, 37.8, 46.0, rot=0.3); hx.data.transform(Mx); parts.append((hx, 'zinc'))
    for o, k in parts: finish(o, k, 'ans', coll, front, cut=False)
    p0 = tip + d * 94.0
    cab = bez(tuple(p0), tuple(p0 + d * 60.0), tuple(Vector(cab_end) + Vector((0, 0, -40))), tuple(cab_end), 24)
    finish(sweep(name + '_cable', cab, [3.2] * len(cab), segs=16), 'braid', 'ans', coll, front, cut=False)
    cu = rbox(name + '_cu', tuple(Vector(cab_end) + Vector((42.0, 0, 0))), (84, 22, 56), 5.0, 'y'); finish(cu, 'alu', 'ans', coll, front, cut=False)
    lb = box(name + '_lbl', cab_end[0] + 14, cab_end[0] + 70, cab_end[1] - 11.6, cab_end[1] - 11.2, cab_end[2] - 18, cab_end[2] + 18)
    finish(lb, 'label', 'ans', coll, front, cut=False)


def build_ans():
    C = {k: new_coll(k) for k in ('ans', 'ans_front', 'ans_gas', 'ans_spray', 'ans_dep')}
    A, F = C['ans'], C['ans_front']; mm = mats()
    M['brick_doc_cut'] = mat_channels('brick_doc_cut', (0.80, 0.76, 0.66), 2.2)
    M['brick_scr_cut'] = mat_channels('brick_scr_cut', (0.70, 0.78, 0.72), 2.2)
    M['brick_asc_cut'] = mat_channels('brick_asc_cut', (0.62, 0.66, 0.74), 2.2)
    for k, col in (('brick_doc', (0.80, 0.76, 0.66)), ('brick_scr', (0.70, 0.78, 0.72)), ('brick_asc', (0.62, 0.66, 0.74))):
        M[k] = mat_surf(k, col, 0.85)
    M['gas_grad'] = mat_gas_grad('gas_grad')
    T = 1.6    # wall
    # outer profile of the exhaust line (r, z) from bottom to top, then the inner one
    OUTP = [(30.0, -210.0), (30.0, -42.0), (80.0, -18.0), (80.0, 122.0), (45.0, 146.0), (45.0, 332.0), (80.0, 354.0), (80.0, 452.0), (30.0, 476.0), (30.0, 560.0)]
    prof = OUTP + [(r - T, z) for (r, z) in reversed(OUTP)]
    shell = rz('ans_shell', prof, 128)
    boss = cyl('ans_boss', tuple(INJ_P + INJ_U * 2.0), tuple(INJ_P - INJ_U * 30.0), 24.0, segs=64)
    bh = cyl('bh', tuple(INJ_P + INJ_U * 30.0), tuple(INJ_P - INJ_U * 40.0), 11.0, segs=48)
    shell = union('ans_shell', [shell, boss]); apply_bool(shell, bh); bpy.data.objects.remove(bh, do_unlink=True)
    ins = rz('ins', [(0.0, -220.0)] + [(r - T + 0.01, z) for (r, z) in OUTP] + [(0.0, 570.0)], 128)
    sh2 = bpy.data.objects['ans_shell']
    # trim the boss inside the pipe
    tmp = dup(ins, 'tmp'); apply_bool(sh2, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(sh2, 'ss_hot', 'ans', A, F, ang=40)
    for zf in (560.0, -210.0):
        finish(rz('ans_fl', [(28.0, zf - 4), (52.0, zf - 4), (52.0, zf + 4), (28.0, zf + 4)], 96), 'steel', 'ans', A, F)
    # bricks
    finish(ringz('ans_doc', 0.0, 77.0, 358.0, 448.0, 128), 'brick_doc', 'ans', A)
    finish(ringz('ans_scr', 0.0, 77.0, 32.0, 116.0, 128), 'brick_scr', 'ans', A)
    finish(ringz('ans_asc', 0.0, 77.0, -12.0, 26.0, 128), 'brick_asc', 'ans', A)
    for nm, z0, z1 in (('ans_matd', 358.0, 448.0), ('ans_mats', -12.0, 116.0)):
        finish(ringz(nm, 77.0, 78.35, z0, z1, 128), 'graphite', 'ans', A)
    # mixer: ring + 8 swirl vanes
    finish(ringz('ans_mixring', 40.0, 43.3, 226.0, 254.0, 96), 'ss', 'ans', A)
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 16
        v = box('ans_vane', 6.0, 41.0, -0.8, 0.8, -13.0, 13.0)
        v.data.transform(Matrix.Translation((0, 0, 240.0)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(35), 4, 'X'))
        finish(v, 'ss', 'ans', A)
    finish(ringz('ans_hub', 0.0, 7.0, 228.0, 252.0, 32), 'ss', 'ans', A)
    # gas volume (minus bricks, mixer)
    gas = rz('ans_gasv', [(0.0, -205.0)] + [(r - T - 0.4, max(-205.0, min(555.0, z))) for (r, z) in OUTP] + [(0.0, 555.0)], 128)
    for nm in ('ans_doc', 'ans_scr', 'ans_asc', 'ans_mixring', 'ans_hub', 'ans_matd', 'ans_mats'):
        tmp = dup(bpy.data.objects[nm], 'tmp'); apply_bool(gas, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    for ob in [o for o in A.objects if o.name.startswith('ans_vane')]:
        tmp = dup(ob, 'tmp'); apply_bool(gas, tmp); bpy.data.objects.remove(tmp, do_unlink=True)
    finish(gas, 'gas_grad', 'ans', C['ans_gas'])
    # injector from inj.blend: local Z axis -> INJ_U, tip at INJ_P
    Mi = Matrix.Translation(INJ_P) @ Vector((0, 0, 1)).rotation_difference(INJ_U).to_matrix().to_4x4()
    IJ = append_part('inj', ('inj', 'inj_front', 'inj_liq', 'inj_mount', 'inj_mount_front'), Mi, 'ans_')
    # spray: two jets along the injector axis into the pipe, longer
    rnd = random.Random(11); D = []
    for s in (+1, -1):
        a = math.radians(14.0) * s
        ax = (Matrix.Rotation(a, 3, 'Y') @ Vector((0, 0, -1)))
        ax = (Vector((0, 0, 1)).rotation_difference(INJ_U).to_matrix() @ ax).normalized()
        u, v, _ = frame_of(ax)
        for i in range(700):
            t = rnd.random() ** 0.85; L = 4.0 + t * 110.0; spread = math.radians(3 + 9 * t)
            ph = rnd.random() * 2 * PI; rr = math.tan(spread) * L * math.sqrt(rnd.random())
            p = INJ_P + ax * L + (u * math.cos(ph) + v * math.sin(ph)) * rr
            if p.z < 200 or (p.x ** 2 + p.y ** 2) ** 0.5 > 41: continue
            D.append((tuple(p), 0.25 + 0.7 * (1 - t) * rnd.random()))
    sp = droplets('ans_spray', D); sp.data.materials.append(mm['adblue_s']); move_to(sp, C['ans_spray'])
    # deposits (simulated state): lumps on vanes, at the injector tip, on the wall below the mixer
    rnd = random.Random(5); D = []
    for i in range(160):
        a = rnd.random() * 2 * PI; r = 41.5; z = 150 + rnd.random() * 70
        D.append(((r * math.cos(a), r * math.sin(a), z), 1.2 + 2.6 * rnd.random()))
    for i in range(120):
        a = 2 * PI * rnd.randrange(8) / 8 + PI / 16 + rnd.uniform(-0.15, 0.15); r = rnd.uniform(10, 38); z = 240 + rnd.uniform(-8, 8)
        D.append(((r * math.cos(a), r * math.sin(a), z), 0.9 + 1.8 * rnd.random()))
    for i in range(40):
        p = INJ_P + Vector((rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-6, 2)))
        D.append((tuple(p), 1.0 + 2.0 * rnd.random()))
    dp = droplets('ans_dep', D, sub=1); dp.data.materials.append(mm['filter']); smooth(dp); move_to(dp, C['ans_dep'])
    # tank from tank.blend + heated line from the module outlet to the injector inlet
    TK = append_part('tank', ('tank', 'tank_front', 'tank_liq', 'tank_cap'), Matrix.Translation(TANK_O), 'ans_')
    inlet = INJ_P + INJ_U * 97.0
    p0 = TANK_O + Vector((-60.0 + 250.0, 90.0, -38.0 - 18.0))
    path = bez(tuple(p0), tuple(p0 + Vector((120.0, 0, 0))), tuple(inlet + INJ_U * 220.0 + Vector((0, 40.0, 0))), tuple(inlet + INJ_U * 8.0), 60)
    finish(sweep('ans_line', path, [6.0] * len(path), segs=20), 'sleeve', 'ans', A, F, cut=False)
    finish(rbox('ans_lqc', tuple(inlet + INJ_U * 14.0), (16, 16, 26), 4.0, 'z'), 'plastic', 'ans', A, F, cut=False) if False else None
    # coolant hoses from the injector spigots, going up and out of frame
    for k, side in enumerate((+1, -1)):
        sp0 = Mi @ Vector((24.0, side * 8.2, 54.0))
        hp = bez(tuple(sp0), tuple(sp0 + INJ_U * 40.0), tuple(sp0 + Vector((60.0, side * 20.0, 160.0))), tuple(sp0 + Vector((90.0, side * 30.0, 300.0))), 24)
        finish(sweep(f'ans_chose{k}', hp, [5.2] * len(hp), segs=20), 'rubber', 'ans', A, F, cut=False)
    # NOx sensors: upstream (inlet pipe) and downstream (outlet pipe), in the back half, with cables to their control units
    for nm, z, cu in (('ans_nox1', 505.0, (120.0, 90.0, 610.0)), ('ans_nox2', -120.0, (120.0, 90.0, -40.0))):
        a = math.radians(55.0); d = Vector((math.cos(a), math.sin(a), 0.25)).normalized()
        nox_probe_simple(nm, Vector((math.cos(a) * 10.0, math.sin(a) * 10.0, z)), d, cu, A, F)
    # temperature sensor before the injector (on the DOC outlet cone) - simple
    for nm, z in (('ans_t1', 340.0),):
        d = Vector((0.0, 1.0, 0.0)); Mt = Matrix.Translation((0, 46.0, z)) @ rot_from_x(d)
        for k_, prof in enumerate(([(-20.0, 0.0), (-20.0, 1.6), (10.0, 1.6), (10.0, 0.0)], [(10.0, 0.0), (10.0, 7.0), (20.0, 7.0), (20.0, 0.0)], [(20.0, 0.0), (20.0, 3.0), (60.0, 3.0), (60.0, 0.0)])):
            o = revolve_x(f'{nm}_{k_}', prof, 24); o.data.transform(Mt); finish(o, ('ss', 'zinc', 'ss')[k_], 'ans', A, F, cut=False)


# =========================================================================== scene: lights, cameras, render
def cam_dir(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    return Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), -math.sin(p)))


def world_and_lights(yaw=-20.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']
    tc = _p(nt, 'ShaderNodeTexCoord'); sx = _p(nt, 'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sx.inputs[0])
    az = _p(nt, 'ShaderNodeMath', operation='ARCTAN2'); nt.links.new(sx.outputs['Y'], az.inputs[0]); nt.links.new(sx.outputs['X'], az.inputs[1])
    el = sx.outputs['Z']
    def mr(src, a0, a1, b0=0.0, b1=1.0):
        m = _p(nt, 'ShaderNodeMapRange'); m.clamp = True
        m.inputs[1].default_value = a0; m.inputs[2].default_value = a1; m.inputs[3].default_value = b0; m.inputs[4].default_value = b1
        nt.links.new(src, m.inputs[0]); return m.outputs[0]
    def mul(a_, b_):
        m = _p(nt, 'ShaderNodeMath', operation='MULTIPLY'); nt.links.new(a_, m.inputs[0])
        if isinstance(b_, float): m.inputs[1].default_value = b_
        else: nt.links.new(b_, m.inputs[1])
        return m.outputs[0]
    def add(a_, b_):
        m = _p(nt, 'ShaderNodeMath', operation='ADD'); nt.links.new(a_, m.inputs[0]); nt.links.new(b_, m.inputs[1]); return m.outputs[0]
    d = cam_dir(yaw, 0); cam_back = math.atan2(-d.y, -d.x)
    def box_light(center, half, e0, e1, gain):
        dd = _p(nt, 'ShaderNodeMath', operation='SUBTRACT'); nt.links.new(az.outputs[0], dd.inputs[0]); dd.inputs[1].default_value = center
        wr = _p(nt, 'ShaderNodeMath', operation='WRAP'); nt.links.new(dd.outputs[0], wr.inputs[0]); wr.inputs[1].default_value = PI; wr.inputs[2].default_value = -PI
        ab = _p(nt, 'ShaderNodeMath', operation='ABSOLUTE'); nt.links.new(wr.outputs[0], ab.inputs[0])
        h = mr(ab.outputs[0], half, half * 0.55, 0.0, 1.0)
        v = mul(mr(el, e0, e0 + 0.08), mr(el, e1, e1 - 0.08))
        return mul(mul(h, v), gain)
    L = box_light(cam_back, math.radians(13), -0.35, 0.70, 2.6)
    L = add(L, box_light(cam_back + math.radians(68), math.radians(9), -0.25, 0.75, 2.0))
    L = add(L, box_light(cam_back - math.radians(72), math.radians(8), -0.25, 0.75, 1.7))
    L = add(L, box_light(cam_back + math.radians(180), math.radians(25), -0.10, 0.60, 0.9))
    L = add(L, mul(mr(el, 0.80, 0.95), 1.5))
    tot = add(L, mr(el, -0.6, 0.9, 0.02, 0.20))
    nt.links.new(tot, bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    for name, rot, en, ang in (('key', (math.radians(50), 0, math.radians(-34)), 2.5, 9), ('rim', (math.radians(66), 0, math.radians(150)), 1.6, 6),
                               ('fill', (math.radians(80), 0, math.radians(32)), 0.75, 30), ('fill_r', (math.radians(62), 0, math.radians(60)), 1.0, 14),
                               ('low', (math.radians(80), 0, math.radians(-8)), 0.9, 16)):
        ld = bpy.data.lights.new(name, 'SUN'); ld.energy = en; ld.angle = math.radians(ang)
        lo = bpy.data.objects.new(name, ld); lo.rotation_euler = rot; sc.collection.objects.link(lo)


def setup_render():
    sc = bpy.context.scene; r = sc.render
    r.engine = 'CYCLES'; r.resolution_x = W; r.resolution_y = H; r.resolution_percentage = 100; r.film_transparent = True
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
    cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 8; cy.glossy_bounces = 4; cy.diffuse_bounces = 3; cy.transmission_bounces = 2; cy.transparent_max_bounces = 12
    cy.caustics_reflective = False; cy.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'


BUILDERS = {'inj': build_inj, 'tank': build_tank, 'nox': build_nox, 'ans': build_ans}


def build(part):
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.unit_settings.system = 'NONE'
    mats(); BUILDERS[part]()
    for ob in list(sc.collection.objects):
        if ob.type == 'MESH': print('  stray', ob.name); bpy.data.objects.remove(ob, do_unlink=True)
    world_and_lights(); setup_render()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, part + '.blend'))
    nf = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
    print('saved', part, len(bpy.data.objects), 'objects,', nf, 'faces in %.0fs' % (time.time() - t0))


# shot: vis collections, camera (yaw, pitch, target, distance, field width in mm at the target), optional roll
SHOTS = {
    'inj': {
        'ext':     dict(vis=['inj', 'inj_front'], yaw=-28, pitch=14, tgt=(-4, 0, 50), dist=900, field=112),
        'ext2':    dict(vis=['inj', 'inj_front'], yaw=150, pitch=18, tgt=(2, 0, 50), dist=900, field=112),
        'sec':     dict(vis=['inj', 'inj_liq'], yaw=-14, pitch=10, tgt=(-4, 0, 50), dist=900, field=108),
        'sec_dry': dict(vis=['inj'], yaw=-14, pitch=10, tgt=(-4, 0, 50), dist=900, field=108),
        'sec_mnt': dict(vis=['inj', 'inj_liq', 'inj_mount', 'inj_spray'], yaw=-14, pitch=10, tgt=(-2, 0, 22), dist=1100, field=140),
        'ext_mnt': dict(vis=['inj', 'inj_front', 'inj_mount', 'inj_mount_front', 'inj_spray'], yaw=-28, pitch=12, tgt=(-2, 0, 25), dist=1100, field=150),
        'tip':     dict(vis=['inj', 'inj_liq', 'inj_spray'], yaw=-6, pitch=4, tgt=(0, 0, 6), dist=600, field=30),
        'coil':    dict(vis=['inj', 'inj_liq'], yaw=-6, pitch=6, tgt=(0, 0, 62), dist=600, field=42),
    },
}


def make_cam(spec):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam'); cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36.0; cd.clip_start = 5.0; cd.clip_end = 20000.0
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    d = cam_dir(spec['yaw'], spec['pitch']); tgt = Vector(spec['tgt'])
    co.location = tgt - d * spec['dist']
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cd.lens = 36.0 * spec['dist'] / spec['field']
    sc.camera = co
    return co


def open_part(part):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, part + '.blend'))


def shot(part, name, spp=None, pct=100, out=None, reopen=True):
    if reopen: open_part(part)
    spec = SHOTS[part][name]; sc = bpy.context.scene
    for c in bpy.data.collections: c.hide_render = c.name not in spec['vis']
    make_cam(spec)
    sc.render.resolution_percentage = int(pct); sc.cycles.samples = int(spp or spec.get('spp', 64))
    sc.render.filepath = out or os.path.join(OUT, f'{part}_{name}.png')
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'DONE {part}_{name} {time.time() - t:.0f}s', flush=True)


def shots(part, names=None):
    open_part(part)
    for n in (names or list(SHOTS[part])):
        if os.path.exists(os.path.join(OUT, f'{part}_{n}.png')): continue
        shot(part, n, reopen=False)
        for o in [o for o in bpy.data.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o, do_unlink=True)


def project(co, p):
    sc = bpy.context.scene
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(sc, co, Vector(p))
    return [round(v.x * W, 1), round((1 - v.y) * H, 1)]


def info(part, anchors):
    open_part(part); D = {}
    for n, spec in SHOTS[part].items():
        co = make_cam(spec); bpy.context.view_layer.update()
        D[n] = {k: project(co, p) for k, p in anchors.items()}
        bpy.data.objects.remove(co, do_unlink=True)
    json.dump(D, open(os.path.join(OUT, f'{part}_info.json'), 'w'), indent=1)
    print('info', part, len(D))


SHOTS['tank'] = {
    'ext':    dict(vis=['tank', 'tank_front', 'tank_cap'], yaw=-30, pitch=22, tgt=(5, 0, 190), dist=4200, field=600),
    'sec':    dict(vis=['tank', 'tank_liq', 'tank_cap'], yaw=-14, pitch=16, tgt=(5, 0, 190), dist=4200, field=580),
    'below':  dict(vis=['tank', 'tank_front', 'tank_cap'], yaw=-35, pitch=-28, tgt=(-20, 0, 60), dist=4200, field=560),
    'unit':   dict(vis=['tank', 'tank_liq'], yaw=-10, pitch=10, tgt=(-60, 0, 30), dist=3000, field=165),
    'pump':   dict(vis=['tank', 'tank_liq'], yaw=-8, pitch=8, tgt=(-55, 0, -36), dist=3000, field=175),
    'filler': dict(vis=['tank', 'tank_liq', 'tank_cap'], yaw=-12, pitch=10, tgt=(55, 0, 300), dist=3000, field=230),
}
SHOTS['ans'] = {
    'ext':     dict(vis=['ans', 'ans_front', 'ans_inj', 'ans_inj_front', 'ans_inj_mount', 'ans_inj_mount_front', 'ans_tank', 'ans_tank_front', 'ans_tank_cap'],
                    yaw=-22, pitch=12, tgt=(-220, 0, 130), dist=9000, field=900),
    'sec':     dict(vis=['ans', 'ans_gas', 'ans_spray', 'ans_inj', 'ans_inj_liq', 'ans_inj_mount', 'ans_tank', 'ans_tank_liq', 'ans_tank_cap'],
                    yaw=-12, pitch=8, tgt=(-220, 0, 130), dist=9000, field=900),
    'exh':     dict(vis=['ans', 'ans_gas', 'ans_spray', 'ans_inj', 'ans_inj_liq', 'ans_inj_mount'], yaw=-12, pitch=6, tgt=(20, 0, 190), dist=6000, field=470),
    'exh_ext': dict(vis=['ans', 'ans_front', 'ans_inj', 'ans_inj_front', 'ans_inj_mount', 'ans_inj_mount_front'], yaw=-26, pitch=10, tgt=(20, 0, 190), dist=6000, field=470),
    'mix':     dict(vis=['ans', 'ans_gas', 'ans_spray', 'ans_inj', 'ans_inj_liq', 'ans_inj_mount'], yaw=-10, pitch=5, tgt=(20, 0, 255), dist=4000, field=230),
    'mix_dep': dict(vis=['ans', 'ans_gas', 'ans_dep', 'ans_inj', 'ans_inj_liq', 'ans_inj_mount'], yaw=-10, pitch=5, tgt=(20, 0, 255), dist=4000, field=230),
    'scr':     dict(vis=['ans', 'ans_gas'], yaw=-10, pitch=8, tgt=(0, 0, 50), dist=4000, field=260),
    'doc':     dict(vis=['ans', 'ans_gas'], yaw=-10, pitch=8, tgt=(0, 0, 420), dist=4000, field=260),
}

SHOTS['nox'] = {
    'ext':   dict(vis=['nox', 'nox_front'], yaw=-24, pitch=10, tgt=(35, 0, 140), dist=2600, field=225),
    'probe': dict(vis=['nox', 'nox_front'], yaw=-30, pitch=12, tgt=(0, 0, 45), dist=1500, field=72),
    'sec':   dict(vis=['nox', 'nox_gas'], yaw=-10, pitch=6, tgt=(0, 0, 46), dist=1500, field=60),
    'tip':   dict(vis=['nox', 'nox_gas'], yaw=-8, pitch=4, tgt=(0, 0, 14), dist=1500, field=28),
    'cell':  dict(vis=['nox_cell', 'nox_cell_gas'], yaw=-16, pitch=5, tgt=(984, 0, 34), dist=1500, field=66),
    'unit':  dict(vis=['nox', 'nox_front'], yaw=-14, pitch=6, tgt=(70, 30, 235), dist=1800, field=150),
}

ANCHORS = {
    'ans': {'tank': (TANK_O.x - 120, 0, TANK_O.z + 100), 'tcap': (TANK_O.x + 88, 0, TANK_O.z + 470), 'pump': (TANK_O.x - 60, 0, TANK_O.z - 38),
            'unit': (TANK_O.x - 60, 0, TANK_O.z + 40), 'line': (-60.0, 60.0, 30.0), 'inj': (INJ_P.x + 35, 0, INJ_P.z + 35), 'tip': (INJ_P.x, 0, INJ_P.z),
            'spray': (12.0, 0, 262.0), 'mix': (-20.0, 0, 240.0), 'doc': (-40.0, 0, 405.0), 'scr': (-40.0, 0, 80.0), 'asc': (-40.0, 0, 6.0),
            'nox1': (17.0, 25.0, 508.0), 'nox2': (17.0, 25.0, -117.0), 'cu1': (150.0, 80.0, 610.0), 'cu2': (150.0, 80.0, -40.0), 'inlet': (0.0, 0, 545.0),
            'outlet': (0.0, 0, -195.0), 't1': (0.0, 50.0, 340.0), 'gas_in': (0.0, 0, 500.0), 'gas_out': (0.0, 0, -150.0), 'cool': (INJ_P.x + 80, 0, INJ_P.z + 150)},
    'inj': {'tip': (0, 0, 0.5), 'holes': (0.5, 0, 0.9), 'needle': (0, 0, 20), 'ball': (0, 0, 2.4), 'arm': (-3.0, 0, 55), 'coil': (-9.2, 0, 60), 'core': (-3.5, 0, 68),
            'spring': (0.6, 0, 64), 'filter': (-3.0, 0, 84), 'inlet': (0, 0, 96), 'coolant': (-11, 0, 30), 'spig': (24, 8.2, 52), 'conn': (-30, 0, 70),
            'pins': (-28, 0, 60.2), 'flange': (-18, 0, 11), 'jacket': (-16, 0, 30), 'clamp': (-24.6, 0, 9), 'gasket': (-20, 0, 5.8), 'funnel': (-12.2, 0, -20),
            'spray': (0, 0, -45), 'om': (-15, 0, 52)},
    'tank': {'shell': (-190, 0, 120), 'adblue': (-140, 0, 60), 'level': (-150, 0, LEVEL), 'cap': (88, 0, 470), 'head': (63, 0, 430), 'hose': (62, 0, 300),
             'flap': (30, 0, 124), 'baffle': (100, 0, 90), 'bline': (80, 40, 380), 'filter': (UX - 54, 0, 26), 'heater': (UX - 40, 0, 45), 'ptc': (UX - 27, 0, 30),
             'duct': (UX - 10, 0, 130), 'transd': (UX, 0, 38), 'ntc': (UX + 18.5, 0, 46), 'bayonet': (UX - 92, 0, -7), 'module': (UX - 20, 0, -61),
             'pump1': (UX - 32, 0, -45), 'pump2': (UX + 30, 0, -45), 'outlet': (UX + 96, 28, -38), 'line': (UX + 200, 60, -50), 'conn': (UX - 80, 28, -30),
             'tab': (206, 0, 81)},
    'nox': {'otube': (-7.2, 0, 12), 'holes_o': (-7.0, 0, 18.5), 'itube': (-4.8, 0, 8), 'holes_i': (-4.8, 0, 6), 'elem': (-2.1, 0, 30), 'tipl': (-2.3, 0, 7),
            'thread': (-10, 0, 30), 'gasket': (-13.4, 0, 37), 'hex': (-11, 0, 43), 'ins': (-5.2, 0, 50), 'talc': (-5.4, 0, 35.5), 'clips': (-1.4, 0, 66),
            'grommet': (-7.8, 0, 82), 'cable': (-40, 25, 190), 'cu': (70, 35, 262), 'conn': (120, 46, 241), 'tabs': (123, 52, 217), 'label': (70, 32, 235),
            'c_in': (976, 0, 0), 'c_db1': (973, 0, 2), 'c_ch1': (976, 0, 14), 'c_db2': (973, 0, 26), 'c_ch2': (976, 0, 41.5), 'c_eout': (967, 0, 14),
            'c_ein': (973.4, 0, 14), 'c_emeas': (978.4, 0, 32.5), 'c_air': (986, 0, 60), 'c_eref': (983.4, 0, 36), 'c_heat': (996.4, 0, 35), 'c_zr': (981, 0, 50)},
}


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'build': build(a[1])
    elif a[0] == 'shot': shot(a[1], a[2], *(a[3:6]))
    elif a[0] == 'shots': shots(a[1], a[2:] or None)
    elif a[0] == 'info': info(a[1], ANCHORS[a[1]])
