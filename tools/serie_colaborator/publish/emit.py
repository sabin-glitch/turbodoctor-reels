import json, sys
from posts import P, text, yt_tags
plan = json.load(open('plan.json')); urls = {}
for l in open('media_upload.log'):
    if l.startswith('#') and 'HTTP 200' in l: k = int(l.split()[0][1:]); urls[k] = l.split()[-1]
for i in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    p = plan[i - 1]; n = p['n']
    print(json.dumps({'i': i, 'n': n, 'date': p['date'], 'slot': p['slot'], 'url': urls[i], 'tt': P[n]['tt'], 'yt': P[n]['yt'], 'tags': yt_tags(n), 'text': text(n)}, ensure_ascii=False))
