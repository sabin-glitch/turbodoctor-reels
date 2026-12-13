"""Sentence windows from Parakeet's punctuation: python3 auto_wins.py <reel_dir>  -> out/wins.json (then transcribe2.py)"""
import json, sys
R = sys.argv[1]; segs = json.load(open(f"{R}/out/transcript.json")); import soundfile as sf
dur = sf.info(f"{R}/audio/voice16k.wav").duration; cuts = []
for s in segs:
    tk, ts = s["tokens"], s["token_ts"]
    for i, t in enumerate(tk):
        if t.strip() in (".", "?", "!") and i + 1 < len(tk):
            j = i + 1
            while j < len(tk) and not tk[j].startswith(" "): j += 1
            if j < len(tk): cuts.append(round(s["start"] + ts[j] - 0.08, 2) if ts[j] < 100 and ts[j] <= s["end"] - s["start"] + 1 else None)
    cuts.append(round(s["end"] + 0.1, 2))
abs_ts = any(s["token_ts"] and s["token_ts"][-1] > s["end"] - s["start"] + 1 for s in segs[1:])
if abs_ts:   # token times already absolute
    cuts = []
    for s in segs:
        tk, ts = s["tokens"], s["token_ts"]
        for i, t in enumerate(tk):
            if t.strip() in (".", "?", "!"):
                j = i + 1
                while j < len(tk) and not tk[j].startswith(" "): j += 1
                if j < len(tk): cuts.append(round(ts[j] - 0.08, 2))
        cuts.append(round(s["end"] + 0.1, 2))
cuts = sorted(c for c in set(cuts) if c and 0.3 < c < dur - 0.3); wins = []; a = 0.0
for c in cuts:
    if c - a >= 0.45: wins.append([a, c]); a = c
wins.append([a, round(dur, 2)])
json.dump(wins, open(f"{R}/out/wins.json", "w")); print(wins)
