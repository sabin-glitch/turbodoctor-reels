"""Whisper on each sentence window: mix vs source, errors against the curated text. python3 asr_clip.py <reel_dir>"""
import sys, json, subprocess, tempfile, os, re, unicodedata, soundfile as sf, sherpa_onnx
R = sys.argv[1]; M = "/home/claude/models"; WH = f"{M}/sherpa-onnx-whisper-turbo"
wh = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{WH}/turbo-encoder.int8.onnx", decoder=f"{WH}/turbo-decoder.int8.onnx", tokens=f"{WH}/turbo-tokens.txt", language="ro", task="transcribe", num_threads=2)
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn")).split()
def dec(wav, a, b):
    tmp = tempfile.mktemp(suffix=".wav"); subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(max(0, a)), "-t", str(b - a), "-i", wav, "-af", "highpass=f=90,dynaudnorm=f=150:g=7", "-ac", "1", "-ar", "16000", tmp], check=True)
    x, sr = sf.read(tmp, dtype="float32"); os.remove(tmp); s = wh.create_stream(); s.accept_waveform(sr, x); wh.decode_stream(s); return s.result.text.strip()
def wer(r, h):
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(h) + 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (r[i - 1] != h[j - 1]))
    return d[-1]
tl = json.load(open(f"{R}/out/timeline.json")); cur = json.load(open(f"{R}/out/curated.json")); W = tl["words"]; tot = {"src": 0, "mix": 0}; n = 0; worst = []
for i, c in enumerate(cur):
    ws = [w for w in W if w["win"] == i]
    if not ws: continue
    a, b = ws[0]["os"] - .25, ws[-1]["oe"] + .3; ref = norm(c); n += len(ref); e = {}
    for k, f in (("src", f"{R}/audio/src48.wav"), ("mix", f"{R}/audio/mix_final.wav")):
        h = dec(f, a, b); e[k] = wer(ref, norm(h)); tot[k] += e[k]
        if k == "mix": hm = h
    if e["mix"] > e["src"] + 1: worst.append(f"   [{i}] sursă {e['src']} / mix {e['mix']} din {len(ref)}: {hm}")
print(f"ASR {os.path.basename(R)}: sursă {tot['src']}/{n}, mix {tot['mix']}/{n}" + ("" if not worst else "\n" + "\n".join(worst)))
