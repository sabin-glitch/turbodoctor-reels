# -*- coding: utf-8 -*-
"""Filmul lung „Sistemul AdBlue: cum funcționează” (25.11.2026): textul frază cu frază.
CH = capitolele: (titlu, rânduri); rând = (text rostit, imagine, pe ecran, sursa). Un cadru pe frază, ca la filmul de training DPF.
Numerele sunt scrise cu cifre; la voce se scriu cum se rostesc (ca în sursa/dpf-training/script.py: SAY / TXT)."""
TITLU = "Sistemul AdBlue: cum funcționează"
CH = [
 ("Ce face sistemul", [
  ("Pe dieselurile moderne, lângă rezervorul de motorină mai este unul: cel de AdBlue. Hai să vedem ce face, piesă cu piesă.", "A-ans: camera pleacă de la gura de umplere și merge până la țeava de evacuare.", "SISTEMUL ADBLUE", "VW1"),
  ("Motorul diesel arde cu aer în exces și la temperaturi mari. Așa se formează oxizii de azot.", "M-D: camera de ardere, apar moleculele de NOx.", "OXIZII DE AZOT · NOx", "VW6"),
  ("Euro 6, din 2014, le-a coborât limita la 80 de miligrame pe kilometru, cu peste jumătate față de Euro 5.", "S: plăcuța normei, cifrele scad.", "EURO 6 · 80 mg/km", "VW1"),
  ("Motorul singur nu mai ajunge. Oxizii de azot trebuie curățați pe evacuare.", "M-A, apoi camera coboară pe evacuare.", "CURĂȚAȚI PE EVACUARE", "VW1, BM2"),
  ("Asta face sistemul SCR, reducerea catalitică selectivă. Iar AdBlue-ul este lichidul de care are nevoie.", "A-ans cu eticheta SCR.", "SCR", "VW1"),
  ("Pe scurt: AdBlue-ul e pulverizat în gazele fierbinți și devine amoniac. Într-un catalizator, amoniacul transformă oxizii de azot în azot și apă.", "A-ans: tot traseul animat, de la rezervor la țeavă.", "NOx → AZOT + APĂ", "VW1, VW2"),
 ]),
 ("AdBlue-ul", [
  ("AdBlue-ul este o soluție de uree în apă demineralizată: 32,5 la sută uree, restul apă.", "A-rez: lichidul, moleculele de uree și de apă.", "32,5 % UREE", "BM1"),
  ("La această concentrație îngheață cel mai târziu: la minus 11 grade. Mai multă sau mai puțină uree ridică punctul de îngheț.", "S: curba punctului de îngheț, minimul la 32,5 %.", "ÎNGHEAȚĂ LA −11 °C", "VW1"),
  ("Nu este toxic și nu arde. Dar la căldură se descompune, iar lichidul vechi miroase a amoniac.", "S: bidonul la soare; moleculele se desfac.", "SE STRICĂ LA CĂLDURĂ", "VW2, BM1, VW1"),
  ("Scurs, se usucă și lasă cristale albe. Și pătrunde ușor în spații înguste, de aceea e ferit de mufe și de piesele electrice.", "Prim-plan: picătura se usucă și rămâne cristalul.", "CRISTALE ALBE", "VW1, VW2"),
  ("Corodează cuprul, zincul și aluminiul. De aceea, tot ce atinge e din inox sau din plastic.", "S: trei metale tăiate; inoxul și plasticul bifate.", "INOX · PLASTIC", "BM1, BM2"),
  ("Consumul depinde de motor și de drum: în general între 1 și 3 litri la o mie de kilometri.", "A-rez: nivelul scade; contorul.", "1–3 l / 1.000 KM", "TU1, VA1"),
 ]),
 ("Rezervorul", [
  ("Rezervorul e din plastic, separat de cel de motorină. La un Passat are cam 13 litri, iar după model, între 11 și 19.", "A-rez sub podea, din exterior.", "11–19 LITRI", "VW1, VA1"),
  ("Gura de umplere poate fi lângă cea de motorină, în portbagaj sau sub capotă. Bușonul are o aerisire calibrată.", "S: trei poziții ale gurii de umplere; A-rez: bușonul.", "GURA DE UMPLERE", "TD1, BM1"),
  ("Unele mașini au două rezervoare: unul activ, încălzit, și unul de rezervă, din care lichidul e mutat cu o pompă.", "S: cele două rezervoare și pompa de transfer.", "ACTIV · DE REZERVĂ", "BM1, BM2"),
  ("În rezervor stă modulul de alimentare: sorbul cu filtru, pompa, încălzirea și senzorii.", "A-rez în secțiune: piesele modulului se aprind pe rând.", "MODULUL", "VW1, BO1"),
  ("Senzorul de nivel trimite în sus un impuls de ultrasunete și cronometrează ecoul de la suprafața lichidului. Are nevoie de aer deasupra.", "A-rez: impulsul urcă și se întoarce.", "NIVELUL · ULTRASUNETE", "VW1, BM2"),
  ("Lângă el stă senzorul de temperatură. La unele mașini, și un senzor de calitate, care măsoară cât de repede trece sunetul prin lichid.", "A-rez: cei doi senzori.", "TEMPERATURĂ · CALITATE", "VW1, BM2"),
 ]),
 ("Pompa și conducta", [
  ("Pompa are o membrană. Trage lichidul prin filtru și îl împinge spre injector.", "A-pmp în secțiune: membrana lucrează.", "POMPA CU MEMBRANĂ", "VW1, VW2, HE2"),
  ("Pe conductă ține cam 5 până la 6,5 bari, după sistem.", "S: manometrul.", "5–6,5 bar", "VW2, VW1, BM1"),
  ("Unele sisteme au senzor de presiune. Altele nu: calculatorul deduce presiunea din curentul pompei, din cât îi ia membranei să pornească și să se oprească.", "A-pmp; S: curba curentului.", "PRESIUNEA DIN CURENT", "VW2, VW1, BM1"),
  ("Tot așa observă și defectele: o conductă care pierde, o pompă blocată, un injector înfundat.", "A-ans: trei locuri marcate pe traseu.", "DEFECTELE VĂZUTE", "VW1"),
  ("Conducta spre injector e încălzită de un fir de inox înfășurat pe ea.", "Prim-plan pe conductă: firul în spirală.", "CONDUCTĂ ÎNCĂLZITĂ", "VW2"),
 ]),
 ("Injectorul și mixerul", [
  ("Injectorul stă pe evacuare, după catalizatorul de oxidare și înaintea catalizatorului SCR.", "A-ans: injectorul pe țeavă, între cele două catalizatoare.", "INJECTORUL", "VW1, BM1"),
  ("Este o electrovalvă, asemănătoare unui injector de benzină. Calculatorul îl deschide în impulsuri scurte și așa hotărăște doza.", "A-inj în secțiune: bobina, acul, orificiile; jeturi scurte.", "IMPULSURI", "BM1, VW1"),
  ("Stă într-un loc foarte fierbinte, de aceea are o cămașă de răcire prin care trece lichidul de răcire al motorului.", "A-inj: cămașa de răcire, lichidul circulă.", "RĂCIT CU LICHID", "VW1, BM1"),
  ("Imediat după el vine mixerul: palete care sparg picăturile și învârt gazele, ca AdBlue-ul să se împrăștie pe toată secțiunea țevii.", "A-mix: jetul intră în vârtej.", "MIXERUL", "VW1, BM1"),
 ]),
 ("Ce se întâmplă cu AdBlue-ul", [
  ("În gazele fierbinți, din picături se evaporă întâi apa.", "Prim-plan pe o picătură: apa pleacă.", "1 · APA SE EVAPORĂ", "VW2"),
  ("Ureea rămasă se descompune cu căldură: dă amoniac și acid izocianic. Asta e termoliza.", "Moleculele: ureea se rupe în două.", "2 · TERMOLIZA", "VW2, BM1"),
  ("Acidul izocianic reacționează cu apa și dă încă o moleculă de amoniac, plus dioxid de carbon. Asta e hidroliza.", "Moleculele: a doua reacție.", "3 · HIDROLIZA", "BM1"),
  ("Din fiecare moleculă de uree ies două de amoniac.", "S: 1 → 2.", "1 UREE → 2 AMONIAC", "VW2"),
  ("În catalizatorul SCR, amoniacul se prinde de stratul activ. La Volkswagen, stratul cu cupru e pus chiar pe filtrul de particule.", "A-scr: canalele cu stratul colorat; F-sec cu stratul SCR.", "STRAT CU CUPRU", "VW1, VW2"),
  ("Acolo amoniacul reacționează cu oxizii de azot. Rezultă azot și vapori de apă.", "A-scr macro: moleculele reacționează.", "AZOT + APĂ", "BM1, VW1"),
  ("Cea mai rapidă reacție folosește în părți egale monoxid și dioxid de azot. Dioxidul îl face catalizatorul de oxidare din față.", "F-sec: catalizatorul de oxidare; săgeți spre A-scr.", "NO + NO2", "BM1, NO1"),
  ("Amoniacul pe care nu-l folosește pe loc, catalizatorul îl ține de rezervă în stratul lui.", "A-scr: stratul se umple.", "AMONIAC DE REZERVĂ", "VW2, BM1"),
  ("La Passat, ce scapă totuși e prins de un catalizator de reținere, la capătul sistemului.", "A-ans: al doilea catalizator, mic.", "CATALIZATORUL DE REȚINERE", "VW1"),
  ("Prea puțin AdBlue lasă oxizii de azot să treacă. Prea mult lasă amoniac să scape pe țeavă.", "S: balanța între cele două.", "PREA PUȚIN · PREA MULT", "BM1"),
 ]),
 ("Dozarea și senzorii NOx", [
  ("Cât AdBlue trebuie? Calculatorul pornește de la un model: cât oxid de azot face motorul, după aer, EGR, motorină, temperaturi și presiuni.", "S: intrările modelului spre calculator.", "MODELUL", "VW1"),
  ("Și ascultă de senzorii de oxizi de azot. De obicei sunt doi: unul înainte de catalizator, unul după.", "A-ans: cei doi senzori.", "DOI SENZORI NOx", "HE1, BM1"),
  ("Senzorul NOx are în vârf o ceramică încălzită la peste 300 de grade, cu două camere mici.", "A-nox în secțiune.", "PESTE 300 °C", "BM1, HE1"),
  ("În prima cameră scoate oxigenul liber. În a doua desface oxizii de azot, iar curentul de acolo devine semnalul.", "A-nox: cele două camere animate.", "DOUĂ CAMERE", "HE1, BM2"),
  ("Ceramica fierbinte nu suportă apa. De aceea senzorul pornește abia după ce țeava s-a uscat. Până atunci, calculatorul merge pe model.", "A-nox: picături de condens; senzorul stins, apoi aprins.", "AȘTEAPTĂ SĂ SE USUCE", "BM1, PT1"),
  ("Senzorul din spate are o slăbiciune: nu deosebește oxizii de azot de amoniac. De aceea calculatorul caută doza la care semnalul lui e cel mai mic.", "S: curba semnalului, minimul marcat.", "CEL MAI MIC SEMNAL", "BM1, BM2"),
  ("Injecția pornește doar când gazele sunt destul de calde: pe la 170, 180 de grade. La pornirea la rece, sistemul așteaptă.", "S: termometrul gazelor, pragul.", "170–180 °C", "BM1, VW2"),
 ]),
 ("Cum se verifică singur", [
  ("Legea cere ca mașina să-și păzească singură sistemul: nivelul, calitatea lichidului, consumul și dozarea.", "S: patru casete.", "SE PĂZEȘTE SINGUR", "EU1"),
  ("Dacă AdBlue-ul consumat diferă cu mai mult de jumătate de cel cerut, sau dozarea se întrerupe, apare avertizarea.", "S: două bare, una la jumătate.", "CONSUMUL", "EU1"),
  ("Volkswagen face din când în când o probă la frâna de motor: închide clapeta de evacuare, întoarce gazele prin EGR și compară oxizii de azot măsurați cu cei calculați.", "S: traseul gazelor în probă.", "PROBA DE EFICIENȚĂ", "VW1"),
  ("Tot așa judecă și calitatea: dacă oxizii de azot scad greu după injecție, în rezervor poate fi apă.", "S: două curbe, una coboară încet.", "CALITATEA", "VW1"),
 ]),
 ("Iarna", [
  ("Pentru frig, sistemul are încălziri: în rezervor, pe pompă și pe conductă.", "A-inc: cele trei zone se aprind.", "TREI ÎNCĂLZIRI", "VW1, VW2"),
  ("Norma cere ca, la minus 15 grade, lichidul să fie gata de injectat în cel mult 20 de minute de la pornire.", "A-rez: gheața se topește în jurul rezistenței; cronometrul.", "20 MIN LA −15 °C", "EU1"),
  ("Înghețul nu strică AdBlue-ul: după dezgheț e la fel de bun. Dar gheața se dilată, cu până la 7 la sută.", "A-rez: gheața apasă pe pereți.", "SE DILATĂ CU 7 %", "BM1, IS1"),
  ("De aceea, după ce oprești motorul, pompa trage lichidul din conductă și din injector înapoi în rezervor. Durează de la câteva secunde la un minut.", "A-ans: săgeți înapoi pe conductă.", "GOLIREA LA OPRIRE", "VW1, VW2"),
 ]),
 ("Avertizările", [
  ("Când nivelul scade, prima avertizare vine cu cel puțin 2.400 de kilometri înainte de golire.", "S: bordul.", "2.400 KM", "EU1, VW1"),
  ("Apoi avertizările se îndesesc. La zero kilometri, motorul oprit nu mai pornește. Așa cere omologarea; nu e o pană.", "S: bordul, mesajul roșu.", "0 KM", "VW1, EU1, TD1"),
  ("Pentru repornire trebuie pusă o cantitate minimă, scrisă în manual: de obicei câțiva litri, nu unul.", "A-rez: nivelul urcă.", "CANTITATEA MINIMĂ", "VW1, PG1, TD1"),
  ("La un defect, numărătoarea pornește după circa 50 de kilometri. Volkswagen lasă apoi 1.000 de kilometri, Peugeot 1.100.", "S: contorul.", "DEFECT: 50 KM, APOI NUMĂRĂTOAREA", "VW1, PG1, EU1"),
  ("Aici completarea nu ajută și nici ștergerea erorilor. Defectul trebuie găsit și reparat.", "S: bidonul și testerul, tăiate.", "TREBUIE REPARAT", "VW1, TD1"),
 ]),
 ("Încheiere", [
  ("Pe scurt: un rezervor, o pompă, un injector, un catalizator și câțiva senzori care se verifică unii pe alții.", "A-ans întreg.", "PE SCURT", "—"),
  ("Oricare dintre ei poate aprinde același martor. În seria „De ce se strică sistemul AdBlue” îi luăm pe rând.", "A-ans: piesele clipesc pe rând.", "SERIA", "—"),
  ("La Turbo Doctor căutăm cauza înainte să schimbăm piesa. Iar diagnoza, la noi, este gratuită.", "Ecranul de final: TURBO DOCTOR · Diagnoză gratuită · 0739 065 065 · Galați · București · Iași · Piatra Neamț.", "DIAGNOZĂ GRATUITĂ", "TD1"),
 ]),
]

