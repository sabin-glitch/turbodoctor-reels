"""Clean a collaborator's finished edit (their template, 25 fps) so our graphics can go on top. Generalised from clean22.py (pilot approved 12.12.2026).
python3 clean_collab.py <in.mp4> <cfg.json from detect_collab.py> <out_noaudio.mp4> <out_audio.wav> [--debug dir]
 - stops before their end transition (cfg end), holds the last clean frame 0.28 s
 - removes the burned-in word-by-word captions by per-frame inpainting
 - removes each round icon badge with a clean plate from the same shot, aligned on the background motion (ECC)
 - replaces each coloured light-leak transition with a freeze of the clean frames on both sides of its cut
No crop, no zoom, no reordering. Audio: the original track up to the end, 25 ms fade-out, 0.28 s of silence."""
import sys, os, subprocess, json
import cv2, numpy as np

SRC, CFG, OUT, OUTA = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4]
DBG = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
N_END = CFG["end"]; CUTS = CFG["cuts"]
# ---- captions ----
BY0, BY1 = 1196, 1396            # analysis band
BX0, BX1 = 96, 984
TY0, TY1 = 1240, 1346            # a text component must lie fully inside these rows
K_DIL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)); A_DIL = (8, 8)   # glyph + its soft shadow: 4 px up/left, 8 px down/right
K_TH = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41))


def cap_mask(band):
    """Mask of the white caption glyphs in the band (uint8 0/255)."""
    mn = band.min(axis=2)
    # thin bright structures only (strokes ~14 px): white top-hat, so a bright floor or sleeve next to the text does not merge with it
    th = cv2.morphologyEx(mn, cv2.MORPH_TOPHAT, K_TH)
    core = ((mn >= 205) & (th >= 60)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, 8)
    keep = np.zeros_like(core)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 10 or a > 9000: continue
        if y + BY0 < TY0 or y + h + BY0 > TY1: continue
        if h > 96 or w > 330: continue
        keep[lab == i] = 1
    if keep.sum() < 60:           # stray specks only (no caption on screen)
        return None
    # glyph rows must cluster around the caption line; drop isolated specks far from the main text box
    ys, xs = np.nonzero(keep)
    x0, x1 = np.percentile(xs, 1), np.percentile(xs, 99)
    box = np.zeros_like(keep); box[:, max(0, int(x0) - 60):int(x1) + 60] = 1
    keep &= box
    return cv2.dilate(keep * 255, K_DIL, anchor=A_DIL)



def ecc_warp(ref_g, cur_g, mask):
    W = np.eye(2, 3, dtype=np.float32); crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    try: _, W = cv2.findTransformECC(ref_g, cur_g, W, cv2.MOTION_AFFINE, crit, mask, 5)
    except cv2.error:
        try: _, W = cv2.findTransformECC(ref_g, cur_g, np.eye(2, 3, dtype=np.float32), cv2.MOTION_TRANSLATION, crit, mask, 5)
        except cv2.error: W = np.eye(2, 3, dtype=np.float32)
    return W

