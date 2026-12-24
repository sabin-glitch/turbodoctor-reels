#!/usr/bin/env python3
"""Ultimele clipuri de pe profilul TikTok @turbodoctoroficial -> profil.json.

Rulează pe GitHub Actions (.github/workflows/tiktok-profil.yml). Sursa principală e yt-dlp, direct din TikTok;
dacă nu răspunde, tikwm.com, la fel ca în sources/fetch.sh. Dacă pică amândouă, iese cu eroare și profil.json
rămâne cel vechi (câmpul `actualizat` arată cât de vechi e).
"""
import json, subprocess, sys, time, urllib.request

USER, N = "turbodoctoroficial", 30


def clip(vid, descriere, secunde, ts=None, foto=False):
    vid = str(vid)
    ts = int(ts or int(vid) >> 32)  # primii 32 de biți din ID sunt ora publicării
    return {"id": vid, "utc": time.strftime("%Y%m%d%H%M%S", time.gmtime(ts)), "secunde": int(float(secunde or 0)),
            "tip": "FOTO" if foto else "VIDEO", "url": f"https://www.tiktok.com/@{USER}/video/{vid}",
            "descriere": (descriere or "").strip()}


def din_ytdlp():
    p = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(N), "-J", f"https://www.tiktok.com/@{USER}"],
                       capture_output=True, text=True, timeout=240)
    if p.returncode:
        raise RuntimeError(p.stderr.strip()[-400:])
    e = [x for x in json.loads(p.stdout).get("entries") or [] if x and str(x.get("id", "")).isdigit()]
    return [clip(x["id"], x.get("description") or x.get("title"), x.get("duration"), x.get("timestamp"),
                 "/photo/" in str(x.get("url")) or x.get("duration") == 0) for x in e]


def din_tikwm():
    r = urllib.request.Request(f"https://www.tikwm.com/api/user/posts?unique_id={USER}&count={N}&cursor=0",
                               headers={"User-Agent": "Mozilla/5.0"})
    v = (json.load(urllib.request.urlopen(r, timeout=60)).get("data") or {}).get("videos") or []
    return [clip(x["video_id"], x.get("title"), x.get("duration"), x.get("create_time"), bool(x.get("images"))) for x in v]


def main(out):
    for nume, f in (("yt-dlp", din_ytdlp), ("tikwm", din_tikwm)):
        try:
            c = f()
        except Exception as e:  # noqa: BLE001 - trecem la sursa următoare
            print(f"{nume} a eșuat: {e}")
            continue
        if c:
            break
        print(f"{nume}: listă goală")
    else:
        sys.exit("nu am putut citi profilul TikTok")
    c.sort(key=lambda x: x["utc"], reverse=True)
    json.dump({"actualizat": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sursa": nume, "clipuri": c},
              open(out, "w"), ensure_ascii=False, indent=1)
    print(f"{nume}: {len(c)} clipuri, cel mai nou {c[0]['id']} ({c[0]['utc']} UTC)")


if __name__ == "__main__":
    main(sys.argv[1])
