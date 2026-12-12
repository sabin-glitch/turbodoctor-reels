"""freeze_check.py <video.mp4> <story_end_s> [cuts_s,comma] -> frames that repeat the previous one (stop-cadru) before the end card.
Decodes at 270x480 gray; a frame counts as frozen when its mean abs difference to the previous frame is < 0.35 (sensor noise alone is ~1)."""
import sys, subprocess, numpy as np
V, SEND = sys.argv[1], float(sys.argv[2]); CUTS = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[3] else []
W, H = 270, 480
p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", V, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True)
fr = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W).astype(np.int16)
n = min(len(fr), int(round(SEND * 25)))
d = np.abs(np.diff(fr[:n], axis=0)).mean(axis=(1, 2))   # d[i] = diff between frame i and i+1
frozen = [i + 1 for i in range(len(d)) if d[i] < .35]
near = []
for c in CUTS:
    k = int(round(c * 25)); lo, hi = max(0, k - 14), min(len(d), k + 8)
    near.append(f"{c:.2f}:min{d[lo:hi].min():.1f}")
print(f"frames {n} | frozen {len(frozen)} {frozen[:12]} | min diff {d.min():.2f} @ {int(d.argmin()) + 1} | around cuts {' '.join(near)}")
