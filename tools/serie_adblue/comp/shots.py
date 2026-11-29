"""Which plate (or panel) each spoken row gets, read from the row's image description in the scripts (film_lung.py, ep_*.py).
Codes: A-ans (whole system), A-rez (tank), A-pmp (pump), A-inc (heaters), A-inj (injector), A-mix (mixer), A-scr (SCR catalyst), A-nox (NOx sensor),
M-A / M-D (engine), F-*, T-* (filter, turbo -> the exhaust line), S (2D panel). OVR holds the hand-made exceptions: (film, row) -> dict."""
import re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import film_lung as F
from episoade import EP
from statx import rows_full

NUMW = {17: 'șaptesprezece'}


def rows(film):
    if film == 'L':
        R = [r for c in F.CH for r in c[1]]
        return R, dict(kind='L', tag='SISTEMUL ADBLUE · CUM FUNCȚIONEAZĂ')
    e = [x for x in EP if str(x['n']) == film][0]
    pill = 'EPISODUL FINAL' if e['n'] == 17 else f"EPISODUL {e['n']} DIN 17"
    tag = 'DE CE SE STRICĂ SISTEMUL ADBLUE · ' + ('FINAL' if e['n'] == 17 else f"EP. {e['n']}/17")
    return rows_full(e), dict(kind='ep', tag=tag, pill=pill, title=e.get('titlu') or e['nume'])


def has(s, *ws): return any(w in s for w in ws)


# rings: keyword in the spoken text -> anchor name, per (part, shot)
MARK = {
    ('ans', 'sec'): [(('rezervor',), 'tank'), (('pompa', 'pompă', 'pompe'), 'pump'), (('conduct',), 'line'), (('injector',), 'inj'), (('mixer',), 'mix'),
                     (('catalizatorul es-ce-re', 'catalizatorul SCR', 'catalizator es', 'SCR'), 'scr'), (('oxidare',), 'doc'), (('reținere',), 'asc'),
                     (('senzor',), 'nox1'), (('senzorii',), 'nox2'), (('evacuare', 'țeav'), 'outlet')],
    ('ans', 'ext'): [(('rezervor',), 'tank'), (('conduct', 'fir'), 'line'), (('injector',), 'inj'), (('senzor',), 'nox1'), (('senzorii', 'doi'), 'nox2'),
                     (('gura', 'umplere', 'bușon'), 'tcap'), (('catalizator',), 'scr')],
    ('ans', 'exh'): [(('injector',), 'inj'), (('mixer', 'palete'), 'mix'), (('catalizator', 'SCR', 'es-ce-re'), 'scr'), (('oxidare',), 'doc'),
                     (('senzor',), 'nox1'), (('reținere',), 'asc')],
    ('ans', 'mix'): [(('injector', 'jet'), 'tip'), (('mixer', 'palete'), 'mix')],
    ('ans', 'mix_dep'): [(('injector', 'vârf'), 'tip'), (('mixer', 'palete'), 'mix'), (('perete', 'țeav'), 'mix')],
    ('ans', 'scr'): [(('catalizator', 'strat', 'amoniac'), 'scr'), (('reținere',), 'asc')],
    ('tank', 'sec'): [(('nivel',), 'level'), (('bușon', 'aerisire', 'capac'), 'cap'), (('clapet',), 'flap'), (('umplere', 'gura'), 'head'),
                      (('pompa', 'pompă', 'modul'), 'module'), (('senzorul de nivel', 'ultrasun'), 'duct')],
    ('tank', 'unit'): [(('nivel', 'ultrasun', 'impuls', 'ecou'), 'transd'), (('temperatur',), 'ntc'), (('încălz', 'rezistenț'), 'heater'),
                       (('filtru', 'sorb'), 'filter'), (('calitat',), 'duct')],
    ('tank', 'pump'): [(('retur', 'golește', 'trage lichidul'), 'pump2'), (('pompa', 'pompă', 'membran'), 'pump1'), (('mufă', 'mufa', 'electric'), 'conn'),
                       (('conduct', 'presiun'), 'outlet')],
    ('tank', 'ext'): [(('bușon', 'gura', 'umplere'), 'cap'), (('rezervor',), 'shell')],
    ('tank', 'filler'): [(('bușon', 'aerisire'), 'cap'), (('clapet',), 'flap'), (('magnetic', 'gura'), 'head')],
    ('inj', 'sec'): [(('bobin', 'electrovalv', 'electromagnet'), 'coil'), (('arc',), 'spring'), (('acul', ' ac '), 'needle'), (('filtru',), 'filter'),
                     (('răcire',), 'coolant'), (('orifici', 'închide', 'etanș'), 'ball'), (('impuls', 'deschide'), 'arm')],
    ('inj', 'ext'): [(('răcire',), 'spig'), (('mufă', 'mufa', 'comand'), 'conn'), (('orifici', 'jet'), 'tip')],
    ('inj', 'sec_mnt'): [(('garnitur',), 'gasket'), (('clem', 'montaj', 'racord'), 'clamp'), (('jet', 'ceață', 'pulveriz'), 'spray')],
    ('inj', 'tip'): [(('orifici',), 'holes'), (('jet', 'ceață'), 'spray')],
    ('nox', 'ext'): [(('unitat', 'modul', 'calculator'), 'cu'), (('cablaj', 'mufa', 'mufă', 'jder'), 'conn'), (('vârf', 'ceramic'), 'otube')],
    ('nox', 'sec'): [(('ceramic', 'element'), 'elem'), (('tub', 'protecț'), 'otube')],
    ('nox', 'cell'): [(('prima cameră', 'oxigenul'), 'c_ch1'), (('a doua', 'desface'), 'c_ch2'), (('curent', 'semnal'), 'c_emeas'), (('încălz',), 'c_heat')],
}


