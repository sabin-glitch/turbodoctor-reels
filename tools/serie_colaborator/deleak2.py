"""Remove the collaborator's light-leak transitions WITHOUT freezing the picture (12.12.2026, Sabin: „se blochează... e enervant”).
The leak is a warm light composited over the real frames ('screen'-like: 1-r = (1-a)(1-T)), so where it is not saturated the real frame is
recovered: a = 1 - (1-r)/T, with T estimated per channel as a smooth field against the nearest clean frame of the same shot. Saturated or
too-dark-to-trust pixels take the previous recovered frame (propagated from both sides of the cut), so only the 2-3 white peak frames repeat.
Same frame count as the cleaned video, so every word time stays valid. Captions burned into the recovered frames are inpainted afterwards.
python3 deleak.py <orig.mp4> <clean_noaudio.mp4> <cfg.json> <out_noaudio.mp4> [--debug dir]"""
import sys, json, subprocess, os
import cv2, numpy as np
ORIG, CLEAN, CFGP, OUT = sys.argv[1:5]; DBG = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
cfg = json.load(open(CFGP)); END = cfg["end"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# caption mask from clean_collab (same band and rules)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clean_collab.py")).read()
exec(src[src.index("# ---- captions ----"):src.index("def ecc_warp")], globals())
def n_frames(p):
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())
NC = n_frames(CLEAN); HOLD = NC - END
# ranges to rebuild: every leak a..b, and the end hold END..NC-1 (original frames END.. are the start of their end transition)
jobs = [dict(a=a, b=b, kind="mid") for a, b, _ in cfg["leaks"]] + [dict(a=END, b=NC - 1, kind="end")]
need_o = set(); need_c = set()
for j in jobs:
    need_o |= set(range(j["a"] - 1, j["b"] + 2)); need_c |= {j["a"] - 1, j["b"] + 1}
O, C = {}, {}
cap = cv2.VideoCapture(ORIG); n = 0
while n <= max(need_o):
    ok, f = cap.read()
    if not ok: break
    if n in need_o: O[n] = f
    n += 1
cap.release(); cap = cv2.VideoCapture(CLEAN); n = 0
while n < NC:
    ok, f = cap.read()
    if not ok: break
    if n in need_c: C[n] = f
    n += 1
cap.release()
def struct(f):   # overlay-invariant structure: the leak multiplies (1-x), so log(1-x) minus its local mean keeps only the picture
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    g = cv2.resize(g, (270, 480), interpolation=cv2.INTER_AREA); L = np.log(1.03 - g)
    h = L - cv2.GaussianBlur(L, (0, 0), 6); return h / (cv2.GaussianBlur(np.abs(h), (0, 0), 6) + 0.02)
def corr(x, y):
    x = x[40:-40, 20:-20].ravel(); y = y[40:-40, 20:-20].ravel(); return float(np.corrcoef(x, y)[0, 1])
K_TXT = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
GX, GY = np.meshgrid(np.arange(1080, dtype=np.float32), np.arange(1920, dtype=np.float32))
def text_mask(f):
    """Their burned caption over the leak: the letters stay pure white, their soft shadow is lifted by the leak and would come back as a
    dark ghost after the inversion. Full-frame mask (uint8 0/255), glyphs + shadow, or None."""
    band = f[BY0:BY1, BX0:BX1]; m1 = cap_mask(band)
    mn = band.min(axis=2); th = cv2.morphologyEx(mn, cv2.MORPH_TOPHAT, K_TH)
    core = ((mn >= 175) & (th >= 30)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8); keep = np.zeros_like(core)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 10 or a > 9000 or h > 96 or w > 330: continue
        if y + BY0 < TY0 - 12 or y + h + BY0 > TY1 + 12: continue
        keep[lab == i] = 1
    m2 = cv2.dilate(keep * 255, K_DIL, anchor=A_DIL) if keep.sum() >= 60 else None
    if m1 is None and m2 is None: return None
    m = np.maximum(m1 if m1 is not None else 0, m2 if m2 is not None else 0).astype(np.uint8)
    full = np.zeros(f.shape[:2], np.uint8); full[BY0:BY1, BX0:BX1] = cv2.dilate(m, K_TXT); return full
def guided_colour(guide_ref, ref, guide_cur, r=14, eps=1e-3):
    """Colours of ref, laid on the structure of guide_cur: per window, ref_c = alpha * guide_ref + beta (guided filter), applied to guide_cur."""
    I = guide_ref; mI = cv2.boxFilter(I, -1, (r, r)); vI = cv2.boxFilter(I * I, -1, (r, r)) - mI * mI; out = np.empty_like(ref)
    for ch in range(3):
        P = ref[..., ch]; mP = cv2.boxFilter(P, -1, (r, r)); cIP = cv2.boxFilter(I * P, -1, (r, r)) - mI * mP
        al = cIP / (vI + eps); be = mP - al * mI
        out[..., ch] = cv2.boxFilter(al, -1, (r, r)) * guide_cur + cv2.boxFilter(be, -1, (r, r))
    return np.clip(out, 0, 1)
