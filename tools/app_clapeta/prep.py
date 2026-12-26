import json,re,glob,subprocess
from concurrent.futures import ThreadPoolExecutor
T="""Mașina merge, în bord nu este aprins niciun martor, dar la diagnoză apare o eroare pe clapeta de evacuare.
Este o piesă despre care puțini șoferi au auzit.
Hai să vedem ce face, de ce nu vă anunță bordul și de ce nu este bine să o lăsați așa.
Clapeta de evacuare este un disc metalic montat în țeava de evacuare, după filtrul de particule.
Un mic motor electric, comandat de calculatorul motorului, o rotește.
Când este deschisă, gazele ies liber. Când se închide parțial, gazele sunt frânate.
Nu are nicio legătură cu zgomotul mașinii. Rolul ei ține de poluare.
Motoarele diesel moderne trimit o parte din gazele de evacuare înapoi în admisie.
Aceste gaze nu mai ard, așa că temperează arderea și scad oxizii de azot, cei mai nocivi poluanți ai unui diesel.
La acest motor, gazele sunt luate de după filtrul de particule, deci curate, fără funingine.
Numai că ele nu se întorc singure.
Clapeta se închide puțin, creează o ușoară presiune în țeavă și le împinge pe conducta spre admisie.
Calculatorul îi schimbă poziția tot timpul, după cât de mult gaz are nevoie.
Calculatorul compară permanent poziția pe care o cere cu poziția reală a clapetei.
Când cele două nu se potrivesc, memorează o eroare.
Martorul din bord se aprinde abia după ce defectul se repetă și se confirmă.
De aceea diagnoza vede problema înaintea bordului. Eroarea este un avertisment primit din timp.
Dacă se blochează pe deschis, mașina pare că merge normal.
Gazele nu mai sunt însă împinse spre admisie, arderea devine mai fierbinte și oxizii de azot cresc.
Calculatorul constată că recircularea nu mai funcționează.
În timp aprinde martorul de motor, poate limita puterea, iar mașina poate avea probleme la inspecția tehnică.
Dacă se blochează pe închis, este mai grav. Motorul nu mai poate evacua gazele.
Presiunea și temperatura cresc pe toată evacuarea. Mașina trage greu și consumă mai mult.
Filtrul de particule se încarcă mai repede și se regenerează prost.
Iar turbina lucrează împotriva unei presiuni pentru care nu a fost construită, ceea ce o uzează.
Clapeta lucrează în gaze fierbinți, cu funingine și condens.
În timp, axul ei se înțepenește sau motorul electric cedează.
Clapeta și motorul ei formează o singură piesă, de aceea soluția este înlocuirea.
O clapetă blocată nu se repară singură și nu rămâne fără urmări, fie că a rămas deschisă, fie închisă.
Dacă se schimbă cât timp este doar o eroare în diagnoză, protejați filtrul de particule, turbina și motorul.""".split("\n")
new={3,7,13,17,21,25}   # început de scenă: pauză mai mare
json.dump([dict(text=t,gap=0.7 if i in new else 0.4,tags="[calm] [matter of fact]") for i,t in enumerate(T)],open("vo_script.json","w"),ensure_ascii=False,indent=1)
# verifică fidelitatea cu scenariul
sc=open(glob.glob("/mnt/project-files/videoclipuri/scenarii/36dac8f8*")[0]).read()
voce=" ".join(re.findall(r"VOCE: „(.*?)”",sc,re.S)); print("identic cu scenariul:",re.sub(r"\s+"," ",voce).strip()==" ".join(T))
if 1:
    order=re.findall(r"^S (\S+) (\S+)$",open("/tmp/sess.txt").read(),re.M)
    url={}
    for f in glob.glob("/tmp/claude-tool-results/*/*.txt"):
        for u in re.findall(r'"download_url":"(https://elevenlabsusercontent[^"]+)"',open(f).read()):
            url[u.split("/content_generation/")[1].split("/")[0]]=u
    jobs=[(url[s],f"lines/clap_L{i:02d}{k}.mp3") for i,(a,b) in enumerate(order) for s,k in ((a,"a"),(b,"b"))]
    def g(j): return subprocess.run(["curl","-sSf","-o",j[1],j[0]]).returncode
    with ThreadPoolExecutor(6) as ex: print(len(jobs),"descărcate, erori:",sum(map(bool,ex.map(g,jobs))))
