# -*- coding: utf-8 -*-
"""Vocea de test, generată local (Piper, vocea românească „mihai”). NU folosește ElevenLabs.
   python3 ttsgen.py <film|all> [rânduri...]  ->  vo/<film>/rNN.wav + vo/<film>/durs.json
   LS (implicit 1.0 pentru rândurile 1-5, 1.05 pentru restul) = cât de rar vorbește."""
import sys, os, json, re
import numpy as np, soundfile as sf
import script as S
M = os.environ.get('TTS_MODEL', '/home/claude/work/tts/vits-piper-ro_RO-mihai-medium')
HERE = os.path.dirname(os.path.abspath(__file__))


def clean(t):
    t = S.say(t).replace('„', '').replace('”', '').replace('–', ', ')
    assert not re.search(r'\d', t), 'cifre nerostite: ' + t
    return t


def main(fid, rows):
    import warnings; warnings.simplefilter('ignore')
    from piper import PiperVoice, SynthesisConfig
    voice = PiperVoice.load(M + '/ro_RO-mihai-medium.onnx', config_path=M + '/ro_RO-mihai-medium.onnx.json')
    R = S.BY[fid]['rows']; d = os.path.join(HERE, 'vo', fid); os.makedirs(d, exist_ok=True)
    dj = os.path.join(d, 'durs.json'); durs = json.load(open(dj)) if os.path.exists(dj) else [0.0] * len(R)
    if len(durs) != len(R): durs = [0.0] * len(R)
    for i in (rows or range(len(R))):
        ls = float(os.environ.get('LS', '1.0' if i < 5 else '1.05'))
        parts = [np.asarray(ch.audio_float_array, dtype=np.float32) for ch in voice.synthesize(clean(R[i][0]), syn_config=SynthesisConfig(length_scale=ls))]
        sr = voice.config.sample_rate; gap = np.zeros(int(0.14 * sr), np.float32); x = []
        for k, p in enumerate(parts):
            if k: x.append(gap)
            x.append(p)
        x = np.concatenate(x); idx = np.where(np.abs(x) > 0.004)[0]
        if len(idx): x = x[max(0, idx[0] - int(0.03 * sr)):min(len(x), idx[-1] + int(0.12 * sr))]
        sf.write(os.path.join(d, 'r%02d.wav' % (i + 1)), x, sr); durs[i] = round(len(x) / sr, 3)
    json.dump(durs, open(dj, 'w')); print(fid, 'TOTAL', round(sum(durs), 1), 's;', len(durs), 'rânduri; pe scurt', round(sum(durs[:5]), 1), 's; cel mai lung', max(durs))


if __name__ == '__main__':
    ids = [f['id'] for f in S.FILME] if sys.argv[1] == 'all' else [sys.argv[1]]
    for fid in ids: main(fid, [int(v) - 1 for v in sys.argv[2:]])