ROWS = [r for _, rr in CH for r in rr]


def md_cap(k):
    t, rr = CH[k]
    start = sum(len(CH[j][1]) for j in range(k)) + 1
    out = [f"### {k + 1}. {t}", "", "| # | Text rostit | Imagine | Pe ecran | Sursa |", "| --- | --- | --- | --- | --- |"]
    for i, (v, im, s, src) in enumerate(rr, start):
        out.append("| " + " | ".join(x.replace("|", "/") for x in (str(i), v, im, s, src)) + " |")
    return "\n".join(out)


if __name__ == "__main__":
    import re, sys, json
    if len(sys.argv) > 1 and sys.argv[1] == "json":
        a, b = int(sys.argv[2]), int(sys.argv[3])
        print(json.dumps("\n\n".join(md_cap(k) for k in range(a, b)), ensure_ascii=False)); sys.exit()
    c = sum(len(r[0]) for r in ROWS)
    w = sum(len(re.findall(r"[\wăâîșțĂÂÎȘȚ]+", r[0])) for r in ROWS)
    print(len(ROWS), "fraze,", len(CH), "capitole,", w, "cuvinte,", c, "caractere; estimat", round(c / 14.5 + 0.45 * len(ROWS)), "s")
    for k, (t, rr) in enumerate(CH):
        print(k + 1, t, len(rr), sum(len(r[0]) for r in rr))
    for r in ROWS:
        assert all(r), r
