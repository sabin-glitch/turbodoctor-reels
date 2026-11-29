# vo_gens.py B "gen ids..."  -> records the generation ids of batch B in vo/packs.json and prints the sandbox inputs
import json, sys
p = json.load(open('vo/packs.json')); b = sys.argv[1]; g = sys.argv[2].split()
p['gens'][b] = g; json.dump(p, open('vo/packs.json', 'w'), indent=0)
print(json.dumps([dict(generation_id=x, filename=f's{k:02d}.mp3') for k, x in enumerate(g)], separators=(',', ':')))
