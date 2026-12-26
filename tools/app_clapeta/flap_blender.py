"""Clapeta de evacuare, model Blender (reconstruit): țeavă în secțiune, disc pe ax, reductor + motor electric deasupra, racordul conductei de recirculare.
Materiale, lumină și ajutoare din ../blender_dpf (dpf.py, kit.py). Python 3.11 cu bpy==5.0.1:
  python flap_blender.py sec 0 25     # cadrele secțiunii, unghi 0 (deschis) .. 84 (închis), pas 3,5 grade -> flap/s_XX.png
  python flap_blender.py stuck | ext  # blocată deschis / închis, cu depuneri; piesa întreagă veche / nouă
"""
import sys, os, math, random, json, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'blender_dpf'))
import bpy
from mathutils import Matrix, Vector
import dpf as D
from kit import *
OUT = os.path.join(HERE, 'flap'); os.makedirs(OUT, exist_ok=True)
FIELD, RES = 300.0, 1500                      # 5 px / mm
CROP = (540, 520, 960, 860)
RI, RO, RB = 29.8, 31.8, 37.0


def mat(ob, k, ang=34):
    ob.data.materials.clear(); ob.data.materials.append(M[k]); smooth(ob, ang); return ob


def cut_half(ob):
    c = box('cut', -400, 400, -200, 0, -200, 400); apply_bool(ob, c); bpy.data.objects.remove(c, do_unlink=True)


def xcyl(n, r, x0, x1): return revolve_x(n, [(x0, 0), (x1, 0), (x1, r), (x0, r)], 128)


def build(theta, dirty, section):
    global M
    D.M.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'NONE'
    M = D.mats()
    M['rust'] = D.mat_surf('rust', (0.26, 0.115, 0.05), 0.95, 0.0, bump=1.0, bscale=0.9, bdist=0.8, detail=9.0, tint2=(0.10, 0.05, 0.03), tscale=0.25, tlo=0.35, thi=0.62)
    M['sooty'] = D.mat_surf('sooty', (0.10, 0.075, 0.06), 0.9, 0.15, bump=0.8, bscale=0.8, bdist=0.5, detail=9.0, tint2=(0.125, 0.062, 0.036), tscale=0.16, tlo=0.40, thi=0.75)
    M['sootp'] = D.mat_surf('sootp', (0.052, 0.046, 0.043), 0.9, 0.1, bump=0.8, bscale=0.7, bdist=0.5, detail=9.0, tint2=(0.085, 0.062, 0.05), tscale=0.08, tlo=0.4, thi=0.75)
    M['inp'] = D.mat_surf('inp', (0.13, 0.13, 0.135), 0.48, 0.9, bump=0.15, bscale=1.2, bdist=0.04)
    M['cast'] = D.mat_surf('cast', (0.36, 0.355, 0.35), 0.5, 0.9, bump=0.35, bscale=1.6, bdist=0.12, tint2=(0.26, 0.25, 0.24), tscale=0.06, bevel=0.6)
    M['disc'] = D.mat_surf('disc', (0.88, 0.84, 0.74), 0.34, 1.0, bump=0.08, bscale=1.2, bdist=0.03, bevel=0.3)
    M['alu'] = D.mat_surf('alu', (0.27, 0.28, 0.30), 0.5, 0.9, bump=0.3, bscale=2.2, bdist=0.08, bevel=0.8)
    X = 150.0 if section else 44.0
    outer = [xcyl('sh', RO, -X, X), xcyl('b', RB, -32, 32)]
    if section: outer.append(cyl('br', (-85, 0, 0), (-85, 0, -78), 16.0, 96))
    else: outer += [xcyl('f1', 47, -44, -37), xcyl('f2', 47, 37, 44)]
    outer.append(cyl('boss', (0, 20, 0), (0, 41, 0), 13, 64))
    if not section: outer.append(cyl('boss2', (0, -20, 0), (0, -44, 0), 10, 64))
    sh = union('shell', outer)
    inn = [xcyl('i', RI, -X - 5, X + 5)]
    if section: inn.append(cyl('ibr', (-85, 0, 0), (-85, 0, -90), 14.2, 96))
    bool_many(sh, inn)
    if section: cut_half(sh)
    me = sh.data; me.materials.clear()
    for k in ('ss_pipe', 'ss_cut', 'sootp' if dirty else 'inp', 'cast' if (section or not dirty) else 'sooty'): me.materials.append(M[k])
    for p in me.polygons:
        c, n = p.center, p.normal; r = math.hypot(c.y, c.z)
        if section and abs(c.y) < 2e-3 and n.y < -0.98: p.material_index = 1
        elif r < RI + 0.6 or (section and abs(c.x + 85) < 14.6 and math.hypot(c.x + 85, c.y) < 14.6): p.material_index = 2
        elif abs(c.x) < 33 or not section: p.material_index = 3
        else: p.material_index = 0
    smooth(sh, 40)
    # discul și axul
    R = Matrix.Rotation(math.radians(theta), 4, 'Y'); parts = []
    parts.append(mat(cyl('disc', (0, 0, -2.0), (0, 0, 2.0), 29.0, 128), 'sooty' if dirty else 'disc'))
    parts.append(mat(cyl('shaft', (0, -34 if section else -47, 0), (0, 44, 0), 4.6, 48), 'rust' if dirty else 'probe'))
    for y in (-13, 13): parts.append(mat(cyl('scr', (0, y, 0), (0, y, 6.4), 3.6, 6), 'steel_dk'))
    if dirty:
        rnd = random.Random(4)
        for k in range(150):
            y = rnd.uniform(-30, 30); a = rnd.uniform(0, 6.28); d = 3.8 + abs(rnd.gauss(0, 3.0)); r = rnd.uniform(1.0, 2.9)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(d * math.cos(a), y, 1.2 * (1 if math.sin(a) > 0 else -1) + 0.45 * d * math.sin(a)))
            parts.append(mat(bpy.context.object, 'rust', 60))
        for k in range(90):                                       # crustă pe marginea discului
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.8, 2.0)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(27.8 * math.cos(a), 27.8 * math.sin(a), rnd.uniform(-1.5, 1.5)))
            parts.append(mat(bpy.context.object, 'rust', 60))
    for o in parts: o.data.transform(R @ o.matrix_world.copy()); o.matrix_world = Matrix()
    # reductorul (în spatele țevii) și motorul electric, deasupra
    case = mat(extrude('case', rrect(0, 48, 27, 68, 14), 'y', 43, 63), 'alu'); lid = mat(extrude('lid', rrect(0, 48, 24, 65, 12), 'y', 63, 70), 'plastic')
    neck = mat(cyl('neck', (0, 40, 0), (0, 44, 0), 15, 64), 'cast')
    mo = mat(union('mot', [cyl('m1', (0, -20, 88), (0, 43, 88), 23.5, 96), cyl('m2', (0, 30, 88), (0, 43, 88), 27, 96)]), 'zinc')
    cap = mat(cyl('cap', (0, -27, 88), (0, -20, 88), 21.0, 96, 23.0), 'plastic'); pin = mat(cyl('pin', (0, -29, 88), (0, -27, 88), 6, 48), 'steel_dk')
    con = mat(union('con', [box('c1', 20, 41, 6, 28, 78, 98), box('c2', 38, 50, 9, 25, 81, 95)]), 'plastic')
    cab = mat(sweep('cab', D.spline([(48, 17, 88), (66, 17, 89), (84, 18, 100), (90, 18, 135)], 10), [4.2] * len(D.spline([(48, 17, 88), (66, 17, 89), (84, 18, 100), (90, 18, 135)], 10)), 32), 'sleeve')
    shi = mat(extrude('shi', [(-34, 47), (34, 47), (34, 48.6), (-34, 48.6)], 'y', -30, 43), 'shield')
    for x in (-19, 19):
        for z in (-8, 104): mat(cyl('bolt', (x, 60, z), (x, 73, z), 4, 6), 'zinc')
    if dirty and not section:
        rnd = random.Random(9)
        for k in range(120):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.8, 2.6); y = rnd.uniform(-50, -42)
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(rnd.uniform(4, 11) * math.cos(a), y, rnd.uniform(4, 11) * math.sin(a))); mat(bpy.context.object, 'rust', 60)
    yaw, pitch, tgt = (0.0, 12.0, (0, 0, 30)) if section else (62.0, 18.0, (0, 0, 34))
    D.world_and_lights(yaw)
    cd = bpy.data.cameras.new('c'); cd.sensor_width = 36; cd.clip_end = 9000; cd.lens = 36.0 * 2600 / (FIELD if section else 235.0)
    co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); d = D.cam_dir(yaw, pitch)
    co.location = Vector(tgt) - d * 2600; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x = RES; r.resolution_y = 1080 if section else 1300
    if section: cd.sensor_fit = 'HORIZONTAL'
    cy = sc.cycles; cy.device = 'CPU'; cy.samples = 40; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    cy.max_bounces = 6; cy.glossy_bounces = 4; cy.diffuse_bounces = 2; cy.caustics_reflective = False; cy.caustics_refractive = False
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'


