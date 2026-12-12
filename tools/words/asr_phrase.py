"""Robust check of one phrase: Whisper turbo on many window placements. python3 asr_phrase.py <word> <a0> <a1> <b0> <b1> <n> label=wav ..."""
import sys, subprocess, tempfile, os, re, unicodedata, soundfile as sf, sherpa_onnx, numpy as np
M = "/home/claude/models"; WH = f"{M}/sherpa-onnx-whisper-turbo"
wh = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f"{WH}/turbo-encoder.int8.onnx", decoder=f"{WH}/turbo-decoder.int8.onnx",
    tokens=f"{WH}/turbo-tokens.txt", language="ro", task="transcribe", num_threads=2)
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in s if unicodedata.category(c) != "Mn"))
word, a0, a1, b0, b1, n = sys.argv[1], *map(float, sys.argv[2:6]), int(sys.argv[6])
W = [(round(a0 + (a1 - a0) * i / (n - 1), 2), round(b0 + (b1 - b0) * ((i * 7) % n) / (n - 1), 2)) for i in range(n)]
for lab, wav in [a.split("=", 1) for a in sys.argv[7:]]:
    ok = 0; outs = []
    for a, b in W:
        tmp = tempfile.mktemp(suffix=".wav")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", wav, "-af", "highpass=f=90,dynaudnorm=f=150:g=7", "-ac", "1", "-ar", "16000", tmp], check=True)
        x, sr = sf.read(tmp, dtype="float32"); os.remove(tmp)
        s = wh.create_stream(); s.accept_waveform(sr, x); wh.decode_stream(s); t = s.result.text.strip(); outs.append(t); ok += word in norm(t).split()
    print(f"{lab}: '{word}' {ok}/{n}   greșit: " + " | ".join(sorted(set(o for o in outs if word not in norm(o).split()))))
