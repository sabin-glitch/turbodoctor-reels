"""Find what has to be cleaned in a collaborator's edit (25 fps, their template): end transition, coloured light-leak transitions, round icon badges.
python3 detect_collab.py <in.mp4> <out.json>   (check the result on a frame sheet before cleaning)"""
import sys, json, cv2, numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]
cap = cv2.VideoCapture(SRC); rb = []; lum = []; small = []; badge = []
while True:
    ok, fr = cap.read()
    if not ok: break
    s = cv2.resize(fr, (54, 96), interpolation=cv2.INTER_AREA).astype(np.float32)
    rb.append(float((s[..., 2] - s[..., 0]).mean())); lum.append(float(s.mean())); small.append(cv2.cvtColor(s.astype(np.uint8), cv2.COLOR_BGR2GRAY))
    top = fr[:900]; m = ((top[..., 0] >= 26) & (top[..., 0] <= 66) & (top[..., 1] >= 14) & (top[..., 1] <= 50) & (top[..., 2] <= 18)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)); n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8); best = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a > 9000 and 0.8 < w / max(h, 1) < 1.25 and a > 0.6 * w * h and w < 300: best = (int(x + w / 2), int(y + h / 2), int(max(w, h) / 2), int(a))
    badge.append(best)
cap.release(); N = len(rb); rb = np.array(rb); lum = np.array(lum)
# end card: dark for the rest of the clip
dark = lum < 45; card = N
for n in range(N - 1, -1, -1):
    if dark[n]: card = n
    else: break
# cuts inside the story (hard changes of the small frame)
d = np.array([0] + [float(np.abs(small[i].astype(np.int16) - small[i - 1]).mean()) for i in range(1, N)])
def base(a, b): a, b = max(0, a), min(card, b); return float(np.median(rb[a:b])) if b > a else None
T = 5.0
def leak_back(c):   # frames before c that are warmer than the shot was a moment earlier
    b = base(c - 34, c - 20); n = c - 1
    if b is None: return c
    while n > 0 and rb[n] - b > T: n -= 1
    return n + 1
def leak_fwd(c):
    b = base(c + 20, c + 34); n = c
    if b is None: return c
    while n < card and rb[n] - b > T: n += 1
    return n - 1
end0 = leak_back(card - 0)
# the end leak covers the cut to the card: walk back from the first dark frame over the bright/warm frames
n = card - 1
bE = base(card - 45, card - 28)
while n > 0 and (rb[n] - bE > T or lum[n] - np.median(lum[max(0, card - 45):card - 28]) > 12): n -= 1
end0 = n + 1
leaks = []; n = 30
cuts = [i for i in range(5, end0 - 5) if d[i] > 14 and d[i] == d[max(0, i - 4):i + 5].max()]
for c in cuts:
    a, b = leak_back(c), leak_fwd(c)
    # the cut found inside a leak may be off by a few frames: extend both ways while still warm against both shots
    if b - a + 1 >= 5 and b - a + 1 <= 26 and not (a in cuts and (b + 1) in cuts):
        if leaks and a <= leaks[-1][1] + 2: leaks[-1][1] = max(leaks[-1][1], b); leaks[-1][0] = min(leaks[-1][0], a)
        else: leaks.append([a, b, c])
# badges: runs of frames with the dark disc
runs = []; cur = None
for i, b in enumerate(badge[:end0]):
    if b: 
        if cur and i - cur["b"] <= 3: cur["b"] = i; cur["pts"].append(b)
        else: cur = {"a": i, "b": i, "pts": [b]}; runs.append(cur)
bad = []
for r in runs:
    if r["b"] - r["a"] < 6: continue
    P = np.array(r["pts"]); bad.append({"a": r["a"], "b": r["b"], "cx": int(np.median(P[:, 0])), "cy": int(np.median(P[:, 1])), "r": int(P[:, 2].max())})
res = {"n": N, "card": card, "end": end0, "leaks": leaks, "cuts": [c for c in cuts], "badges": bad}
json.dump(res, open(OUT, "w")); print(SRC.split("/")[-1], json.dumps(res))
