#!/usr/bin/env python3
"""Ce clipuri noi de pe TikTok lipsesc de pe Facebook, Instagram și YouTube.

python3 -I compara.py profil.json                         -> ce zile trebuie aduse din planificatorul Metricool
python3 -I compara.py profil.json 2026-12-24=a.json ...   -> CLIP / STOP / EROARE / NIMIC NOU
Opțiuni: --ore 26 (cât de vechi pot fi clipurile), --limita AAAALLZZHHMMSS (UTC; ce e până atunci nu se atinge).
Primul fișier e profil.json sau, ca rezervă, răspunsul Metricool pentru TKPO02, TKPO03, TKPO05, TKPO06, TKPO22.
Fișierele pe zile sunt răspunsuri getScheduledPosts; aceeași zi poate apărea de mai multe ori.
"""
import datetime as D, json, re, sys
from zoneinfo import ZoneInfo

RO, RETELE = ZoneInfo("Europe/Bucharest"), ["facebook", "instagram", "youtube"]
BUN = {"PUBLISHED", "PENDING", "PUBLISHING"}
arg = sys.argv[1:]


def optiune(nume, implicit):
    if nume in arg:
        k = arg.index(nume); v = arg[k + 1]; del arg[k:k + 2]
        return v
    return implicit


def norm(s):
    s = re.sub(r"\W+", " ", (s or "").replace("@", "").lower()).strip()
    return s.removeprefix("ca ")[:90]


ore, limita = float(optiune("--ore", 26)), optiune("--limita", "20261223160629")
acum = D.datetime.now(RO)
sursa = json.load(open(arg[0]))
if "rows" in sursa:
    print("SURSA lista Metricool (reîmprospătată noaptea)")
    clipuri = [dict(id=re.findall(r"\d{15,}", u)[0], utc=d, secunde=int(float(s or 0)), tip=y, url=u.split("?")[0], descriere=t or "")
               for d, u, t, s, y in sursa["rows"]]
else:
    vechi = (acum - D.datetime.fromisoformat(sursa["actualizat"].replace("Z", "+00:00"))).total_seconds() / 60
    print(f"SURSA profil TikTok citit acum {vechi:.0f} min" + (" | VECHI: repornește workflow-ul tiktok-profil" if vechi > 100 else ""))
    clipuri = sursa["clipuri"]

noi = []
for c in sorted(clipuri, key=lambda c: c["utc"]):
    c["ora"] = D.datetime.strptime(c["utc"] + "+0000", "%Y%m%d%H%M%S%z").astimezone(RO)
    if c["tip"] == "VIDEO" and c["utc"] > limita and acum - c["ora"] < D.timedelta(hours=ore) and "#onthisday" not in c["descriere"].lower():
        c["text"] = c["descriere"] if norm(c["descriere"]) else "Turbo Doctor"
        noi.append(c)
if not noi:
    sys.exit(print("NIMIC NOU"))


def zile(c):
    pana = (acum + D.timedelta(hours=1)).date()
    return [str(c["ora"].date() + D.timedelta(k)) for k in range((pana - c["ora"].date()).days + 1)]


if len(arg) == 1:
    sys.exit(print("ADU DIN PLANIFICATOR:", *sorted({z for c in noi for z in zile(c)})))

perechi = [x.split("=", 1) for x in arg[1:]]
avute = {z for z, _ in perechi}
postari = [p for f in {f for _, f in perechi} for p in json.load(open(f))["data"]]
din_metricool = {str(v.get("id")) for p in postari for v in p["providers"] if v["network"] == "tiktok"}
gasit = 0
for c in noi:
    if c["id"] in din_metricool:
        continue  # pus prin Metricool: planificatorul îl duce și pe celelalte rețele
    lipsa_zile = [z for z in zile(c) if z not in avute]
    if lipsa_zile:
        gasit += 1; print("STOP", c["id"], "| lipsesc din planificator:", *lipsa_zile)
        continue
    t, st, e_metricool = norm(c["text"]), {}, False
    for p in postari:
        cand = D.datetime.fromisoformat(p["publicationDate"]["dateTime"]).replace(tzinfo=RO)
        eticheta = "tiktok-" + c["id"] in ((p.get("youtubeData") or {}).get("tags") or [])
        if not eticheta and not (norm(p["text"]) == t and (len(t) > 12 or cand >= c["ora"] - D.timedelta(hours=1))):
            continue
        for v in p["providers"]:
            st.setdefault(v["network"], []).append((v.get("status"), cand))
            e_metricool |= v["network"] == "tiktok" and abs(cand - c["ora"]) < D.timedelta(hours=6)
    if e_metricool:
        continue  # aceeași postare, încă fără ID TikTok în planificator
    esuate = [f"{r} {s} {w:%d.%m %H:%M}" for r in RETELE for s, w in st.get(r, []) if s not in BUN and acum - w < D.timedelta(minutes=130)]
    if esuate:
        gasit += 1; print("EROARE", c["id"], "|", *esuate, "|", c["text"][:80])
    lipsa = [r for r in RETELE if r not in st]
    if lipsa:
        gasit += 1
        print("CLIP", c["id"], "| publicat", f"{c['ora']:%d.%m %H:%M}", "|", c["secunde"], "s | lipsește pe", ",".join(lipsa), "|", c["url"], "|", c["text"])
if not gasit:
    print("NIMIC NOU")
