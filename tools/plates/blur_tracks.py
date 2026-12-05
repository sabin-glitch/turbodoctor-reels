"""Blur tracked licence plates on a reel's own src/cfr.mp4 (720x1280 or 1080x1920), frame by frame, with per-frame boxes
from track_plate.py (1080x1920 coords). Memory-light: the feathered mask is built per box inside its padded ROI.
   python3 blur_tracks.py <in.mp4> <out.mp4> track1.json[:padx:pady:dx1:dx0] track2.json ...
padx/pady = extra padding as a fraction of the plate box (default 0 / 0: the tracked box already sits a little outside the plate); dx1 / dx0 = px added to the right / left edge (1080 coords).
The blur stays on the plate: it uses only the plate's own pixels (two passes, sigma max(3.5, .3*plate height) in 1080 coords) and fades
1.5 px inside the box edge, so it reads as a frosted plate, not a grey patch over the car (05.12: a wide box + sigma 14 smeared the whole car rear)."""
import json, subprocess, sys
import cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
info = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src]).decode().split(",")
W, H = int(info[0]), int(info[1]); S = W / 1080.0
boxes = {}  # frame -> list of (x0, y0, x1, y1) in source px
for arg in sys.argv[3:]:
    parts = arg.split(":"); fn = parts[0]; dx0 = float(parts[4]) if len(parts) > 4 else 0
    px = float(parts[1]) if len(parts) > 1 else 0; py = float(parts[2]) if len(parts) > 2 else 0; dx1 = float(parts[3]) if len(parts) > 3 else 0
    for t, x0, y0, x1, y1 in json.load(open(fn))["keys"]:
        x1 += dx1; x0 -= dx0; w, h = x1 - x0, y1 - y0
        b = ((x0 - px * w - 1) * S, (y0 - py * h - 1) * S, (x1 + px * w + 1) * S, (y1 + py * h + 1) * S, max(3.5, .3 * h) * S)
        if b[2] < 0 or b[0] > W or b[3] < 0 or b[1] > H: continue
        boxes.setdefault(int(round(t * 30)), []).append(b)
print(len(boxes), "frames with plates", flush=True)
dec = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                       "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p",
                       "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0; FB = W * H * 3; FE = 1.5 * S  # feather sigma (1.5 px in 1080 coords), inside the box
while True:
    buf = dec.stdout.read(FB)
    if len(buf) < FB: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    for (x0, y0, x1, y1, sg) in boxes.get(n, []):
        X0, Y0, X1, Y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(np.ceil(x1))), min(H, int(np.ceil(y1)))
        if X1 - X0 < 3 or Y1 - Y0 < 3: continue
        reg = fr[Y0:Y1, X0:X1].astype(np.float32)
        # blur only with the plate's own pixels (stays a light, frosted plate instead of a grey patch over the car)
        bl = cv2.GaussianBlur(cv2.GaussianBlur(reg, (0, 0), sg, borderType=cv2.BORDER_REFLECT101), (0, 0), sg, borderType=cv2.BORDER_REFLECT101)
        al = np.zeros(reg.shape[:2], np.float32); e = max(1, int(round(FE)))
        cv2.rectangle(al, (e, e), (al.shape[1] - 1 - e, al.shape[0] - 1 - e), 1.0, -1); al = cv2.GaussianBlur(al, (0, 0), FE)[..., None]
        al = np.clip(al * 1.5, 0, 1)
        fr[Y0:Y1, X0:X1] = (bl * al + reg * (1 - al)).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("BLUR_OK frames", n, flush=True)