def recover(f, ref, o=None):
    """f: leaked frame (uint8), ref: recovered/clean frame of the same shot, one frame away. Returns the frame (caption-free) + mean confidence."""
    fs = cv2.resize(f, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    rs = cv2.resize(ref, (270, 480), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    ok = (fs.max(axis=2, keepdims=True) < 0.97).astype(np.float32)            # saturated pixels carry no information
    tm = text_mask(f)
    if tm is not None: ok = ok * (cv2.resize(tm, (270, 480), interpolation=cv2.INTER_AREA) < 20).astype(np.float32)[..., None]
    if o is not None and 0 <= o < len(LM):
        Tq = np.clip(1 - LM[o], 0.02, 1.0)
        # small per-frame gain per channel (exposure of this clip), robust to motion: median of measured / model where both are reliable
        rel = (ok[..., 0] > 0) & (Tq.min(axis=2) > .25) & ((1 - rs).min(axis=2) > .08)
        g = np.ones(3, np.float32)
        if rel.sum() > 500:
            for c in range(3): g[c] = np.clip(np.median(((1 - fs[..., c]) / np.maximum(1 - rs[..., c], 1e-3))[rel] / Tq[..., c][rel]), .9, 1.1)
        T = np.clip(Tq * g, 0.02, 1.0)
    else:
        num = cv2.GaussianBlur((1 - fs) * ok, (0, 0), 9); den = cv2.GaussianBlur((1 - rs) * ok, (0, 0), 9)
        T = np.clip(num / np.maximum(den, 1e-3), 0.02, 1.0)
    Tq_ = T
    T = cv2.resize(T, (1080, 1920), interpolation=cv2.INTER_CUBIC)
    F = f.astype(np.float32) / 255.0; A = 1 - (1 - F) / np.maximum(T, 0.02)
    w = np.clip((T.min(axis=2) - 0.22) / 0.25, 0, 1) * np.clip((0.975 - F.max(axis=2)) / 0.05, 0, 1)
    w = cv2.GaussianBlur(w, (0, 0), 5)[..., None]
    # white peak: red and green are clipped, but the blue channel still holds the real picture (the leak is warm). The colours of the
    # neighbouring real frame are laid onto that blue picture with a guided filter (local linear colour model), so the image keeps moving
    # through the peak with true colours. (tested 12.12: a plain colour gain burnt the faces, optical-flow warping smeared them)
    R0 = ref.astype(np.float32) / 255.0
    okb = (fs[..., 0] < 0.97).astype(np.float32)
    if tm is not None: okb = okb * (cv2.resize(tm, (270, 480), interpolation=cv2.INTER_AREA) < 20).astype(np.float32)
    if o is not None and 0 <= o < len(LM): TB = T[..., 0].copy()
    else:
        TB = cv2.GaussianBlur((1 - fs[..., 0]) * okb, (0, 0), 9) / np.maximum(cv2.GaussianBlur((1 - rs[..., 0]) * okb, (0, 0), 9), 1e-3)
        TB = cv2.resize(np.clip(TB, 0.02, 1.0), (1080, 1920), interpolation=cv2.INTER_CUBIC)
    Brec = np.clip(1 - (1 - F[..., 0]) / TB, 0, 1)
    G = guided_colour(R0[..., 0], R0, Brec)
    wb = cv2.GaussianBlur(np.clip((TB - 0.07) / 0.08, 0, 1) * np.clip((0.97 - F[..., 0]) / 0.03, 0, 1), (0, 0), 4)[..., None]
    fill = G * wb + R0 * (1 - wb)
    out = np.clip(np.clip(A, 0, 1) * w + fill * (1 - w), 0, 1)
    # leftover warm cast where the leak was strong: match the low-frequency chroma of the neighbouring frame (motion is high-frequency)
    s = np.clip((0.35 - T.min(axis=2)) / 0.25, 0, 1) if (o is not None and 0 <= o < len(LM)) else np.clip((1 - T.min(axis=2)) / 0.3, 0, 1)
    if s.max() > 0.02:
        Lo = cv2.cvtColor(out, cv2.COLOR_BGR2Lab); Lr = cv2.cvtColor(ref.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
        lo = cv2.resize(Lo, (270, 480), interpolation=cv2.INTER_AREA); lr = cv2.resize(Lr, (270, 480), interpolation=cv2.INTER_AREA)
        d = cv2.GaussianBlur(lo, (0, 0), 10) - cv2.GaussianBlur(lr, (0, 0), 10)
        d = cv2.resize(d, (1080, 1920), interpolation=cv2.INTER_CUBIC); sw = cv2.GaussianBlur(s, (0, 0), 8)
        Lo[..., 1] -= d[..., 1] * sw; Lo[..., 2] -= d[..., 2] * sw
        out = np.clip(cv2.cvtColor(Lo, cv2.COLOR_Lab2BGR), 0, 1)
    out = (out * 255).round().astype(np.uint8)
    if tm is not None:   # caption area: spatial fill, as everywhere else in the clip
        band = out[BY0:BY1, BX0:BX1]; mk = tm[BY0:BY1, BX0:BX1]
        ip = cv2.inpaint(band, mk, 5, cv2.INPAINT_TELEA); soft = cv2.GaussianBlur(ip, (0, 0), 3.2)
        a_ = (cv2.GaussianBlur(mk, (0, 0), 2.5).astype(np.float32) / 255.0)[..., None]
        out[BY0:BY1, BX0:BX1] = (ip.astype(np.float32) * (1 - a_) + soft.astype(np.float32) * a_).round().astype(np.uint8)
    return out, float(w.mean())
LM = np.load("/home/claude/work/leakmodel/L.npy")[..., ::-1].astype(np.float32)   # (15, 480, 270, 3): screen layer of their light leak per frame offset
REP = {}; cuts_found = []
for j in jobs:
    a, b = j["a"], j["b"]
    if j["kind"] == "mid":
        s1, s2 = struct(C[a - 1]), struct(C[b + 1])
        k = None; sc = []
        for m in range(a, b + 2):
            s = struct(O[m]); c1, c2 = corr(s, s1), corr(s, s2); sc.append((m, round(c1, 2), round(c2, 2)))
            if k is None and c2 > c1 and c2 > 0.15: k = m
        if k is None: k = b + 1
        cuts_found.append(k)
        prev = C[a - 1]                                         # shot 1, forward
        for m in range(a, k):
            out, conf = recover(O[m], prev, m - a); REP[m] = out; prev = out
        nxt = C[b + 1]                                          # shot 2, backward from the first clean frame
        for m in range(b, k - 1, -1):
            out, conf = recover(O[m], nxt, m - a); REP[m] = out; nxt = out
        j["k"] = k; j["scores"] = sc
    else:
        prev = C[a - 1]
        for m in range(a, b + 1):
            out, conf = recover(O[m], prev, m - a); REP[m] = out; prev = out   # their end transition is the same asset, from offset 0
# captions burned over the leak: inpaint them on the recovered frames, as in clean_collab
n_cap = 0
for m, fr in REP.items():
    band = fr[BY0:BY1, BX0:BX1]; mk = cap_mask(band)
    if mk is not None:
        ip = cv2.inpaint(band, mk, 5, cv2.INPAINT_TELEA); n_cap += 1
        soft = cv2.GaussianBlur(ip, (0, 0), 3.2); a_ = (cv2.GaussianBlur(mk, (0, 0), 2.5).astype(np.float32) / 255.0)[..., None]
        fr[BY0:BY1, BX0:BX1] = (ip.astype(np.float32) * (1 - a_) + soft.astype(np.float32) * a_).round().astype(np.uint8)
# whiteout frames repeat their neighbour: inside a shot, cross-fade such a run into the next real frame instead (no standing picture)
def same(x, y): return np.abs(x.astype(np.int16) - y).mean() < 0.6
for j in jobs:
    segs = [(j["a"], j.get("k", j["b"] + 1) - 1, True), (j.get("k", j["b"] + 1), j["b"], False)] if j["kind"] == "mid" else [(j["a"], j["b"], True)]
    for lo, hi, fwd in segs:
        if hi < lo: continue
        nxt_real = (lambda m: REP.get(m, C.get(m)))
        m = lo
        while m <= hi:
            r = m
            while r + 1 <= hi and same(REP[r + 1], REP[m]): r += 1
            if r > m:
                after = REP.get(r + 1) if r + 1 <= hi else (C.get(r + 1) if (not fwd and r + 1 == j["b"] + 1) else None)
                if after is not None:
                    for t in range(m + 1, r + 1):
                        al = (t - m) / float(r + 1 - m)
                        REP[t] = cv2.addWeighted(REP[m], 1 - al, after, al, 0)
            m = r + 1
# a pixel-identical neighbour = a frozen frame: count them, the goal is <= 1 per transition (the last frame before a cut)
dup_list = [m for m in sorted(REP) if (m - 1) in REP and np.abs(REP[m].astype(np.int16) - REP[m - 1]).mean() < 0.6]; dups = len(dup_list)
if DBG:
    os.makedirs(DBG, exist_ok=True)
    for j in jobs:
        tiles = []
        for m in range(j["a"] - 1, j["b"] + 2):
            fr = REP.get(m, C.get(m)); 
            if fr is None: continue
            t = cv2.resize(fr, (180, 320)); cv2.putText(t, str(m), (4, 20), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2); tiles.append(t)
        cv2.imwrite(f"{DBG}/{j['kind']}_{j['a']}.jpg", np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 85])
enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "25", "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-r", "25", OUT], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(CLEAN); n = 0
while n < NC:
    ok, f = cap.read(); assert ok, n
    enc.stdin.write(REP.get(n, f).tobytes()); n += 1
enc.stdin.close(); enc.wait(); cap.release()
info = {"cuts_in_leaks": cuts_found, "frames": NC, "rebuilt": len(REP), "repeated_frames": dups, "repeated": dup_list, "captions": n_cap,
        "scores": [j.get("scores") for j in jobs if j["kind"] == "mid"]}
print(os.path.basename(ORIG), json.dumps({k: v for k, v in info.items() if k != "scores"}))
json.dump(info, open(OUT + ".json", "w"))
