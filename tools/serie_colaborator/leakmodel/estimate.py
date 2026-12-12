"""Estimate the collaborator's light-leak overlay (same 15-frame asset in every clip) as a screen layer: 1-f = (1-a)(1-L).
For each clip and leak offset o: R = (1-f)/(1-ref) per channel at 270x480, ref = clean frame before (o<10) or after (o>=10) the leak.
Median over clips -> L[o] = 1 - median(R). Also the end transitions (offsets 0..9, ref = frame before)."""
import json, subprocess, numpy as np, sys
W, H = 270, 480; WD = "/home/claude/work"
def frames(path, idx):
    sel = "+".join(f"eq(n\\,{i})" for i in idx)
    p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path, "-vf", f"select='{sel}',scale={W}:{H}:flags=area", "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32) / 255.
    return {i: a[k] for k, i in enumerate(sorted(idx))}
NN = [f"{i:02d}" for i in range(1, 31)]
Rs = {o: [] for o in range(15)}; Ws = {o: [] for o in range(15)}
for n in NN:
    cfg = json.load(open(f"{WD}/cfg/v{n}.json"))
    jobs = [(a, b) for a, b, _ in cfg["leaks"]]
    for a, b in jobs:
        idx = list(range(a - 1, b + 2)); fo = frames(f"{WD}/in/v{n}.mp4", list(range(a, b + 1))); fc = frames(f"{WD}/clean/v{n}_clean_noaudio.mp4", [a - 1, b + 1])
        for o in range(15):
            if a + o > b: break
            ref = fc[a - 1] if o < 10 else fc[b + 1]; f = fo[a + o]
            den = 1 - ref; R = np.where(den > .06, (1 - f) / np.maximum(den, 1e-3), np.nan)
            Rs[o].append(np.clip(R, 0, 1.5).astype(np.float16))
    print(n, len(jobs), flush=True)
L = np.zeros((15, H, W, 3), np.float32); spread = []
for o in range(15):
    st = np.stack(Rs[o]).astype(np.float32)   # clips x H x W x 3
    med = np.nanmedian(st, axis=0); q1, q3 = np.nanpercentile(st, [25, 75], axis=0)
    L[o] = np.clip(1 - med, 0, 1); spread.append(float(np.nanmean(q3 - q1)))
    print(f"o={o:2d} n={len(Rs[o])} mean L (R,G,B) {np.nanmean(L[o][..., 0]):.2f} {np.nanmean(L[o][..., 1]):.2f} {np.nanmean(L[o][..., 2]):.2f}  IQR {spread[-1]:.3f}", flush=True)
np.save(f"{WD}/leakmodel/L.npy", np.nan_to_num(L, nan=1.0))
