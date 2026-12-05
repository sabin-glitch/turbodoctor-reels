# -*- coding: utf-8 -*-
"""Vocea de test, generata local si gratuit (Piper, vocea romaneasca "mihai"). Nu foloseste ElevenLabs.
   python3 -I ttsgen.py [randuri...]   ->  vo/rows2/rNN.wav + vo/durs2.json
Modelul sta in tts/model (descarcat din k2-fsa/sherpa-onnx, release-ul "tts-models")."""
import sys, os, json, re
import numpy as np
import soundfile as sf
from piper import PiperVoice

HERE = '/home/claude/vf'
M = HERE + '/tts/model/vits-piper-ro_RO-mihai-medium'
SPEED = float(os.environ.get('TTS_SPEED', '1.0'))
# scrieri fonetice pentru cuvintele straine (vocea citeste romaneste)
FON = [('wastegate', 'ueistgheit'), ('Wastegate', 'Ueistgheit'), ('turbo lag', 'turbo leg'), ('intercooler', 'intercúler'), ('service', 'servis'),
       ('Büchi', 'Biuhi'), ('diesel', 'dizel'), ('E-Ge-Re', 'e ge re'), ('A pe R', 'a pe re'), ('ralanti', 'ralantí')]


def clean(t):
    t = re.sub(r'^\[[a-z]+\]\s*', '', t)
    for a, b in FON: t = t.replace(a, b)
    return t


def main(rows):
    say = json.load(open(HERE + '/vo/say2.json'))
    import warnings; warnings.simplefilter('ignore')
    voice = PiperVoice.load(M + '/ro_RO-mihai-medium.onnx', config_path=M + '/ro_RO-mihai-medium.onnx.json')
    os.makedirs(HERE + '/vo/rows2', exist_ok=True)
    dj = HERE + '/vo/durs2.json'
    durs = json.load(open(dj)) if os.path.exists(dj) else [0.0] * len(say)
    for i in (rows or range(len(say))):
        parts = [np.asarray(ch.audio_float_array, dtype=np.float32) for ch in voice.synthesize(clean(say[i]))]
        sr = voice.config.sample_rate; gap = np.zeros(int(0.16 * sr), np.float32); x = []
        for k, p in enumerate(parts):
            if k: x.append(gap)
            x.append(p)
        x = np.concatenate(x)
        idx = np.where(np.abs(x) > 0.004)[0]
        if len(idx): x = x[max(0, idx[0] - int(0.03 * sr)):min(len(x), idx[-1] + int(0.12 * sr))]
        sf.write(HERE + '/vo/rows2/r%02d.wav' % (i + 1), x, sr); durs[i] = round(len(x) / sr, 3)
        print(i + 1, durs[i], flush=True)
    json.dump(durs, open(dj, 'w'))
    print('TOTAL', round(sum(durs), 1))


if __name__ == '__main__':
    main([int(v) - 1 for v in sys.argv[1:]])
