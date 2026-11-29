# -*- coding: utf-8 -*-
"""Sistemul AdBlue: lista cauzelor de defect (25.11.2026), pe grupe.
G = lista grupelor: (litera, titlu, episoade, rânduri); rând = (nr, cauza, ce se întâmplă, ce apare, sursa).
Codurile din coloana „sursa” sunt explicate în note_surse.md și în secțiunea „Surse” a documentului."""

G = [
 ("A", "Lichidul și alimentarea", "episoadele 2–4", [
  (1, "Rezervorul lăsat să se golească", "Avertizările pornesc cu cel puțin 2.400 km înainte și sunt amânate până la zero.", "La 0 km, motorul oprit nu mai pornește. La Peugeot trebuie cel puțin 5 l pentru repornire.", "EU1, VW1, PG1"),
  (2, "Completare prea mică", "Senzorul nu vede sigur diferența de nivel: la Passat trebuie 3,5–4 l.", "Mesajul rămâne, numărătoarea continuă.", "VW1, BM1, PG1, TD1"),
  (3, "Supraumplere sau alimentare cu contactul pus", "Senzorul cu ultrasunete rămâne fără stratul de aer și nu mai primește ecou. Lichidul turnat cu contactul pus intră cu bule, care se lipesc de senzorul de calitate.", "Eroare de nivel (P203E) sau de calitate (P206B).", "ST2, BM1, BM2, GM2"),
  (4, "AdBlue îmbătrânit de căldură și de timp", "Ureea se descompune și apare amoniac. Ținut la 25 °C rezistă 18 luni, la 35 °C doar 6. La mașinile cu două rezervoare, lichidul din cel de rezervă se degradează la completări mici și dese.", "Eroare de calitate sau de eficiență (P20EE); miros de amoniac.", "IS1, VW1, VW2, BM1, BM3"),
  (5, "Concentrație greșită: diluat cu apă sau concentrat prin evaporare", "În afara intervalului de 31,8–33,2 % uree, doza de amoniac iese greșită, iar lichidul îngheață mai devreme.", "Eroare de calitate (P206B, P207F) sau de eficiență.", "IS1, MB2, VW1, BM1, PG2"),
  (6, "AdBlue contaminat la păstrare sau la turnare", "Bidoane și pâlnii folosite la altceva, apă de la robinet, praf. Lichidul murdar strică pompa și senzorul de presiune.", "Erori de presiune, de calitate, de eficiență.", "IS1, ST5, PG2, HE2, AU1"),
  (7, "Motorină sau alt produs petrolier în rezervorul de AdBlue", "Strică și sub 100 ppm: rezistența de încălzire se deformează, garniturile sunt distruse. Se înlocuiește tot sistemul.", "Erori de presiune, de nivel, de încălzire, „fără debit” (P218F).", "ST1, BM2"),
  (8, "Soluții improvizate și aditivi neaprobați", "Uree agricolă, apă, amestecuri făcute în casă. Aditivii din comerț pot strica lichidul.", "Eroare de calitate sau de eficiență; catalizator otrăvit.", "TD1, YA1, IS1"),
  (9, "AdBlue turnat în rezervorul de motorină", "Atacă metalele din traseul de motorină. Nu strică sistemul AdBlue, ci pompa de înaltă presiune și injectoarele.", "Motorul nu se pornește; rezervorul se golește, traseul se spală.", "TE1, TD1, [D]"),
 ]),
 ("B", "Cristalele, injectorul și mixerul", "episoadele 5–6", [
  (10, "Gaze prea reci: drumuri scurte, sarcină mică", "Sub 170–180 °C nu se dozează. Aproape de prag, ureea nu se desface complet și se depune.", "Eroare de eficiență; depuneri pe evacuare.", "BM1, VW2, MB1, SA1, SA2"),
  (11, "Vârful injectorului înfundat de cristale", "Jetul iese strâmb sau deloc.", "Dozare prea mică (P249D), presiune, eficiență.", "VW1, BM3, ST4, LM1"),
  (12, "Depuneri de uree în mixer și în țeavă", "Deviază jetul și absorb lichidul: la catalizator ajunge mai puțin amoniac. Pot îngusta țeava.", "Eroare de eficiență (P20EE) sau de dozare.", "BM3, GM1, SP1, SA2"),
  (13, "Injectorul neetanș, care picură", "Lichidul în plus se depune, iar amoniacul scăpat este citit de senzorul din spate ca NOx.", "Eroare de eficiență sau dozare prea mare (P249E).", "ST4, MB1, BM1"),
  (14, "Injectorul care dozează prea puțin sau deloc", "Orificii înfundate, bobină sau cablaj întrerupt.", "Eroare de dozare sau de eficiență; martorul de motor și avertizarea SCR.", "VW1, GM1"),
  (15, "Garnitura și racordul injectorului", "Garnitură refolosită sau racord neetanș: cristale albe lângă injector.", "Presiune prea mică (P20E8).", "VW3, GM1"),
  (16, "Mixer nepotrivit, montat invers sau cu paletele rupte", "Lichidul nu se mai împrăștie pe toată secțiunea țevii.", "Eroare de eficiență.", "BM3, VW1"),
 ]),
 ("C", "Pompa, presiunea, conductele și rezervorul", "episoadele 7–8", [
  (17, "Pompa uzată sau blocată", "Membrana, supapele și motorul se uzează din cicluri, vibrații și schimbări de temperatură.", "Presiune prea mică (P20E8), eroare de pompă (P208B). Fără pompă nu există dozare.", "HE2, VW2, VW1"),
  (18, "Lichid nefiltrat, sorb sau filtru înfundat", "O garnitură de filtru strivită lasă lichid nefiltrat în pompă: cedează pompa și senzorul de presiune.", "Presiune prea mare sau prea mică (P20E9, P20E8).", "AU1, VW1, BO1"),
  (19, "Senzorul de presiune și presiunea în afara limitelor", "La BMW, sub 4,5 sau peste 9 bar este defect. Fără semnal de presiune, dozarea se oprește.", "Eroare de presiune; dozarea oprită.", "VW2, BM1, BM6"),
  (20, "Conductă strivită, fisurată sau racord neetanș", "Presiunea nu se mai face. La locul scurgerii rămân cristale albe.", "Presiune prea mică (P20E8).", "VW3, VW1, ST4"),
  (21, "Cristale în rezervor după staționare lungă", "Ureea se depune pe fund, pe sorb, pe senzorul de nivel și în pompă.", "Erori de nivel (P203E, P203F), de calitate (P206D), de presiune.", "ST2, ST5, CO1"),
 ]),
 ("D", "Frigul", "episoadele 9–10", [
  (22, "Rezistența de încălzire a rezervorului", "La căldură mare, lichidul reacționează cu lamelele ei și îi schimbă rezistența electrică; izolația poate ceda.", "Eroare de încălzire (P202B, P202C, P20BB). Pe ger, sistemul nu mai dozează.", "VW5, MB3, GM3, VW2"),
  (23, "Modulul încălzirii; încălzirea pompei și a conductei", "Electronica modulului contaminată cu AdBlue; firul de încălzire de pe conductă întrerupt.", "Erori de încălzire, dar și de senzor de nivel și de temperatură.", "VW4, VW2, VW1"),
  (24, "Senzorul de temperatură din rezervor", "Se degradează în timp sau e contaminat de lichid. Fără el, încălzirea nu se comandă corect, iar nivelul iese greșit.", "Eroare de temperatură (P205A, P205B, P205C).", "BM4, VW5, VW1"),
  (25, "Golirea conductei după oprire nu se mai face", "Supapa de inversare sau pompa de retur defectă, ori bateria deconectată prea devreme: lichidul poate îngheța în conductă și în injector.", "Eroare de presiune; pe ger, conductă blocată.", "VW2, VW1"),
  (26, "Gheață rămasă în rezervor și rezervor prea plin pe ger", "După un dezgheț parțial, senzorul nu primește ecou. Lichidul înghețat se dilată cu până la 7 %.", "Eroare de nivel sau de calitate, deși lichidul e bun.", "ST2, ST6, MB2, IS1"),
 ]),
 ("E", "Senzorii din rezervor", "episodul 11", [
  (27, "Senzorul de nivel", "Derutat de cristale, gheață, bule sau supraumplere. La unele mașini nu se schimbă separat.", "Eroare de nivel; numărătoare cu rezervorul plin.", "VW1, VW2, ST2, MB2"),
  (28, "Senzorul de calitate", "Măsoară viteza sunetului prin lichid, care depinde de temperatură și de concentrație. Îl derutează bulele și lichidul vechi sau diluat.", "Eroare de calitate (P206B).", "BM2, GM2, MB2"),
  (29, "Bușonul, aerisirea și comutatorul capacului", "Capac nepotrivit, fără aerisirea calibrată; comutatorul de capac blocat.", "Erori după alimentare (P24CB, P24CC).", "BM1, BM2, AU2"),
 ]),
 ("F", "Senzorii NOx", "episodul 12", [
  (30, "Șocul termic de la apă și condens", "Ceramica încinsă se fisurează la contactul cu apa.", "Eroare de senzor NOx; eficiență.", "PT1, DE1, BM1"),
  (31, "Funingine, ulei și cristale de AdBlue pe vârf", "Mers scurt, motor care consumă ulei, dozare greșită.", "Valori greșite: supradozare sau eroare de eficiență.", "HE1, DE1, BM3"),
  (32, "Cablajul, mufa și modulul senzorului", "Apă, sare, lovituri, rozătoare, fire întrerupte.", "Eroare de circuit sau lipsă de comunicație.", "HE1, BM2"),
  (33, "Îmbătrânirea senzorului", "Răspunde încet și arată decalat.", "Eroare de plauzibilitate; eficiență.", "HE1, BM2"),
  (34, "Senzor nepotrivit, pe poziția greșită sau neadaptat", "Versiune veche, senzorul din față montat în spate, fără adaptare după montaj.", "Eroarea revine după reparație.", "BM3, HE1"),
 ]),
 ("G", "Catalizatorul", "episodul 13", [
  (35, "Catalizatorul SCR îmbătrânit termic", "Temperaturile foarte mari, repetate, îi distrug stratul activ.", "Eroare de eficiență (P20EE).", "MB1, PN1"),
  (36, "Catalizatorul otrăvit", "Ulei ars, lichid de răcire, sulf, AdBlue de proastă calitate.", "Eroare de eficiență.", "MB1, PN1, DE1"),
  (37, "Depuneri de uree pe catalizator sau ceramică deteriorată", "Fața astupată, reziduuri uscate, fisuri.", "Eroare de eficiență; gazele trec mai greu.", "MB1, SA2"),
 ]),
 ("H", "Motorul și evacuarea din fața catalizatorului", "episodul 14", [
  (38, "EGR-ul și răcitorul lui", "Motorul scoate mai mult NOx decât socotește calculatorul.", "Eroare de eficiență, cu sau fără eroare de EGR.", "BM3, [D]"),
  (39, "Termostatul blocat pe deschis", "Motorul rămâne rece, calculatorul schimbă EGR-ul și injecția, iar NOx nu mai e cel din calcul.", "Eroare de eficiență.", "BM3"),
  (40, "Alte erori de motor: aer, presiune de supraalimentare, injecție", "Schimbă cantitatea de NOx. Se rezolvă înaintea erorii de AdBlue.", "Eroare de eficiență.", "BM3"),
  (41, "Scăpări pe admisie și pe evacuare", "Gazele măsurate de senzori nu mai sunt cele reale.", "Eroare de eficiență sau de senzor NOx.", "MB1, HE1, [D]"),
  (42, "Senzorii de temperatură a gazelor", "Fără temperatura de dinaintea catalizatorului, injecția de AdBlue nu primește voie.", "Dozare oprită; eroare de eficiență.", "VW2, MB1"),
  (43, "Catalizatorul de oxidare și filtrul de particule din față", "La rece, reducerea merge mai repede cu dioxidul de azot făcut de catalizatorul de oxidare. Mercedes cere, la aceeași eroare, și datele filtrului de particule și istoricul regenerărilor.", "Eroare de eficiență.", "NO1, BM1, MB1, [D]"),
 ]),
 ("I", "Electric și soft", "episodul 15", [
  (44, "Mufe și cablaje corodate de AdBlue", "Lichidul pătrunde în spații înguste și corodează repede contactele.", "Erori de senzor, de încălzire, de pompă.", "VW1, VW2, ST2, VW4, CO1"),
  (45, "Calculatorul de dozare, alimentarea, comunicația", "Fără legătura dintre calculatorul motorului și cel de dozare apare direct defectul de sistem.", "Defect de sistem și numărătoare.", "BM1, BM2"),
  (46, "Soft neactualizat", "Erori de dozare, de presiune, de nivel sau de eficiență date de calibrare.", "Oricare familie de erori.", "BM5, BM6, MB1, MB2, MB3"),
 ]),
 ("J", "Intervențiile greșite", "episodul 16", [
  (47, "Erori șterse fără reparație", "După resetare, mașina are cel mult 50 km de validare, apoi blocarea revine. Motivul rămâne într-o memorie care nu se șterge.", "Numărătoarea repornește.", "EU1, VW1, TD1, BM3"),
  (48, "Piese schimbate după cod", "Pompă nouă pe o conductă neetanșă, senzor nou pe un lichid vechi.", "Eroarea revine.", "BM3, MB1, ST2, ST4"),
  (49, "Montaj murdar, garnituri refolosite, AdBlue scurs pe mufe", "Mizeria intră în pompa nouă; racordul pierde.", "Erori de presiune; coroziune.", "AU1, GM1, HE2, BM1"),
  (50, "Adaptări și drum de probă nefăcute", "Adaptarea dozării, nivelul, senzorii noi: calculatorul confirmă abia după un drum reușit.", "Mesajul rămâne după reparație.", "BM3, MB2, HE1, EU1"),
  (51, "Emulatorul și dezactivarea sistemului", "Semnale simulate, fără nicio injecție de AdBlue.", "Mașina nu mai corespunde omologării.", "AC1"),
 ]),
]

NC = sum(len(g[3]) for g in G)


def md_grupa(g):
    lit, titlu, ep, rows = g
    out = [f"### {lit}. {titlu} ({ep})", "", "| Nr. | Cauza | Ce se întâmplă | Ce apare | Sursa |", "| --- | --- | --- | --- | --- |"]
    for (n, c, ce, ap, s) in rows:
        out.append("| " + " | ".join(x.replace("|", "/") for x in (str(n), c, ce, ap, s)) + " |")
    return "\n".join(out)


def md_scurt():
    out = []
    for lit, titlu, ep, rows in G:
        out.append(f"{lit}. {titlu} ({ep})")
        out.append(" · ".join(f"{n} {c[0].lower() + c[1:]}" for (n, c, _, _, _) in rows))
    return "\n".join(out)


if __name__ == "__main__":
    nums = [r[0] for g in G for r in g[3]]
    assert nums == list(range(1, NC + 1)), nums
    print(NC, "cauze în", len(G), "grupe")
    for g in G:
        print(g[0], g[1], len(g[3]))
