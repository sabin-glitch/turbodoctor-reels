# Taie pachetele (vo/raw/sdbNN.mp3, sloturi fixe de 16 s) în rânduri: vo/takes/L###.wav (44,1 kHz mono), tăiate de liniște, + vo/meas.json.
# Verifică fiecare rând cu Parakeet (recunoaștere de vorbire): vo/asr.json.   python3 vo_split.py [NN ...]
import json, subprocess, os, sys, re, unicodedata, difflib, numpy as np, soundfile as sf
SR = 44100; S = 16.0; os.makedirs('vo/takes', exist_ok=True)
L = json.load(open('vo/lines.json'))['lines']
MP = 'vo/meas.json'; M = json.load(open(MP)) if os.path.exists(MP) else {}
AP = 'vo/asr.json'; A = json.load(open(AP)) if os.path.exists(AP) else {}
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
for b in (sys.argv[1:] or [f'{i:02d}' for i in range(14)]):
    f = f'vo/raw/sdb{b}.mp3'
    if not os.path.exists(f): print('lipsă', f); continue
    x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    for j in range(20):
        i = int(b) * 20 + j
        if i >= len(L): break
        seg = x[max(0, int((j * S - 0.25) * SR)):int(((j + 1) * S - 0.2) * SR)]
        e = np.abs(seg); thr = max(0.012, 0.03 * e.max()); nz = np.nonzero(e > thr)[0]
        a0 = max(0, nz[0] - int(0.05 * SR)); a1 = min(len(seg), nz[-1] + int(0.12 * SR)); y = seg[a0:a1].copy()
        k = int(0.012 * SR); y[:k] *= np.linspace(0, 1, k); y[-k:] *= np.linspace(1, 0, k)
        sf.write(f'vo/takes/L{i:03d}.wav', y, SR, subtype='PCM_16')
        fr = int(0.02 * SR); en = np.array([np.abs(y[q:q + fr]).max() for q in range(0, len(y) - fr, fr)]); q = en < thr; run = mx = 0
        for v in q:
            run = run + 1 if v else 0; mx = max(mx, run)
        text, toks = rec(y); want = norm(L[i]['v']); got = norm(text)
        r = max(difflib.SequenceMatcher(None, ' '.join(w_), ' '.join(got)).ratio() for w_ in (want, norm(L[i]['show'])))
        ws = []; cur = ''; t0 = 0
        for tk, ts in toks:
            if tk.startswith(' ') or not cur:
                if cur.strip(): ws.append([cur.strip(), round(t0, 2)])
                cur = tk; t0 = ts
            else: cur += tk
        if cur.strip(): ws.append([cur.strip(), round(t0, 2)])
        M[str(i)] = dict(sp=round(len(y) / SR, 3), pause=round(mx * 0.02, 2), peak=round(float(e.max()), 3), rms=round(float(np.sqrt((y ** 2).mean())), 4))
        A[str(i)] = dict(r=round(r, 3), text=text, words=ws)
        if r < 0.88 or M[str(i)]['pause'] > 0.8: print(i, M[str(i)]['sp'], 'pauză', M[str(i)]['pause'], round(r, 2), '|', text, '|', L[i]['v'])
    print('pachet', b, 'gata', flush=True)
json.dump(M, open(MP, 'w')); json.dump(A, open(AP, 'w'), ensure_ascii=False)
