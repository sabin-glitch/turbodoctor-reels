# -*- coding: utf-8 -*-
"""Coada pentru filmul 4K: randeaza fiecare segment cand plansele de care are nevoie sunt gata in plates4k."""
import re, os, time, subprocess
H = '/home/claude/vf'; P4 = H + '/plates4k'; OUT = H + '/seg4'; os.makedirs(OUT, exist_ok=True)
f = open(H + '/film2.py').read(); parts = re.split(r'(?m)^@shot\(', f)[1:]
NEED = {}
RULES = [('front(', ('fv', 'fw')), ('wgp(', ('ww', 'wgf')), ('mech(', ('mq',)), ('mq_inset(', ('mq',)), ('can(', ('cp', 'cv', 'cs')), ('act_tiles(', ('cp', 'cv')), ('aep(', ('e',)),
         ("fam(", ('fv', 'fw', 'ww', 'wgf', 'mq', 'cp', 'cv', 'cs', 'e'))]
for p in parts:
    n = int(p.split(',')[0]); body = p.split('\n# ---')[0]; s = set()
    for k, v in RULES:
        if k in body: s |= set(v)
    NEED[n] = s
CNT = dict(fv=29, fw=19, ww=19, wgf=21, mq=29, cp=19, cv=19, cs=19, e=31)
def ready(k): return len([x for x in os.listdir(P4) if x.startswith(k + '_') and x.endswith('.png')]) >= CNT[k] and not any(x.startswith(k + '_') and x.endswith('.png') and time.time() - os.path.getmtime(os.path.join(P4, x)) < 5 for x in os.listdir(P4))
SEGS = [(1, 3), (4, 8), (9, 12), (13, 15), (16, 19), (20, 23), (24, 28), (29, 32), (33, 37), (38, 42), (43, 47), (48, 52), (53, 56), (57, 60), (61, 65), (66, 70), (71, 74), (75, 77), (78, 82)]
if __name__ == '__main__':
    env = dict(os.environ, SCALE='2', PLATES=P4, VO='rows3', CRF=os.environ.get('CRF', '21'), PRESET=os.environ.get('PRESET', 'fast'))
    log = open(H + '/out/q4.log', 'a')
    while True:
        todo = [(a, b) for a, b in SEGS if not os.path.exists('%s/s%02d.mp4' % (OUT, a))]
        if not todo: break
        did = False
        for a, b in todo:
            need = set().union(*[NEED[r] for r in range(max(1, a - 1), b + 1)])
            if all(ready(k) for k in need):
                t0 = time.time(); tmp = '%s/s%02d.new.mp4' % (OUT, a)
                r = subprocess.run(['python3', H + '/film2.py', 'seg', str(a), str(b), tmp], env=env, cwd=H, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                tail = [l for l in r.stdout.splitlines() if 'Fontconfig' not in l][-3:]
                if r.returncode == 0 and os.path.exists(tmp): os.rename(tmp, '%s/s%02d.mp4' % (OUT, a))
                log.write('%s seg %d-%d rc=%d %.0fs %s\n' % (time.strftime('%H:%M:%S'), a, b, r.returncode, time.time() - t0, ' | '.join(tail))); log.flush(); did = True; break
        if not did: time.sleep(20)
    log.write('GATA %s\n' % time.strftime('%H:%M:%S')); log.close()