def marks(part, shot, spoken):
    out = []
    for keys, nm in MARK.get((part, shot), []):
        if has(spoken, *keys) and nm not in out: out.append(nm)
    return out[:2]


P_ = lambda part, shot, mark=(), **k: dict(kind='plate', part=part, shot=shot, mark=list(mark), panel=None, chip=k.pop('chip', None), **k)
OVR = {                                   # hand-picked plates where the description alone gives a text card or the wrong place
    ('L', 13): P_('tank', 'filler', ['cap']),
    ('L', 19): P_('tank', 'pump', ['outlet']),
    ('L', 28): P_('ans', 'mix', ['mix']),
    ('L', 29): P_('ans', 'exh', ['mix', 'scr']),
    ('L', 42): P_('ans', 'sec', ['nox2']),
    ('L', 43): P_('ans', 'exh', ['t1']),
    ('L', 46): P_('mot', 'A_motor'),
    ('4', 0): dict(state='amber'),
    ('4', 3): dict(state='amber'),
    ('5', 3): dict(shot='mix', mark=['spray', 'mix'], chip=None),
    ('12', 0): P_('nox', 'probe'),
    ('15', 10): P_('nox', 'ext'),
    ('16', 10): P_('ans', 'sec', ['nox1', 'nox2']),
    ('17', 5): P_('tank', 'sec'),
}