def shot(name, theta, dirty, section):
    p = os.path.join(OUT, name + '.png')
    if os.path.exists(p): return
    t = time.time(); build(theta, dirty, section); sc = bpy.context.scene; sc.render.filepath = p
    if '--low' in sys.argv: sc.cycles.samples = 12; sc.render.resolution_percentage = 50
    if section and name.startswith('s_') and name != 's_00':       # doar zona discului se schimbă: se randează decupat (CROP), restul vine din s_00
        r = sc.render; r.use_border = True; r.use_crop_to_border = True; x0, y0, x1, y1 = CROP
        r.border_min_x = x0 / RES; r.border_max_x = x1 / RES; r.border_min_y = 1 - y1 / 1080; r.border_max_y = 1 - y0 / 1080
    if section and not os.path.exists(OUT + '/info.json'):
        from bpy_extras.object_utils import world_to_camera_view as wv
        bpy.context.view_layer.update(); f = lambda q: (lambda v: [v.x * RES, (1 - v.y) * 1080])(wv(sc, sc.camera, Vector(q)))
        json.dump({k: f(q) for k, q in dict(c=(0, 0, 0), top=(0, 0, RI), bot=(0, 0, -RI), xl=(-100, 0, 0), xr=(100, 0, 0), br=(-85, 0, -78), mot=(0, -27, 88)).items()}, open(OUT + '/info.json', 'w'))
    bpy.ops.render.render(write_still=True); print('DONE', name, round(time.time() - t), flush=True)


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'sec':
        for k in range(int(sys.argv[2]), int(sys.argv[3])): shot(f's_{k:02d}', 3.5 * k, False, True)
    if a == 'stuck': shot('stuck_open', 7, True, True); shot('stuck_closed', 77, True, True)
    if a == 'ext': shot('ext_old', 70, True, False); shot('ext_new', 70, False, False)
