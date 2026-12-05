# -*- coding: utf-8 -*-
"""Vocea de TEST, generată local cu Piper (vocea românească „mihai”). Nu folosește ElevenLabs.
   python3 ttsgen.py [nr rânduri...]  ->  vo/rNN.wav + vo/durs.json
Modelul: vits-piper-ro_RO-mihai-medium din release-ul „tts-models” al k2-fsa/sherpa-onnx (TTS_MODEL = dosarul lui)."""
import sys, os, json, re, warnings
import numpy as np, soundfile as sf
warnings.simplefilter('ignore')
from piper import PiperVoice
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('TTS_MODEL', '/home/claude/w/film/tts/model/vits-piper-ro_RO-mihai-medium')
from script import ROWS
FON = [('ball bearing', 'bol bering'), ('Garrett', 'Gheret'), ('diesel', 'dizel')]


def clean(t):
    for a, b in FON: t = t.replace(a, b)
    return t


def main(rows):
    voice = PiperVoice.load(M + '/ro_RO-mihai-medium.onnx', config_path=M + '/ro_RO-mihai-medium.onnx.json')
    dj = HERE + '/vo/durs.json'
    durs = json.load(open(dj)) if os.path.exists(dj) else [0.0] * len(ROWS)
    if len(durs) != len(ROWS): durs = [0.0] * len(ROWS)
    for i in (rows or range(len(ROWS))):
        parts = [np.asarray(ch.audio_float_array, dtype=np.float32) for ch in voice.synthesize(clean(ROWS[i][1]))]
        sr = voice.config.sample_rate; gap = np.zeros(int(0.16 * sr), np.float32); x = []
        for k, p in enumerate(parts):
            if k: x.append(gap)
            x.append(p)
        x = np.concatenate(x)
        idx = np.where(np.abs(x) > 0.004)[0]
        if len(idx): x = x[max(0, idx[0] - int(0.03 * sr)):min(len(x), idx[-1] + int(0.12 * sr))]
        sf.write(HERE + '/vo/r%02d.wav' % (i + 1), x, sr); durs[i] = round(len(x) / sr, 3)
        print(i + 1, durs[i], flush=True)
    json.dump(durs, open(dj, 'w'))
    print('TOTAL', round(sum(durs), 1))


if __name__ == '__main__':
    main([int(v) - 1 for v in sys.argv[1:]])