def pick(film, i, row):
    spoken, img, scr = row[0], row[1], row[2]
    d = img.lower(); s = spoken.lower()
    sim = 'stare simulată' in d or 'simulat' in d
    sh = dict(kind='plate', part='ans', shot='sec')
    if d.startswith('ecranul de final'):
        sh.update(end=True, shot='ext')
    elif (film != 'L' and i == 1) or (film == 'L' and i == 0):
        sh.update(title=True, shot='ext')
    elif d.startswith('s:') or d.startswith('s ') or d.startswith('euro') or d.startswith('s,'):
        kind = 'dash' if has(d, 'bord', 'martor', 'mesaj', 'avertiz', 'numărătoare', 'contor', 'pornire') else \
               'tester' if has(d, 'tester', 'cod', 'eroare', 'adaptăr') else 'big'
        sh = dict(kind='panel', panel=kind, chip='DESEN SCHEMATIC' if kind == 'big' else None)
    elif d.startswith('m-d') or 'm-d:' in d:
        sh.update(part='mot', shot='D_cilindru')
    elif d.startswith('m-a') or 'm-a' in d[:6]:
        sh.update(part='mot', shot='A_motor')
    elif d.startswith('a-mix') or (d.startswith('prim-plan') and has(d, 'mixer', 'paletă', 'palete', 'picătur', 'cristal')):
        sh.update(shot='mix_dep' if has(d, 'depuner', 'cristal', 'picătur') or sim else 'mix')
    elif d.startswith('a-scr') or d.startswith('f-'):
        sh.update(shot='doc' if 'oxidare' in d else 'scr')
    elif d.startswith('a-inj') and 'a-scr' in d[:20]:
        sh.update(part='ans', shot='exh', mark=['spray', 'scr'])
    elif d.startswith('a-inj'):
        if has(d, 'cristal', 'depuner', 'uree uscată') or (sim and has(d, 'picur')): sh.update(part='ans', shot='mix_dep')
        elif has(d, 'secțiune'): sh.update(part='inj', shot='sec')
        elif has(d, 'jet', 'orifici', 'vârf', 'ceață', 'picur', 'pulveriz', 'vas'): sh.update(part='inj', shot='tip')
        elif has(d, 'montaj', 'garnitur', 'clem', 'racord'): sh.update(part='inj', shot='sec_mnt')
        elif has(d, 'secțiune', 'bobin', 'electrovalv', 'ac', 'arc', 'impuls', 'deschide'): sh.update(part='inj', shot='sec')
        elif has(d, 'răcire', 'cămașă', 'lichidul de răcire'): sh.update(part='inj', shot='sec')
        elif has(d, 'pe evacuare', 'loc', 'după catalizator', 'traseu'): sh.update(part='ans', shot='exh')
        else: sh.update(part='inj', shot='ext')
    elif d.startswith('a-pmp'):
        sh.update(part='tank', shot='pump')
    elif d.startswith('a-inc'):
        sh.update(part='tank', shot='unit') if not has(d, 'conduct') else sh.update(part='ans', shot='ext')
    elif d.startswith('a-nox'):
        if has(d, 'camer', 'ceramic', 'element', 'pompeaz', 'curent'): sh.update(part='nox', shot='cell')
        elif has(d, 'secțiune', 'interior', 'fisur', 'condens', 'apă'): sh.update(part='nox', shot='sec')
        elif has(d, 'doi', 'înainte', 'după', 'pe evacuare', 'poziț'): sh.update(part='ans', shot='exh')
        elif has(d, 'unitat', 'modul', 'cablaj', 'mufă', 'mufa'): sh.update(part='nox', shot='ext')
        else: sh.update(part='nox', shot='probe')
    elif d.startswith('a-rez'):
        if has(d, 'pomp', 'membran'): sh.update(part='tank', shot='pump')
        elif has(d, 'senzor', 'nivel', 'ultrasun', 'impuls', 'încălz', 'filtru', 'sorb', 'temperatur', 'calitat', 'modul', 'rezistenț'): sh.update(part='tank', shot='unit')
        elif has(d, 'umplere', 'bușon', 'gura', 'pâlnie', 'pistol'): sh.update(part='tank', shot='filler')
        elif has(d, 'exterior', 'sub podea', 'dedesubt'): sh.update(part='tank', shot='ext')
        else: sh.update(part='tank', shot='sec')
        if has(d, 'îngheț', 'gheaț', 'înghea', 'bloc'): sh.update(state='ice')
        elif has(d, 'motorin', 'ulei', 'contamin'): sh.update(state='amber')
        elif has(d, 'diluat', 'vechi', 'apă în rezervor'): sh.update(state='dirty')
    elif d.startswith('a-ans') or d.startswith('t-'):
        if has(d, 'exterior', 'sub mașin', 'podea'): sh.update(shot='ext')
        elif has(d, 'evacuare', 'injector', 'mixer', 'catalizator', 'senzor') and not has(d, 'rezervor', 'traseu', 'tot'): sh.update(shot='exh')
        else: sh.update(shot='sec')
    elif d.startswith('prim-plan'):
        if has(d, 'conduct', 'spiral'): sh.update(shot='ext')
        else: sh.update(shot='mix_dep' if has(d, 'cristal', 'picătur', 'depuner') else 'mix')
    if sh['kind'] == 'plate':
        if sh['part'] in ('ans',) and sh['shot'] == 'sec' and has(d, 'cristal', 'depuner') and sim: sh.update(shot='mix_dep')
        if sim or sh.get('state') or sh['shot'] == 'mix_dep': sh['chip'] = 'STARE SIMULATĂ'
        if not sh.get('end') and not sh.get('title') and 'mark' not in sh: sh['mark'] = marks(sh['part'], sh['shot'], spoken)
    sh.update(OVR.get((film, i), {}))
    return sh