def same_shot(a, b): return not any(a < c <= b for c in CUTS)
# leaks: frames a..b; the cut inside is c -> a..c-1 hold frame a-1, c..b hold frame b+1
LEAKS = []
for a, b, c in CFG["leaks"]:
    c = min(max(c, a), b + 1)
    inside = [x for x in CUTS if a <= x <= b + 1]
    if inside: c = inside[-1] if len(inside) == 1 else inside[len(inside) // 2]
    LEAKS.append((a, b, c))
BADGES = []
need = set()
for a, b, c in LEAKS: need |= {a - 1, b + 1}
for B in CFG["badges"]:
    A0, B0 = B["a"] - 2, B["b"] + 4; rA, rB = A0 - 2, B0 + 2
    if not same_shot(rA, A0 + 2): rA = None
    if rB >= N_END or not same_shot(B0 - 2, rB): rB = None
    # never take the clean plate from a light-leak frame (or the first frame after it): it carries the warm tint (red disk on v05, 12.12.2026)
    if rA is not None and any(la <= rA <= lb + 2 for la, lb, _ in CFG["leaks"]): rA = None
    if rB is not None and any(la - 1 <= rB <= lb + 2 for la, lb, _ in CFG["leaks"]): rB = None
    assert rA is not None or rB is not None, "badge without a clean frame in its shot"
    cx, cy, R = B["cx"], B["cy"], 136; left = cx < 540
    RX0, RX1 = (0, 420) if left else (660, 1080); RY0, RY1 = max(0, cy - 270), cy + 290
    BADGES.append(dict(A=A0, B=B0, rA=rA, rB=rB, c=(cx, cy), R=R, reg=(RX0, RY0, RX1, RY1), left=left)); need |= {x for x in (rA, rB) if x is not None}
cap = cv2.VideoCapture(SRC); fps = cap.get(cv2.CAP_PROP_FPS); assert abs(fps - 25) < 1e-3, fps
ref = {}
for n in range(max(need) + 1 if need else 0):
    ok, fr = cap.read(); assert ok
    if n in need: ref[n] = fr.copy()
cap.release()
for Bd in BADGES:
    RX0, RY0, RX1, RY1 = Bd["reg"]; cx, cy = Bd["c"]
    Bd["g"] = {k: cv2.cvtColor(ref[k][RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY) for k in (Bd["rA"], Bd["rB"]) if k is not None}
    em = np.full((RY1 - RY0, RX1 - RX0), 255, np.uint8); cv2.circle(em, (cx - RX0, cy - RY0), Bd["R"] + 16, 0, -1)
    if Bd["left"]: em[max(0, cy - 80 - RY0):, 385 - RX0:] = 0
    else: em[max(0, cy - 80 - RY0):, :max(0, 695 - RX0)] = 0
    Bd["em"] = em; dk = np.zeros((1920, 1080), np.float32); cv2.circle(dk, (cx, cy), Bd["R"], 1.0, -1); Bd["disk"] = cv2.GaussianBlur(dk, (0, 0), 5)[..., None]

enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "25", "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-r", "25", OUT], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(SRC); n_cap = 0; rows = []
for n in range(N_END):
    ok, fr = cap.read(); assert ok, n
    src = fr.copy() if DBG else None
    for a, b, c in LEAKS:
        if a <= n <= b: fr = ref[a - 1 if n < c else b + 1].copy()
    for Bd in BADGES:
        if Bd["A"] - 1 <= n <= Bd["B"] + 1:
            RX0, RY0, RX1, RY1 = Bd["reg"]; g = cv2.cvtColor(fr[RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY); fills = {}
            for k, gref in Bd["g"].items():
                W = ecc_warp(gref, g, Bd["em"]); crop = ref[k][RY0:RY1, RX0:RX1]
                fills[k] = cv2.warpAffine(crop, W, (crop.shape[1], crop.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
            if len(fills) == 2:
                a_ = (n - (Bd["A"] - 1)) / float(Bd["B"] + 1 - (Bd["A"] - 1)); fill = cv2.addWeighted(fills[Bd["rA"]], 1 - a_, fills[Bd["rB"]], a_, 0)
            else: fill = list(fills.values())[0]
            full = fr.copy(); full[RY0:RY1, RX0:RX1] = fill
            fr = (fr.astype(np.float32) * (1 - Bd["disk"]) + full.astype(np.float32) * Bd["disk"]).round().astype(np.uint8)
            if DBG and (n - Bd["A"]) % 6 == 0:
                x0 = max(0, min(560, Bd["c"][0] - 260)); y0 = max(0, Bd["c"][1] - 260); cv2.imwrite(f"{DBG}/badge_{n:04d}.jpg", np.hstack([src[y0:y0 + 520, x0:x0 + 520], fr[y0:y0 + 520, x0:x0 + 520]]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    band = fr[BY0:BY1, BX0:BX1]; m = cap_mask(band)
    if m is not None:
        ip = cv2.inpaint(band, m, 5, cv2.INPAINT_TELEA); n_cap += 1
        soft = cv2.GaussianBlur(ip, (0, 0), 3.2); a_ = (cv2.GaussianBlur(m, (0, 0), 2.5).astype(np.float32) / 255.0)[..., None]
        fr[BY0:BY1, BX0:BX1] = (ip.astype(np.float32) * (1 - a_) + soft.astype(np.float32) * a_).round().astype(np.uint8)
    enc.stdin.write(fr.tobytes())
    if DBG and n % 12 == 6: rows.append(cv2.resize(np.hstack([src[BY0 + 30:BY1 - 30, BX0:BX1], fr[BY0 + 30:BY1 - 30, BX0:BX1]]), None, fx=.4, fy=.4))
for _ in range(7): enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); cap.release()
T = N_END / 25.0
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", f"{T:.3f}", "-i", SRC, "-vn", "-af", f"afade=t=out:st={T - .025:.3f}:d=0.025,apad=pad_dur=0.28", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", OUTA], check=True)
if DBG and rows: cv2.imwrite(f"{DBG}/caps.jpg", np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(os.path.basename(SRC), "frames", N_END + 7, "captions on", n_cap, "leaks", LEAKS, "badges", [(b["A"], b["B"], b["rA"], b["rB"]) for b in BADGES])
