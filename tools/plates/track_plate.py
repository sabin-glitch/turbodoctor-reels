"""Track a licence plate through frames_base (1080x1920, output order) and write per-frame keyframes for blurring.
   python3 track_plate.py <reel_dir> <out.json> <t_ref> <t_start> <t_end> x0 y0 x1 y1 [pad_x pad_y]
Features (corners) are taken in a context box around the plate (car rear: lights, bumper, plate edges), followed with
Lucas-Kanade (forward-backward checked) and fitted with a RANSAC similarity (shift + scale + small rotation); the plate
box rides on that transform. Writes {"keys": [[t, x0, y0, x1, y1], ...]} and <out>.jpg (zoomed check crops)."""
import cv2, numpy as np, json, sys
R, out = sys.argv[1], sys.argv[2]
t_ref, t0, t1 = map(float, sys.argv[3:6]); box = np.array(list(map(float, sys.argv[6:10])))
PX = float(sys.argv[10]) if len(sys.argv) > 10 else None; PY = float(sys.argv[11]) if len(sys.argv) > 11 else None
FPS = 30; W, H = 1080, 1920
f_ref, f0, f1 = round(t_ref * FPS), round(t0 * FPS), round(t1 * FPS)
def gray(n): return cv2.cvtColor(cv2.imread(f"{R}/frames_base/{n:05d}.jpg"), cv2.COLOR_BGR2GRAY)
def ctx(b):
    w, h = b[2] - b[0], b[3] - b[1]; px = PX if PX is not None else max(45, 1.2 * w); py = PY if PY is not None else max(28, 2.0 * h)
    return int(max(0, b[0] - px)), int(max(0, b[1] - py)), int(min(W, b[2] + px)), int(min(H, b[3] + py))
def step(prev, cur, b):
    x0, y0, x1, y1 = ctx(b); m = np.zeros_like(prev); m[y0:y1, x0:x1] = 255
    p = cv2.goodFeaturesToTrack(prev, 200, 0.005, 4, mask=m, blockSize=5)
    if p is None or len(p) < 6: return b, 0
    q, st, _ = cv2.calcOpticalFlowPyrLK(prev, cur, p, None, winSize=(25, 25), maxLevel=4)
    r, st2, _ = cv2.calcOpticalFlowPyrLK(cur, prev, q, None, winSize=(25, 25), maxLevel=4)
    ok = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((r - p).reshape(-1, 2), axis=1) < 1.0)
    P, Q = p.reshape(-1, 2)[ok], q.reshape(-1, 2)[ok]
    if len(P) < 5:
        if len(P): d = np.median(Q - P, axis=0); return b + np.array([d[0], d[1], d[0], d[1]]), len(P)
        return b, 0
    M, inl = cv2.estimateAffinePartial2D(P, Q, method=cv2.RANSAC, ransacReprojThreshold=1.5, maxIters=4000, confidence=0.995)
    if M is None: d = np.median(Q - P, axis=0); return b + np.array([d[0], d[1], d[0], d[1]]), len(P)
    c = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 1.0]); s = np.sqrt(abs(np.linalg.det(M[:, :2])))
    c2 = M @ c; w, h = (b[2] - b[0]) * s, (b[3] - b[1]) * s
    return np.array([c2[0] - w / 2, c2[1] - h / 2, c2[0] + w / 2, c2[1] + h / 2]), int(inl.sum())
def run(order):
    res = {order[0]: box.copy()}; b = box.copy(); prev = gray(order[0]); low = []
    for n in order[1:]:
        cur = gray(n); b, k = step(prev, cur, b); res[n] = b.copy(); prev = cur
        if k < 8: low.append(n)
        if b[2] < 0 or b[0] > W or b[3] < 0 or b[1] > H: break
    return res, low
fw, lw1 = run(list(range(f_ref, f1 + 1))); bw, lw2 = run(list(range(f_ref, f0 - 1, -1)))
allb = {**bw, **fw}
keys = [[round(n / FPS, 4)] + [round(float(v), 1) for v in allb[n]] for n in sorted(allb)]
json.dump({"keys": keys, "low": sorted(lw1 + lw2)}, open(out, "w"))
print(len(keys), "frames", keys[0][0], "->", keys[-1][0], "low-feature frames:", len(lw1 + lw2))
ns = sorted(allb); pick = ns[::max(1, len(ns) // 11)][:12]; tiles = []
for n in pick:
    im = cv2.imread(f"{R}/frames_base/{n:05d}.jpg"); b = allb[n]; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    X0, Y0 = int(np.clip(cx - 110, 0, W - 220)), int(np.clip(cy - 60, 0, H - 120)); crop = im[Y0:Y0 + 120, X0:X0 + 220].copy()
    cv2.rectangle(crop, (int(b[0] - X0), int(b[1] - Y0)), (int(b[2] - X0), int(b[3] - Y0)), (0, 0, 255), 1)
    crop = cv2.resize(crop, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); cv2.putText(crop, f"{n / FPS:.2f}", (4, 18), 0, .55, (0, 255, 255), 2); tiles.append(crop)
while len(tiles) % 4: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out.replace(".json", ".jpg"), np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]))
