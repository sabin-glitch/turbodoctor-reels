# -*- coding: utf-8 -*-
# Rândurile unice de voce ale filmului lung (cheia 'L') și ale celor 17 episoade. Formula de început e ruptă în „Seria …” (o singură dată)
# + „Episodul X din șaptesprezece: nume.”; cifrele și abrevierile sunt scrise cum se rostesc.   python3 vo_prep.py  -> vo/lines.json
import json, re
import film_lung as F
from episoade import EP, SERIA
from statx import rows_full
NUM = ['', 'unu', 'doi', 'trei', 'patru', 'cinci', 'șase', 'șapte', 'opt', 'nouă', 'zece', 'unsprezece', 'doisprezece', 'treisprezece', 'paisprezece',
       'cincisprezece', 'șaisprezece', 'șaptesprezece']
REP = [('Euro 6, din 2014', 'Euro șase, din două mii paisprezece'), ('80 de miligrame', 'optzeci de miligrame'), ('Euro 5', 'Euro cinci'),
       ('32,5 la sută', 'treizeci și doi virgulă cinci la sută'), ('minus 11 grade', 'minus unsprezece grade'), ('între 1 și 3 litri', 'între unu și trei litri'),
       ('13 litri', 'treisprezece litri'), ('între 11 și 19', 'între unsprezece și nouăsprezece'), ('5 până la 6,5 bari', 'cinci până la șase virgulă cinci bari'),
       ('300 de grade', 'trei sute de grade'), ('170, 180 de', 'o sută șaptezeci, o sută optzeci de'), ('minus 15 grade', 'minus cincisprezece grade'),
       ('20 de minute', 'douăzeci de minute'), ('7 la sută', 'șapte la sută'), ('2.400 de kilometri', 'două mii patru sute de kilometri'),
       ('50 de kilometri', 'cincizeci de kilometri'), ('1.000 de kilometri', 'o mie de kilometri'), ('Peugeot 1.100', 'Peugeot o mie o sută'),
       ('51 de cauze', 'cincizeci și una de cauze'), ('3,5 până la 4 litri', 'trei virgulă cinci până la patru litri'), ('5 litri', 'cinci litri'),
       ('între 31,8 și 33,2', 'între treizeci și unu virgulă opt și treizeci și trei virgulă doi'), ('25 de grade', 'douăzeci și cinci de grade'),
       ('18 luni', 'optsprezece luni'), ('35 de grade, doar 6', 'treizeci și cinci de grade, doar șase'), ('între 5 și 6,5 bari', 'între cinci și șase virgulă cinci bari'),
       ('între 2014 și 2020', 'între două mii paisprezece și două mii douăzeci'), ('minus 5, minus 7', 'minus cinci, minus șapte'),
       ('din 2015', 'din două mii cincisprezece'), ('5 secunde', 'cinci secunde'), ('între 50 și 85 la sută', 'între cincizeci și optzeci și cinci la sută'),
       ('EGR-ul', 'e-ge-re-ul'), ('EGR', 'e-ge-re'), ('NOx', 'nox'), ('SCR', 'es-ce-re'), ('BMW', 'be-em-ve'), (' DS ', ' de-es ')]
def say(s):
    for a, b in REP: s = s.replace(a, b)
    return s.replace('„', '').replace('”', '')
INTRO = f"Seria „{SERIA}”."
uniq = []; shows = []; films = {}
def add(show, v, kind):
    if show not in shows:
        shows.append(show); uniq.append(dict(id=len(uniq), show=show, v=v, kind=kind))
    return shows.index(show)
films['L'] = [[add(r[0], say(r[0]), 'hook' if i == 0 else 'row')] for i, r in enumerate([r for c in F.CH for r in c[1]])]
for e in EP:
    ids = []
    for i, r in enumerate(rows_full(e)):
        s = r[0]
        if i == 1 and s.startswith('Seria'):
            a = add(INTRO, say(INTRO), 'intro')
            t = s[len(INTRO):].strip()
            b = add(t, say(t).replace(f"Episodul {e['n']} din 17", f"Episodul {NUM[e['n']]} din șaptesprezece"), 'ep')
            ids.append([a, b])
        else:
            ids.append([add(s, say(s), 'hook' if i == 0 else 'row')])
    films[str(e['n'])] = ids
for u in uniq:
    u['prompt'] = ('[serious] ' if u['kind'] == 'hook' else '[calm] ') + u['v']
    assert not re.search(r'\d|[A-Z]{2,}', u['v']), u['v']
json.dump(dict(lines=uniq, films=films), open('vo/lines.json', 'w'), ensure_ascii=False, indent=1)
print(len(uniq), 'rânduri unice,', sum(len(u['prompt']) for u in uniq), 'caractere cu etichete; cel mai lung', max(len(u['v']) for u in uniq))
