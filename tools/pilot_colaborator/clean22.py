"""Pilot #22 (Pilitura): clean the collaborator's edit so our graphics can go on top.
 - cut before their end transition (frames 0..911 = 0..36.48 s, 25 fps)
 - remove the burned-in word-by-word captions (white text, y ~1257-1330) by per-frame inpainting
 - remove the round icon badge (frames 245..293, top-left) with a motion-compensated clean plate from the same shot
 - replace their coloured light-leak transition in the middle (frames 189..203) with a freeze of the last clean frame and a plain cut at 8.00 s
 - hold the last clean frame 0.28 s (N_TAIL), so the last word is not cut off
No crop, no zoom, no reordering: every frame stays where it was.
All constants (frame numbers, caption band, badge position) belong to this one clip: read them again from a contact sheet for any other clip.
Audio is handled separately: the original track cut at 36.48 s with a 25 ms fade-out, then 0.28 s of silence to match the held frames.
Usage: python3 clean22.py <in.mp4> <out_noaudio.mp4> [--debug dir]"""
import sys, os, subprocess
import cv2, numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
DBG = sys.argv[sys.argv.index("--debug") + 1] if "--debug" in sys.argv else None
N_END = 912                      # first frame of their end transition (light leak)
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


# ---- badge ----
B_A, B_B = 245, 293              # first / last frame with the badge visible
REF_A, REF_B = 243, 295          # clean frames of the same shot, just before / after
BC, BR = (238, 308), 136         # badge centre and the radius replaced (pop-in overshoot + glow)
RX0, RY0, RX1, RY1 = 0, 40, 400, 600   # region used to follow the background (left of the presenter)


def ecc_warp(ref_g, cur_g, mask):
    W = np.eye(2, 3, dtype=np.float32)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    try:
        _, W = cv2.findTransformECC(ref_g, cur_g, W, cv2.MOTION_AFFINE, crit, mask, 5)
    except cv2.error:
        _, W = cv2.findTransformECC(ref_g, cur_g, np.eye(2, 3, dtype=np.float32), cv2.MOTION_TRANSLATION, crit, mask, 5)
    return W


cap = cv2.VideoCapture(SRC)
fps = cap.get(cv2.CAP_PROP_FPS); assert abs(fps - 25) < 1e-3, fps
frames_ref = {}
LEAK_A, LEAK_B, LEAK_CUT = 189, 203, 200   # leak on frames 189..203; 189..199 <- frame 188 (freeze under the punchline title), 200..203 <- frame 204 (cut at 8.00 s, in the pause)
N_TAIL = 7                       # the last clean frame is held 0.28 s, so the last word is not cut off by the end transition
# first pass: grab the two clean reference frames for the badge plate and the two frames held over the light leak
for n in range(REF_B + 1):
    ok, fr = cap.read(); assert ok
    if n in (REF_A, REF_B, LEAK_A - 1, LEAK_B + 1): frames_ref[n] = fr.copy()
cap.release()
refA, refB = frames_ref[REF_A], frames_ref[REF_B]
gA = cv2.cvtColor(refA[RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY); gB = cv2.cvtColor(refB[RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY)
emask = np.full(gA.shape, 255, np.uint8); cv2.circle(emask, (BC[0] - RX0, BC[1] - RY0), BR + 16, 0, -1)
emask[230 - RY0:, 385 - RX0:] = 0      # keep away from the presenter's head / shoulder
disk = np.zeros(refA.shape[:2], np.float32); cv2.circle(disk, BC, BR, 1.0, -1); disk = cv2.GaussianBlur(disk, (0, 0), 5)[..., None]

enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "25", "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-r", "25", OUT], stdin=subprocess.PIPE)
cap = cv2.VideoCapture(SRC)
dbg_rows = []; n_cap = 0
for n in range(N_END):
    ok, fr = cap.read(); assert ok, n
    src = fr.copy() if DBG else None
    if LEAK_A <= n <= LEAK_B: fr = frames_ref[LEAK_A - 1 if n < LEAK_CUT else LEAK_B + 1].copy()
    # badge: fill the disk from the two clean frames, each warped onto this frame's background
    if B_A - 1 <= n <= B_B + 1:
        g = cv2.cvtColor(fr[RY0:RY1, RX0:RX1], cv2.COLOR_BGR2GRAY)
        fills = []
        for ref, gref in ((refA, gA), (refB, gB)):
            W = ecc_warp(gref, g, emask)           # maps cur coords -> ref coords (inverse warp convention of ECC)
            crop = ref[RY0:RY1, RX0:RX1]
            fills.append(cv2.warpAffine(crop, W, (crop.shape[1], crop.shape[0]), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
        a = (n - (B_A - 1)) / float(B_B + 1 - (B_A - 1))
        fill = cv2.addWeighted(fills[0], 1 - a, fills[1], a, 0)
        full = fr.copy(); full[RY0:RY1, RX0:RX1] = fill
        fr = (fr.astype(np.float32) * (1 - disk) + full.astype(np.float32) * disk).round().astype(np.uint8)
    # captions
    band = fr[BY0:BY1, BX0:BX1]
    m = cap_mask(band)
    if m is not None:
        ip = cv2.inpaint(band, m, 5, cv2.INPAINT_TELEA); n_cap += 1
        soft = cv2.GaussianBlur(ip, (0, 0), 3.2); a_ = (cv2.GaussianBlur(m, (0, 0), 2.5).astype(np.float32) / 255.0)[..., None]
        fr[BY0:BY1, BX0:BX1] = (ip.astype(np.float32) * (1 - a_) + soft.astype(np.float32) * a_).round().astype(np.uint8)
    enc.stdin.write(fr.tobytes())
    if DBG and n % 9 == 0:
        a_ = src[BY0 + 30:BY1 - 30, BX0:BX1]; b_ = fr[BY0 + 30:BY1 - 30, BX0:BX1]
        t = np.hstack([a_, b_]); cv2.putText(t, str(n), (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2); dbg_rows.append(cv2.resize(t, None, fx=.5, fy=.5))
    if DBG and B_A - 2 <= n <= B_B + 2 and (n - B_A) % 4 == 0:
        cv2.imwrite(f"{DBG}/badge_{n:04d}.jpg", np.hstack([src[40:560, 0:520], fr[40:560, 0:520]]), [cv2.IMWRITE_JPEG_QUALITY, 90])
for _ in range(N_TAIL): enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); cap.release()
print(f"frames {N_END}, captions inpainted on {n_cap}")
if DBG:
    per = 26
    for k in range(0, len(dbg_rows), per):
        cv2.imwrite(f"{DBG}/cap_{k // per}.jpg", np.vstack(dbg_rows[k:k + per]), [cv2.IMWRITE_JPEG_QUALITY, 88])
