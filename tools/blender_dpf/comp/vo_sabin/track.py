# Sabin's voice on the film: copies the measurements into vo/ (the film reads vo/meas.json and vo/words.json), works out where every line
# starts (film.py --cues) and lays the takes on one track at those times, -16 LUFS.        python3 vo_sabin/track.py
import json, os, subprocess, sys, shutil, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); COMP = os.path.dirname(HERE); os.chdir(COMP)
M = json.load(open('vo_sabin/meas.json')); A = json.load(open('vo_sabin/asr.json')); PL = json.load(open('vo_sabin/plan.json'))
pick = PL.get('pick', {})                                          # line -> suffix of the take used (a redone line), '' = first take
os.makedirs('vo/claudiu', exist_ok=True)
for f in ('meas.json', 'words.json', 'cues.json'):
    if os.path.exists('vo/' + f) and not os.path.exists('vo/claudiu/' + f): shutil.copy('vo/' + f, 'vo/claudiu/' + f)
N = 59
key = lambda i: str(i) + pick.get(str(i), '')
json.dump({str(i): {q: M[key(i)][q] for q in ('dur', 'a', 'b', 'sp')} for i in range(N)}, open('vo/meas.json', 'w'))
import re, unicodedata, difflib
sys.path.insert(0, COMP); import script as SC


def norm(t):
    t = t.replace('e-ge-re', 'egr').replace('E-ge-re', 'egr')
    t = unicodedata.normalize('NFD', t.lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]', ' ', t).split()


def aligned(i):
    """the script's own words with times taken from the recognised words (difflib alignment; gaps interpolated), merged with the recognised words."""
    asr = A[key(i)]['words']; sw = norm(SC.SAY[i]); aw = [w for w, _ in asr]; at = [t for _, t in asr]
    T = [None] * len(sw)
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, sw, aw, autojunk=False).get_opcodes():
        if op in ('equal', 'replace'):
            for k in range(a1 - a0):
                T[a0 + k] = at[b0 + min(k, b1 - b0 - 1)] if b1 > b0 else None
    known = [(k, t) for k, t in enumerate(T) if t is not None]
    for k in range(len(T)):
        if T[k] is None:
            lo = max([(kk, t) for kk, t in known if kk < k], default=(-1, 0.0)); hi = min([(kk, t) for kk, t in known if kk > k], default=(len(T), M[key(i)]['sp']))
            T[k] = lo[1] + (hi[1] - lo[1]) * (k - lo[0]) / (hi[0] - lo[0])
    out = [[w, round(t, 2)] for w, t in zip(sw, T)] + [[w, t] for w, t in asr]
    return sorted(out, key=lambda x: x[1])


json.dump({str(i): aligned(i) for i in range(N)}, open('vo/words.json', 'w'), ensure_ascii=False)
subprocess.run([sys.executable, 'film.py', '--cues', 'vo/cues.json'], check=True, stderr=subprocess.DEVNULL)
C = json.load(open('vo/cues.json')); cues, dur = C['cues'], C['dur']
SR = 44100; out = np.zeros(int((dur + 0.5) * SR), np.float32)
for i in range(N):
    y, sr = sf.read(f'vo_sabin/takes/L{i:03d}{pick.get(str(i), "")}.wav', dtype='float32'); assert sr == SR
    s0 = int(round((cues[i] - M[key(i)]['lead']) * SR)); out[s0:s0 + len(y)] += y
import pyloudnorm as pyln
lo = pyln.Meter(SR).integrated_loudness(out); g = 10 ** ((-16.0 - lo) / 20); out *= g
pk = np.abs(out).max()
if pk > 0.89: out *= 0.89 / pk
out = out[:int(dur * SR)]
sf.write('vo_sabin/DPF_sabin_voce.wav', out, SR, subtype='PCM_16')
print('track', round(len(out) / SR, 2), 's, loudness before', round(lo, 2), 'LUFS, peak', round(20 * np.log10(np.abs(out).max()), 2), 'dBFS; film', dur, 's')
