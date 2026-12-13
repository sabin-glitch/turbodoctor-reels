import json, datetime as dt
from posts import ORDER, P, text, yt_tags, TITLE
# best-time values (Metricool, week of 13.12), dayOfWeek 1=Mon..7=Sun -> hour ranking per network
BT = {
 'facebook': {7: [10,12,18,11,19,17,8,9,15,16,14,13,20], 1: [10,12,11,9,17,13,16,18,15,14,19,8], 2: [10,12,11,13,16,9,17,18,15,14,19,8], 3: [12,10,11,13,9,16,15,17,14,18,8,19],
              4: [10,12,11,18,9,17,13,16,15,14,19,8], 5: [10,12,11,13,9,15,16,17,18,14,8,19], 6: [10,11,12,9,13,18,14,16,17,15,8,19]},
 'tiktok':   {7: [10,12,18,19,16,20,17,9,11,15,14,13], 1: [18,10,12,16,17,19,15,11,13,20,14,9], 2: [10,18,12,17,19,16,15,20,11,13,14,9], 3: [10,18,12,16,17,19,11,15,13,14,20,9],
              4: [10,18,12,16,17,19,11,13,15,14,20,9], 5: [10,12,18,16,17,15,11,19,13,14,9,20], 6: [10,12,18,16,19,11,13,14,15,17,20,9]},
 'youtube':  {7: [16,17,18,15,10,19,14,13,8,11,12,9], 1: [16,15,14,10,17,13,12,18,11,9,8,19], 2: [16,17,15,14,10,13,18,12,11,9,8,19], 3: [16,15,14,10,17,13,18,12,9,11,8,19],
              4: [16,10,15,14,17,13,18,12,9,11,8,19], 5: [16,10,14,13,15,12,17,9,11,8,18,19], 6: [16,10,17,12,13,15,18,11,14,9,8,19]},
 'instagram':{7: [20,19,18,21,17,16,12,13,15,14,11,10], 1: [20,19,21,18,17,16,11,14,15,13,12,10], 2: [20,19,18,21,17,16,15,11,12,13,14,10], 3: [20,19,18,21,17,16,12,13,11,14,15,10],
              4: [20,19,18,21,17,16,14,12,15,13,11,10], 5: [20,21,19,18,17,16,13,14,15,12,11,10], 6: [20,19,18,21,17,16,15,13,12,14,11,10]},
}
occ = json.load(open('/home/claude/work/occupancy.json'))
start = dt.date.fromisoformat('2026-12-13'); now = dt.datetime(2026, 12, 13, 11, 15)   # earliest slot allowed today (posts get created in the next ~45 min)
plan = []
for i, n in enumerate(ORDER):
    d = start + dt.timedelta(days=i); taken = {(a, b) for a, b in occ.get(d.isoformat(), [])}
    slot = {}
    for net in ['facebook', 'tiktok', 'youtube', 'instagram']:
        for h in BT[net][d.isoweekday()]:
            t = dt.datetime(d.year, d.month, d.day, h)
            if t < now or (net, f"{h:02d}:00") in taken: continue
            slot[net] = h; break
    plan.append({'n': n, 'date': d.isoformat(), 'slot': slot})
json.dump(plan, open('/home/claude/work/plan.json', 'w'), indent=1)
for p in plan: print(p['date'], p['n'], TITLE[p['n']][:28].ljust(28), ' '.join(f"{k[:2]}{v:02d}" for k, v in p['slot'].items()))
