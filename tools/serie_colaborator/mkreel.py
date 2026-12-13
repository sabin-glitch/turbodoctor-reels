"""Build a collaborator-clip reel from a short spec: python3 mkreel.py <NN> [--only-js]
spec/c<NN>.txt = curated sentences (one per window of out/wins.json); spec/c<NN>.js = JS body returning {tag, hook, stages, items, tags, fx, PT}."""
import json, sys, subprocess, os
N = sys.argv[1]; W = "/home/claude/work"; R = f"/home/claude/reels/c{N}"; REPO = "/home/claude/turbodoctor-reels"
os.chdir(R)
cur = [l.strip() for l in open(f"{W}/spec/c{N}.txt") if l.strip()]; wins = json.load(open("out/wins.json"))
assert len(cur) == len(wins), (len(cur), len(wins))
if "--only-js" not in sys.argv:
    json.dump(cur, open("out/curated.json", "w"), ensure_ascii=False)
    for c in (["python3", "build_timeline.py"], ["python3", f"{REPO}/tools/words/snap_words.py", R], ["python3", "retime.py"], ["python3", "extract_frames.py"]):
        r = subprocess.run(c, capture_output=True, text=True)
        if r.returncode: print(c, r.stdout[-800:], r.stderr[-1500:]); sys.exit(1)
tl = json.load(open("out/timeline.json")); cfg = json.load(open(f"{W}/cfg/v{N}.json")); words = tl["words"]; SEND = tl["story_end"]
# deleak.py rebuilt the frames under each light leak (12.12.2026: no more stop-cadre); the real cut inside a leak is the one it found
DJ = f"{W}/clean3/v{N}_noaudio.mp4.json" if os.path.exists(f"{W}/clean3/v{N}_noaudio.mp4.json") else f"{W}/clean2/v{N}_noaudio.mp4.json"; KIN = json.load(open(DJ))["cuts_in_leaks"] if os.path.exists(DJ) else None
cuts = []
for c in cfg["cuts"]:
    lk = [i for i, l in enumerate(cfg["leaks"]) if l[0] <= c <= l[1] + 1]
    if lk:
        a, b, cc = cfg["leaks"][lk[0]]
        if KIN is not None:
            c = KIN[lk[0]]
            if c is None: continue
        else:
            ins = [x for x in cfg["cuts"] if a <= x <= b + 1]; c = ins[len(ins) // 2] if len(ins) > 1 else ins[0]
    if c < cfg["end"] - 3 and c / 25 not in cuts: cuts.append(c / 25)
cuts = sorted(set(cuts))
hide = []   # last word of the previous sentence must not blink one frame on the new shot
for c in cuts:
    nx = [w for w in words if w["os"] >= c - .02]; pv = [w for w in words if w["os"] < c - .02]
    if nx and pv and nx[0]["os"] - c > .07 and pv[-1]["oe"] <= c + .06: hide.append([round(c, 2), round(min(nx[0]["os"] - .03, c + .12), 2)])
leaks = [[round(a / 25, 2), round((b + 1) / 25, 2)] for a, b, c in cfg["leaks"]]
pre = open(f"{W}/prelude.js").read().replace("__CUTS__", json.dumps([round(c, 2) for c in cuts])).replace("__HIDE__", json.dumps(hide)).replace("__LEAKS__", json.dumps(leaks))
body = open(f"{W}/spec/c{N}.js").read()
open("reel.js", "w").write(f"// v2 – clip {N} din seria colaboratorului (rețeta pilotului aprobat pe 12.12.2026), generat de mkreel.py din spec/c{N}.js\n" + pre.replace("__BODY__", body))
r = subprocess.run(["node", "-e", "const fs=require('fs');new Function(fs.readFileSync('reel.js','utf8'))"], capture_output=True, text=True)
print("c" + N, "cuts", [round(c, 2) for c in cuts], "leaks", leaks, "story_end", SEND, "JS", "ok" if r.returncode == 0 else r.stderr[-600:])
for i, w in enumerate(wins): print(f"  [{i}] {w[0]:5.2f}-{w[1]:5.2f}  " + " ".join(f"{x['text']}@{x['os']:.2f}" for x in words if x["win"] == i))
