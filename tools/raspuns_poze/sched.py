"""Write <reel>/vo_script.json from lines.json (next to this file).  sched.py <reel> pass1|final [orig.json]
pass1: lines far apart (only to measure the picked takes); final: lines one after another from T0 with their gaps, using out/vo_picks.json durations."""
import json, sys, os
R, mode = sys.argv[1], sys.argv[2]
L = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines.json'))); T0 = 27.1
S = {"f0": 168, "end_card": 6.0, "lines": []}
if mode == 'pass1':
    S["tip"] = 400.0; t = 40.0
    for l in L:
        S["lines"].append(dict(n=l["n"], t=round(t, 2), text=l["text"])); t += 12.0
else:
    P = {p["n"]: p for p in json.load(open(f"{R}/out/vo_picks.json"))} if os.path.exists(f"{R}/out/vo_picks.json") else json.load(open(os.environ.get('TD_WORK', '/home/claude/work') + '/build/picks.json'))
    if isinstance(P, list): P = {p["n"]: p for p in P}
    P = {int(k): v for k, v in P.items()}
    t = T0
    for l in L:
        t += l["gap"]; S["lines"].append(dict(n=l["n"], t=round(t, 3), text=l["text"])); t += P[l["n"]]["dur"]
    S["tip"] = 0.0; print("VO ends", round(t, 2))
    if len(sys.argv) > 3: S["orig"] = json.load(open(sys.argv[3]))
json.dump(S, open(f"{R}/vo_script.json", "w"), ensure_ascii=False, indent=1)
