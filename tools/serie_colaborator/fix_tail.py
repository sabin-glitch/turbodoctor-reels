"""The voice runs ~0.35 s into their end transition: hold the last clean frame until the last word ends. python3 fix_tail.py <NN>"""
import sys, json, subprocess, numpy as np, soundfile as sf, math, os
N = sys.argv[1]; W = "/home/claude/work"; cfg = json.load(open(f"{W}/cfg/v{N}.json")); end = cfg["end"] / 25
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", f"{W}/in/v{N}.mp4", "-vn", "-ac", "1", "-ar", "16000", "/tmp/ft.wav"], check=True)
x, sr = sf.read("/tmp/ft.wav"); h = int(.02 * sr); voice_end = end
for k in range(0, 40):   # first 60 ms of silence after the end frame
    a = int((end - .1 + k * .02) * sr); db = [20 * np.log10(np.sqrt((x[a + j * h:a + (j + 1) * h] ** 2).mean()) + 1e-6) for j in range(3)]
    if max(db) < -42: voice_end = end - .1 + k * .02; break
else: voice_end = end + .4
tail = min(.62, max(.12, voice_end - end + .08)); nt = math.ceil(tail * 25); V = f"{W}/clean/v{N}_clean_noaudio.mp4"
nb = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", V], capture_output=True, text=True).stdout.strip())
base = cfg["end"]            # frames before any hold
if nb != base + 7: print("unexpected frame count", nb, base); sys.exit(1)
extra = nt - 7
if extra > 0:
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", V, "-vf", f"tpad=stop_mode=clone:stop_duration={extra / 25:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "10", "-pix_fmt", "yuv420p", "-r", "25", "/tmp/ft.mp4"], check=True)
    os.replace("/tmp/ft.mp4", V)
tot = (base + max(nt, 7)) / 25; T = end + tail - .02
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-t", f"{T:.3f}", "-i", f"{W}/in/v{N}.mp4", "-vn", "-af", f"afade=t=out:st={T - .03:.3f}:d=0.03,apad=whole_dur={tot:.3f}", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", f"{W}/clean/v{N}_audio.wav"], check=True)
print(f"v{N} voice ends {voice_end - end:+.2f} s after the end frame, hold {max(nt, 7)} frames, total {tot:.2f} s, audio {sf.info(f'{W}/clean/v{N}_audio.wav').duration:.2f}")
