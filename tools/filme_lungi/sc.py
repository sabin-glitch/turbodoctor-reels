# -*- coding: utf-8 -*-
"""Citeste scriptul unui film lung din scripturi/fNN.md (fila exportata din documentul Claude cu cele 10 scripturi).
Randurile tabelelor: # | Text rostit | Imagine | Pe ecran | Sursa. Capitolele sunt titlurile '## N · titlu'."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))


def load(n):
    t = open(os.path.join(HERE, 'scripturi', 'f%02d.md' % n), encoding='utf-8').read()
    meta = {}; caps = []; rows = []
    for l in t.split('\n'):
        m = re.match(r'# (.+)', l)
        if m and 'h1' not in meta: meta['h1'] = m.group(1); continue
        m = re.match(r'- \*\*(.+?):\*\* (.+)', l)
        if m: meta[m.group(1)] = m.group(2); continue
        m = re.match(r'## (\d+) · (.+)', l)
        if m: caps.append(dict(n=int(m.group(1)), titlu=m.group(2).strip())); continue
        m = re.match(r'\| (\d+) \| (.+) \|$', l)
        if m:
            p = [x.strip().replace('\\[', '[').replace('\\]', ']') for x in re.split(r'(?<!\\)\|', m.group(2))]
            rows.append(dict(i=int(m.group(1)), ch=len(caps) - 1, say=p[0], img=p[1], scr=p[2], src=p[3] if len(p) > 3 else ''))
    return meta, caps, rows


if __name__ == '__main__':
    import sys
    meta, caps, rows = load(int(sys.argv[1]))
    print(meta.get('Titlu YouTube')); print(len(caps), 'capitole,', len(rows), 'randuri,', sum(len(r['say']) for r in rows), 'caractere')
    for r in rows: print(r['i'], caps[r['ch']]['n'], '|', r['scr'], '|', r['img'])
