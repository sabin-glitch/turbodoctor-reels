# Cuts the voice packs (vo_sabin/raw/<pack>.mp3, brought in through fetch-sources) into lines: vo_sabin/takes/L###.wav (44.1 kHz mono),
# measures them (vo_sabin/meas.json: a/b = speech start/end in the take, sp = speech length, lead = take start -> speech) and checks every line
# with Parakeet speech recognition (vo_sabin/asr.json, word start times from the start of speech).      python3 vo_sabin/split.py [pack ...]
import json, subprocess, os, sys, re, unicodedata, difflib, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, os.path.dirname(HERE))
import script as SC
SR = 44100; os.makedirs('takes', exist_ok=True)
PL = json.load(open('plan.json'))
M = json.load(open('meas.json')) if os.path.exists('meas.json') else {}
A = json.load(open('asr.json')) if os.path.exists('asr.json') else {}
import sherpa_onnx
PK = '/home/claude/work/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8'
asr = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{PK}/encoder.int8.onnx', decoder=f'{PK}/decoder.int8.onnx', joiner=f'{PK}/joiner.int8.onnx',
                                                    tokens=f'{PK}/tokens.txt', num_threads=2, model_type='nemo_transducer')


def norm(s):
    s = unicodedata.normalize('NFD', s.lower()); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9 ]', ' ', s).split()


def rec(x):
    y = np.interp(np.arange(0, len(x), SR / 16000.0), np.arange(len(x)), x).astype(np.float32)
    st = asr.create_stream(); st.accept_waveform(16000, y); asr.decode_stream(st)
    r = st.result; return r.text, list(zip(r.tokens, r.timestamps))


for pk in (sys.argv[1:] or sorted(PL['packs'])):
    f = f'raw/sbv_{pk}.mp3'
    if not os.path.exists(f): print('missing', f); continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    P = PL['packs'][pk]; lens = P['lens']
    # the preview is an MP3 copy: find its small constant delay from the first gap
    t = lens[0]; best = None
    for o in range(-2500, 4000, 50):
        g = np.abs(x[max(0, t + o + 2000):t + o + SR // 2 - 2000]).max()
        if best is None or g < best[0]: best = (g, o)
    off = best[1]; t = 0
    for j, n in enumerate(lens):
        i = P['lines'][j]; sfx = P.get('suffixes', [P.get('suffix', '')] * len(lens))[j]; key = str(i) + sfx
        seg = x[max(0, t + off - 1500):t + off + n + 1500]; t += n + SR // 2
        e = np.abs(seg); thr = max(0.012, 0.03 * e.max()); nz = np.nonzero(e > thr)[0]
        a0 = max(0, nz[0] - int(0.05 * SR)); a1 = min(len(seg), nz[-1] + int(0.12 * SR)); y = seg[a0:a1].copy()
        k = int(0.012 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
        sf.write(f'takes/L{i:03d}{sfx}.wav', y, SR, subtype='PCM_16')
        lead = (nz[0] - a0) / SR; sp = (nz[-1] - nz[0]) / SR
        fr = int(0.02 * SR); en = np.array([np.abs(y[q:q + fr]).max() for q in range(0, len(y) - fr, fr)]); q = en < thr; run = mx = 0
        for v in q[5:-5]:
            run = run + 1 if v else 0; mx = max(mx, run)
        text, toks = rec(y); want = norm(SC.SAY[i]); got = norm(text)
        r = difflib.SequenceMatcher(None, ' '.join(want), ' '.join(got)).ratio()
        ws = []; cur = ''; t0 = 0
        for tk, ts in toks:
            if tk.startswith(' ') or not cur:
                if cur.strip(): ws.append([cur.strip(), round(t0 - lead, 2)])
                cur = tk; t0 = ts
            else: cur += tk
        if cur.strip(): ws.append([cur.strip(), round(t0 - lead, 2)])
        ws = [[' '.join(norm(w)) or w, tt] for w, tt in ws]
        M[key] = dict(dur=round(len(y) / SR, 3), lead=round(lead, 3), a=round(lead, 3), b=round(lead + sp, 3), sp=round(sp, 3), pause=round(mx * 0.02, 2),
                      peak=round(float(e.max()), 3), cps=round(len(SC.SAY[i]) / sp, 1))
        A[key] = dict(r=round(r, 3), text=text, words=ws)
        flag = '   <<<<' if r < 0.93 else ''
        print(f'{key:>4} {sp:5.2f}s {M[key]["cps"]:4.1f}c/s pauza {M[key]["pause"]:.2f}  r={r:.3f} {flag}')
        if flag: print('      AUZIT:', text, '\n      SCRIS:', SC.SAY[i])
    print('pack', pk, 'offset', off, 'length', len(x), 'expected', sum(lens) + len(lens) * (SR // 2))
json.dump(M, open('meas.json', 'w'), indent=0); json.dump(A, open('asr.json', 'w'), ensure_ascii=False, indent=0)
