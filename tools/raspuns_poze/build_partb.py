"""Render Part B (the explanation after the selfie): photo shots with a slow move, the 3D engine loop, the turbo section film and the new
3D close-ups.  build_partb.py [--only s1,s2] [--sheet out.jpg N] [--out partB.mp4]
Writes the video and tracks.json ({name: {output frame: [x, y]}}, output frame = 813 + Part B frame)."""
import sys, os, json, math, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pb_lib import *
from shots import SH, P, PTS, HOLD, DIM, UNDIM, T0, SEND
A = sys.argv[1:]; only = A[A.index('--only') + 1].split(',') if '--only' in A else None
sheet = A[A.index('--sheet') + 1] if '--sheet' in A else None; nsh = int(A[A.index('--sheet') + 2]) if sheet else 0
outp = A[A.index('--out') + 1] if '--out' in A else ROOT + '/pb/partB.mp4'
rng = [int(v) for v in A[A.index('--range') + 1].split(',')] if '--range' in A else None   # frame range [a, b) for parallel chunks
F0 = round(T0 * 30); N = round((SEND - T0) * 30); PB = ROOT + '/pb'
fr_of = lambda t: round((t - T0) * 30)
tracks = {}


def photo_frame(s, i, n):
    sid, _, _, _, pk, va, vb, ez = s; rel, rot, pad = P[pk]; ph = load_photo(rel, pad, rot)
    a, b = fit(ph, va), fit(ph, vb); u = i / max(1, n - 1)
    if sid in HOLD: u = min(1.0, u / HOLD[sid])
    v = mix(a, b, ease(u, ez)); im = render(ph, v)
    if sid in DIM:   # dimmed + softened behind a big card; UNDIM[sid] = (frame a, frame b): the photo comes back sharp and bright between them
        u2 = 0.0
        if sid in UNDIM: u2 = min(1.0, max(0.0, (i - UNDIM[sid][0]) / (UNDIM[sid][1] - UNDIM[sid][0]))); u2 = u2 * u2 * (3 - 2 * u2)
        kk = DIM[sid] + (1 - DIM[sid]) * u2; rad = 3.0 * (1 - u2)
        if rad > .05: im = im.filter(ImageFilter.GaussianBlur(rad))
        if kk < .999: im = Image.eval(im, lambda q, k=kk: int(q * k))
    return im, {k: list(v.to_screen(p)) for k, p in PTS.get(sid, {}).items()}


_film = {}
def film_frame(folder, k):
    key = (folder, k)
    if key not in _film:
        if len(_film) > 4: _film.clear()
        _film[key] = Image.open(f'{PB}/{folder}/f_{k:04d}.jpg').convert('RGB')
    return _film[key]


def frame(f):
    t = T0 + f / 30.0
    s = next(x for x in SH if fr_of(x[1]) <= f < fr_of(x[2])); sid, kind = s[0], s[3]; i = f - fr_of(s[1]); n = fr_of(s[2]) - fr_of(s[1])
    if kind == 'photo': im, tr = photo_frame(s, i, n)
    elif kind == 'engine': im, tr = film_frame('eng', 1 + i % 216), {}
    elif kind == 'wide3d': im, tr = film_frame('wide', 1 + min(i + 6, 101)), {}
    elif kind == 'still3d':
        u = i / max(1, n - 1); base = film_frame('extr', 60); z = 1.0 + .05 * u
        im = Image.eval(base.resize((W, H), Image.BICUBIC, box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) * .45, W - W * (1 - 1 / z) / 2, H - H * (1 - 1 / z) * .55)).filter(ImageFilter.GaussianBlur(1.5)), lambda q: int(q * .74)); tr = {}
    else:
        import c3d
        if s[4] == 'hit6': im, tr = c3d.shot_hits(i, n, first_hit=60, kind='stone', header='ANIMAȚIE 3D ILUSTRATIVĂ · MIȘCARE ÎNCETINITĂ')
        elif s[4] == 'berry':
            if os.path.exists(B3D + '/hero.png'): im, tr = c3d.shot_hero(i, n, 'ANIMAȚIE 3D ILUSTRATIVĂ')
            else: im, tr = c3d.shot_hits(i, n, first_hit=10 ** 6, kind='berry', header='ANIMAȚIE 3D ILUSTRATIVĂ · MIȘCARE ÎNCETINITĂ', obj_from=-110.0)
        elif s[4] == 'berryhit': im, tr = c3d.shot_hits(i, n, first_hit=56, kind='berry', header='ANIMAȚIE 3D ILUSTRATIVĂ · MIȘCARE ÎNCETINITĂ', hits_max=2, obj_from=-118.0, frag=True, zoom=(1.04, 1.10), t_air=3.0)
        else: im, tr = c3d.shot_fast(i, n, 'ANIMAȚIE 3D ILUSTRATIVĂ')
    for k, p in tr.items(): tracks.setdefault(f'{sid}_{k}', {})[str(F0 + f)] = [round(p[0], 1), round(p[1], 1)]
    return im, sid


if sheet:
    fs = []
    for s in SH:
        if only and s[0] not in only: continue
        a, b = fr_of(s[1]), fr_of(s[2]); fs += [a + round(q * (b - 1 - a) / max(1, nsh - 1)) for q in range(nsh)]
    w = 270; ts = []
    for f in fs:
        im, sid = frame(f); t = im.resize((w, w * 16 // 9), Image.BILINEAR); ImageDraw.Draw(t).text((5, 4), f'{sid} {T0 + f / 30:.2f}', fill=(255, 230, 0), font=font(16)); ts.append(t)
    cols = min(len(ts), 7); rows = (len(ts) + cols - 1) // cols; sh = Image.new('RGB', (cols * w, rows * (w * 16 // 9)))
    for q, t in enumerate(ts): sh.paste(t, ((q % cols) * w, (q // cols) * (w * 16 // 9)))
    sh.save(sheet, quality=86); print(sheet, sh.size); sys.exit()

if '--jpg-dir' in A:
    jd = A[A.index('--jpg-dir') + 1]
    for f in range(*(rng or [0, N])):
        im, sid = frame(f); im.save(f'{jd}/{F0 + f:05d}.jpg', quality=93, subsampling=1)
    print('jpg frames', rng or N); sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14',
                       '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-r', '30', outp], stdin=subprocess.PIPE)
t0 = time.time()
for f in range(*(rng or [0, N])):
    im, sid = frame(f); ff.stdin.write(im.tobytes())
    if f % 300 == 0: print(f, sid, f'{time.time() - t0:.0f}s', flush=True)
ff.stdin.close(); ff.wait()
json.dump(tracks, open(outp.replace('.mp4', '.tracks.json') if rng else f'{PB}/tracks.json', 'w')); print('done', rng or N, 'frames', f'{time.time() - t0:.0f}s', 'tracks', len(tracks))
