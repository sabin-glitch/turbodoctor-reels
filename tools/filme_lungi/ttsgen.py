# -*- coding: utf-8 -*-
"""Vocea de test a filmelor lungi, generata local (Piper, vocea romaneasca "mihai"). NU foloseste ElevenLabs.
   python3 ttsgen.py <film> [randuri...]  ->  vo/fNN/rNN.wav + vo/fNN/durs.json
Modelul: release-ul "tts-models" al k2-fsa/sherpa-onnx (vits-piper-ro_RO-mihai-medium), in $TTS_MODEL."""
import sys, os, json, re
import numpy as np, soundfile as sf
from piper import PiperVoice
import sc

M = os.environ.get('TTS_MODEL', '/home/claude/fl/tts/vits-piper-ro_RO-mihai-medium')
# scrieri fonetice (vocea citeste romaneste); cifrele cu punct de mii se scriu in litere
FON = [('common rail', 'comăn reil'), ('2.0 HDi', 'doi zero haș de i'), ('Delphi', 'Delfi'), ('1.800', 'o mie opt sute'), ('2.000', 'două mii'), ('ralanti', 'ralantí'),
       ('wastegate', 'ueistgheit'), ('intercooler', 'intercúler'), ('service', 'servis'), ('diesel', 'dizel'), ('Diesel', 'Dizel'), ('EGR', 'e ge re'), ('DPF', 'de pe fe'),
       ('AdBlue', 'ed blu'), ('P0299', 'pe zero doi nouă nouă'), ('P0087', 'pe zero zero opt șapte'), ('100.000', 'o sută de mii'), ('200.000', 'două sute de mii'),
       ('150.000', 'o sută cincizeci de mii'), ('10–15.000', 'zece, cincisprezece mii'), ('piezo', 'piezo'), ('P0234', 'pe zero doi trei patru'), ('30.000', 'treizeci de mii'), ('P0401', 'pe zero patru zero unu'), ('3.000', 'trei mii'), ('Euro 6', 'Euro șase'), ('CP4', 'ce pe patru'), ('2.0 TDI', 'doi zero te de i'), ('1,6', 'unu virgulă șase'), ('P2002', 'pe doi zero zero doi'), ('600 de grade', 'șase sute de grade'), ('zece–cincisprezece', 'zece, cincisprezece'), ('biodiesel', 'biodizel'), ('km', 'kilometri')]


def clean(t):
    for a, b in FON: t = t.replace(a, b)
    return t.replace('–', ' până la ').replace('„', '').replace('”', '')


def main(film, rows):
    meta, caps, R = sc.load(film)
    import warnings; warnings.simplefilter('ignore')
    voice = PiperVoice.load(M + '/ro_RO-mihai-medium.onnx', config_path=M + '/ro_RO-mihai-medium.onnx.json')
    d = os.path.join(sc.HERE, 'vo', 'f%02d' % film); os.makedirs(d, exist_ok=True)
    from piper import SynthesisConfig
    CFG = SynthesisConfig(length_scale=float(os.environ.get('LS', '1.0')))      # LS > 1 = vorbire mai rara
    dj = os.path.join(d, 'durs.json'); durs = json.load(open(dj)) if os.path.exists(dj) else [0.0] * len(R)
    for i in (rows or range(len(R))):
        parts = [np.asarray(ch.audio_float_array, dtype=np.float32) for ch in voice.synthesize(clean(R[i]['say']), syn_config=CFG)]
        sr = voice.config.sample_rate; gap = np.zeros(int(0.16 * sr), np.float32); x = []
        for k, p in enumerate(parts):
            if k: x.append(gap)
            x.append(p)
        x = np.concatenate(x); idx = np.where(np.abs(x) > 0.004)[0]
        if len(idx): x = x[max(0, idx[0] - int(0.03 * sr)):min(len(x), idx[-1] + int(0.12 * sr))]
        sf.write(os.path.join(d, 'r%02d.wav' % (i + 1)), x, sr); durs[i] = round(len(x) / sr, 3)
    json.dump(durs, open(dj, 'w')); print('TOTAL', round(sum(durs), 1), 's;', len(durs), 'randuri; cel mai lung', max(durs))


if __name__ == '__main__':
    main(int(sys.argv[1]), [int(v) - 1 for v in sys.argv[2:]])
