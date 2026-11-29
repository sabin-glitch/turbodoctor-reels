# -*- coding: utf-8 -*-
"""Tabelele pentru document. python3 gen.py json A B -> șir JSON cu tabelele episoadelor A..B (de lipit în document);
python3 gen.py lista -> tabelul episoadelor; python3 gen.py N -> tabelul episodului N."""
import sys, json
from episoade import EP
from statx import rows_full


def dur_s(e):
    c = sum(len(x[0]) for x in rows_full(e))
    return round((c / 13.6 + 6) / 5) * 5


def dur(e):
    s = dur_s(e)
    return f"{s // 60}:{s % 60:02d}"


def md_ep(e):
    r = rows_full(e)[:-2]                     # fără cele două rânduri de final, aceleași în toate episoadele
    h = f"### Episodul final · {e['titlu']}" if e.get('final') else f"### {e['n']} · {e['titlu']}"
    lead = f"Cauzele {e['cauze']}. {len(r) + 2} rânduri cu finalul, circa {dur(e)}."
    if e['cauze'] == 'toate':
        lead = f"Toate cauzele. {len(r) + 2} rânduri cu finalul, circa {dur(e)}."
    out = [h, '', lead, '', '| # | Text rostit | Imagine | Pe ecran | Sursa |', '| --- | --- | --- | --- | --- |']
    for k, (v, i, s, src) in enumerate(r, 1):
        out.append('| ' + ' | '.join(c.replace('|', '/') for c in (str(k), v, i, s, src)) + ' |')
    return '\n'.join(out)


def md_lista():
    out = ['| Ep. | Titlul filmului | Numele din formulă | Cauzele | Durată |', '| --- | --- | --- | --- | --- |']
    for e in EP:
        n = 'final' if e.get('final') else str(e['n'])
        out.append(f"| {n} | {e['titlu']} | {e['nume']} | {e['cauze']} | {dur(e)} |")
    tot = sum(dur_s(e) for e in EP)
    out.append(f"| | **Total** | | | **{tot // 60} min** |")
    return '\n'.join(out)


if __name__ == '__main__':
    if sys.argv[1] == 'json':
        a, b = int(sys.argv[2]), int(sys.argv[3])
        print(json.dumps('\n\n'.join(md_ep(EP[k - 1]) for k in range(a, b + 1)), ensure_ascii=False))
    elif sys.argv[1] == 'lista':
        print(md_lista())
    else:
        print(md_ep(EP[int(sys.argv[1]) - 1]))
