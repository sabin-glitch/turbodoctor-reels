"""Re-render only frames [start, end) of a finished reel and splice them into its master (small overlay fix, no full re-render):
   python3 render_part.py <slug> <start_s> <end_s> <master.mp4> <out.mp4>
Frame n of the master = renderFrame(n) (finish.sh muxes the render with -c:v copy), so the splice is frame-exact."""
import os, sys, base64, subprocess
slug, s_t, e_t, master, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
R = f"/home/claude/reels/{slug}"; os.environ["REEL_ROOT"] = R; sys.path.insert(0, R)
import render
from playwright.sync_api import sync_playwright
s, e = int(round(s_t * 30)), int(round(e_t * 30))
seg = f"{R}/out/seg_fix.mp4"
render.write_data()
with sync_playwright() as pw:
    b, pg, errs = render.open_compositor(pw)
    cdp = pg.context.new_cdp_session(pg)
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-framerate", "30", "-c:v", "mjpeg", "-i", "-",
                            "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", seg], stdin=subprocess.PIPE)
    for n in range(s, e):
        pg.evaluate(f"window.renderFrame({n})")
        r = cdp.send("Page.captureScreenshot", {"format": "jpeg", "quality": 93, "optimizeForSpeed": True})
        enc.stdin.write(base64.b64decode(r["data"]))
    enc.stdin.close(); enc.wait(); b.close()
    print("segment frames", s, e, "errors:", errs, flush=True)
fc = (f"[0:v]split=2[m1][m2];[m1]trim=end_frame={s},setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];"
      f"[m2]trim=start_frame={e},setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", master, "-i", seg, "-filter_complex", fc, "-map", "[v]", "-map", "0:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-maxrate", "11M", "-bufsize", "22M", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "copy", "-movflags", "+faststart", out], check=True)
print("SPLICE_OK", out, flush=True)
