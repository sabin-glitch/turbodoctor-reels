# -*- coding: utf-8 -*-
"""Avantajele recondiționării: 4 filme de promovare Turbo Doctor (6.12.2026).

Sursa unică a textelor. Un rând = (text rostit, text pe ecran, sursa).
Capitolele: (primul rând al capitolului, numărat de la 1, titlul de pe ecran).
Rândurile 1-5 = „PE SCURT” (primele ~30 s), rândul 6 = trecerea, restul = „PE LUNG”.

Coduri de sursă:
  S    = cererea lui Sabin din 6.12.2026 (cifrele și piesele lui)
  TD-T = turbodoctor.ro/reconditionari-turbine      TD-I = .../reconditionari-injectoare
  TD-P = .../reconditionari-pompe-de-inalta-presiune TD-D = .../curatare-dpf
  R1 = reelul lui „O nouă viață la doar 30-40%” (17.11.2026)   R2 = reelul lui despre recondiționarea DPF (17.11.2026)
  R3 = reelul cu standul Bosch DCI 700 (17.11.2026)            R4 = promo „Mentenanță preventivă” (28.10.2026)
  R5 = reelul „amorsarea filtrului de motorină” (pilitura)     R6 = cererea lui din 24.11.2026 (filtrul e piesă statică)
  TEH = baza tehnică verificată la filmele dinainte (MAHLE, Melett, Garrett, Bosch, VW SSP 403, DieselNet)
  [D] = formularea sau exemplul meu   [C] = de confirmat de Sabin
"""

FINAL = "Turbo Doctor. Calitatea unei piese noi, la 30–40% din preț. Iar diagnoza, la noi, este gratuită."

T = dict(
    id="turbina", nr=1,
    titlu="Turbină stricată? Ce se schimbă, de fapt, la o recondiționare",
    piesa="TURBINA",
    caps=[(1, "PE SCURT"), (6, "PE LUNG"), (7, "1 · CE SE UZEAZĂ"), (12, "2 · CE SCHIMBĂM"), (15, "3 · CE PĂSTRĂM"),
          (18, "4 · CUM VERIFICĂM"), (21, "5 · CÂND SPUNEM „NU”"), (23, "6 · CĂUTĂM ȘI CAUZA"), (24, "")],
    rows=[
        ("Ți s-a stricat turbina? Aproape sigur, nu e stricată toată.",
         "TURBINĂ STRICATĂ?|NU E STRICATĂ TOATĂ", "[D]"),
        ("Se uzează două lucruri: miezul, adică axul cu cele două roți și lagărele lui, și geometria variabilă.",
         "SE UZEAZĂ:|1 · MIEZUL  2 · GEOMETRIA VARIABILĂ", "S; R1"),
        ("Carcasele rămân bune. La Turbo Doctor le păstrăm, iar miezul și geometria le înlocuim cu piese noi.",
         "CARCASELE RĂMÂN|MIEZ NOU · GEOMETRIE NOUĂ", "S; TD-T"),
        ("Primești calitatea unei turbine noi, la 30–40% din preț, cu garanție de 24 de luni.",
         "30–40%|DIN PREȚUL UNEI TURBINE NOI · GARANȚIE 24 LUNI", "S; R1; TD-T"),
        ("Iar dacă turbina e distrusă cu adevărat, îți spunem de la început: ai nevoie de una nouă.",
         "FĂRĂ RABAT DE LA CALITATE|DISTRUSĂ CU ADEVĂRAT = TURBINĂ NOUĂ", "S"),
        ("Asta e pe scurt. Dacă vrei să vezi exact ce se uzează, ce schimbăm și cum verificăm, rămâi.",
         "PE LUNG|CE SE UZEAZĂ · CE SCHIMBĂM · CUM VERIFICĂM", "[D]"),
        ("Axul unei turbine ajunge la peste 200.000 de rotații pe minut.",
         "PESTE 200.000|ROTAȚII PE MINUT", "TEH: Melett, MAHLE"),
        ("Nu se sprijină pe metal. Plutește pe un film de ulei gros de câțiva microni.",
         "FILM DE ULEI|GROS DE CÂȚIVA MICRONI", "TEH: Garrett"),
        ("Când uleiul lipsește sau este murdar, lagărele se uzează. Axul capătă joc: turbina șuieră, pierde ulei și nu mai dă presiune.",
         "LAGĂRE UZATE → JOC|ȘUIERĂ · PIERDE ULEI · NU MAI DĂ PRESIUNE", "TEH: Garrett, MAHLE"),
        ("A doua piesă, la turbinele care o au, este geometria variabilă: inelul de palete directoare care dozează gazele spre roata turbinei.",
         "GEOMETRIA VARIABILĂ|INELUL DE PALETE DIRECTOARE", "TEH: Garrett"),
        ("Lucrează în gaze fierbinți și în funingine. Calamina o blochează, iar uzura îi dă joc.",
         "CALAMINĂ → BLOCARE|UZURĂ → JOC", "TEH: MAHLE, Melett"),
        ("De aceea nu peticim nimic. Nu schimbăm doar lagărele și segmenții.",
         "NU DOAR|LAGĂRELE ȘI SEGMENȚII", "TD-T"),
        ("Montăm un ansamblu central complet nou: ax, roți, lagăre și etanșări, de calitatea celor de fabrică.",
         "ANSAMBLU CENTRAL COMPLET NOU|AX · ROȚI · LAGĂRE · ETANȘĂRI", "TD-T; R1"),
        ("Și o geometrie variabilă nouă.",
         "+ GEOMETRIE VARIABILĂ NOUĂ", "S"),
        ("Păstrăm carcasele. Sunt piese turnate, masive, în care nu freacă nimic.",
         "CARCASELE: PIESE TURNATE|ALUMINIU · FONTĂ", "S; [D]"),
        ("Le curățăm termic și le sablăm, până la metal curat.",
         "CURĂȚARE TERMICĂ|SABLARE", "TD-T"),
        ("Tot ce contează este nou. Ce refolosim nu se uzează. De aici vine prețul.",
         "CE CONTEAZĂ: NOU|CE NU SE UZEAZĂ: REFOLOSIT", "S"),
        ("Verificăm actuatorul, fie el pneumatic sau electronic.",
         "ACTUATOR VERIFICAT|PNEUMATIC SAU ELECTRONIC", "TD-T"),
        ("Turbina asamblată merge pe bancul de calibrare, unde îi reglăm geometria variabilă.",
         "BANC DE CALIBRARE|REGLAJUL GEOMETRIEI VARIABILE", "R1; TD-T"),
        ("Abia după verificările finale primește certificatul de garanție, pentru 24 de luni.",
         "GARANȚIE|24 DE LUNI", "R1; TD-T"),
        ("Nu facem rabat de la calitate. Dacă o carcasă este crăpată sau distrusă de rotor, turbina nu se recondiționează: îți cerem una nouă.",
         "CARCASĂ CRĂPATĂ SAU DISTRUSĂ|= TURBINĂ NOUĂ", "S; exemplele [C]"),
        ("Dar asta se întâmplă rar. Opt–nouă turbine din zece care ajung la noi se pot recondiționa fără nicio problemă.",
         "8–9 DIN 10|SE POT RECONDIȚIONA", "S"),
        ("Și încă ceva: o turbină nu se strică singură. La demontare vedem ce a distrus-o și îți spunem ce trebuie verificat pe mașină, ca turbina recondiționată să nu pățească la fel.",
         "CĂUTĂM ȘI CAUZA|ULEI · AER · GAZE · COMANDĂ", "TD-T; gruparea [D]"),
        (FINAL, "", "S"),
    ])

I = dict(
    id="injectoare", nr=2,
    titlu="Injector defect? Ce se schimbă, de fapt, la o recondiționare",
    piesa="INJECTORUL",
    caps=[(1, "PE SCURT"), (6, "PE LUNG"), (7, "1 · CE SE UZEAZĂ"), (12, "2 · CE SCHIMBĂM"), (15, "3 · CUM VERIFICĂM"),
          (18, "4 · PRINS LA TIMP"), (19, "5 · CÂND SPUNEM „NU”"), (21, "")],
    rows=[
        ("Ai un injector defect? Aproape sigur, nu trebuie aruncat.",
         "INJECTOR DEFECT?|NU TREBUIE ARUNCAT", "[D]"),
        ("În el se uzează două piese mici: duza, care pulverizează motorina, și supapa de control, care îl deschide și îl închide.",
         "SE UZEAZĂ:|1 · DUZA  2 · SUPAPA DE CONTROL", "S; TD-I"),
        ("Corpul rămâne bun. La Turbo Doctor îl păstrăm, iar piesele uzate le înlocuim cu piese noi.",
         "CORPUL RĂMÂNE|PIESELE UZATE: NOI", "S; TD-I"),
        ("Apoi îl calibrăm și îl probăm pe stand, la până la 2.400 de bari.",
         "PROBAT PE STAND|PÂNĂ LA 2.400 BAR", "TD-I"),
        ("Plătești 30–40% din prețul unui injector nou. Iar dacă nu mai poate fi salvat, îți spunem de la început.",
         "30–40%|DIN PREȚUL UNUI INJECTOR NOU", "S"),
        ("Asta e pe scurt. Dacă vrei să vezi ce se uzează într-un injector și cum îl readucem în parametri, rămâi.",
         "PE LUNG|CE SE UZEAZĂ · CE SCHIMBĂM · CUM VERIFICĂM", "[D]"),
        ("Un injector common rail lucrează la peste 2.000 de bari și injectează de mai multe ori la fiecare ardere.",
         "PESTE 2.000 BAR|MAI MULTE INJECȚII LA FIECARE ARDERE", "TEH: Bosch"),
        ("Piesele lui se potrivesc la jocuri de unu–doi microni: de zeci de ori mai puțin decât grosimea unui fir de păr.",
         "JOCURI DE 1–2 MICRONI|FIR DE PĂR: 50–70 MICRONI", "TEH: Bosch, Delphi; firul de păr [D]"),
        ("Supapa de control, aici o bilă pe un scaun, se deschide de mii de ori pe minut. Când scaunul se macină, injectorul pierde motorină pe retur.",
         "SUPAPA DE CONTROL|SCAUN UZAT → PIERDERI PE RETUR", "TEH: Bosch; „mii pe minut” [D]"),
        ("Duza: acul închide găurile fine prin care motorina este pulverizată. Când vârful se uzează sau găurile se astupă, jetul nu mai pulverizează corect.",
         "DUZA|VÂRF UZAT · GĂURI ASTUPATE → JET STRICAT", "TEH: Bosch"),
        ("La mașină se simte așa: pornire grea, fum, consum mai mare, motor care trepidează.",
         "PORNIRE GREA · FUM|CONSUM · TREPIDAȚII", "TEH"),
        ("În laborator, injectorul este probat pe stand, apoi desfăcut. Piesele se curăță cu ultrasunete și se verifică la microscop.",
         "STAND → ULTRASUNETE|→ MICROSCOP", "TD-I"),
        ("Ce este uzat se înlocuiește cu piese noi: duza, supapa de control sau amândouă.",
         "DUZĂ NOUĂ|SUPAPĂ DE CONTROL NOUĂ", "S; TD-I"),
        ("Corpul injectorului rămâne. El nu se uzează. De aici vine prețul.",
         "CORPUL: REFOLOSIT|DE AICI VINE PREȚUL", "S"),
        ("Injectorul este asamblat și calibrat după normele producătorului, cu toleranțe de sub un micron.",
         "CALIBRARE|TOLERANȚE SUB 1 MICRON", "TD-I"),
        ("Apoi trece din nou pe stand, la toate regimurile, până la 2.400 de bari.",
         "PROBA FINALĂ PE STAND|PÂNĂ LA 2.400 BAR", "TD-I"),
        ("La final primește un cod de calibrare nou. Cu el, calculatorul motorului corectează fiecare injecție.",
         "COD DE CALIBRARE NOU", "TD-I; R3"),
        ("Iar dacă injectorul ajunge la noi la timp, de multe ori nu are nevoie de piese: o curățare și o recalibrare îl readuc în parametri, la o fracțiune din preț.",
         "PRINS LA TIMP|CURĂȚARE + RECALIBRARE", "R4"),
        ("Nu facem rabat de la calitate. Un injector cu corpul deteriorat nu se recondiționează: îți cerem unul nou.",
         "CORP DETERIORAT|= INJECTOR NOU", "S; exemplul [C]"),
        ("Dar opt–nouă injectoare din zece care ajung la noi se pot recondiționa fără nicio problemă.",
         "8–9 DIN 10|SE POT RECONDIȚIONA", "S"),
        ("Turbo Doctor. Calitatea unei piese noi, la 30–40% din preț, cu garanție de 12 luni. Iar diagnoza, la noi, este gratuită.",
         "", "S; TD-I"),
    ])

P = dict(
    id="pompa", nr=3,
    titlu="Pompă de înaltă presiune stricată? Ce se schimbă, de fapt, la o recondiționare",
    piesa="POMPA DE ÎNALTĂ PRESIUNE",
    caps=[(1, "PE SCURT"), (6, "PE LUNG"), (7, "1 · CE SE UZEAZĂ"), (12, "2 · CE SCHIMBĂM"), (16, "3 · CUM VERIFICĂM"),
          (18, "4 · CÂND SPUNEM „NU”"), (20, "5 · CĂUTĂM ȘI CAUZA"), (21, "")],
    rows=[
        ("Ți s-a spus că trebuie schimbată pompa de înaltă presiune? Aproape sigur, nu trebuie schimbată toată.",
         "POMPA DE ÎNALTĂ PRESIUNE?|NU TREBUIE SCHIMBATĂ TOATĂ", "[D]"),
        ("În ea se uzează piesele care fac presiunea: tachetul, elementul hidraulic și capul hidraulic.",
         "SE UZEAZĂ:|TACHETUL · ELEMENTUL HIDRAULIC · CAPUL HIDRAULIC", "S"),
        ("Carcasa rămâne bună. La Turbo Doctor o păstrăm, iar piesele uzate le înlocuim cu piese noi.",
         "CARCASA RĂMÂNE|PIESELE UZATE: NOI", "S; TD-P"),
        ("Apoi pompa este probată pe banc: debit, presiune, etanșeitate.",
         "PROBATĂ PE BANC|DEBIT · PRESIUNE · ETANȘEITATE", "TD-P"),
        ("Plătești 30–40% din prețul unei pompe noi. Iar dacă pompa e distrusă cu adevărat, îți spunem de la început.",
         "30–40%|DIN PREȚUL UNEI POMPE NOI", "S"),
        ("Asta e pe scurt. Dacă vrei să vezi cum face pompa 2.000 de bari și ce se uzează în ea, rămâi.",
         "PE LUNG|CE SE UZEAZĂ · CE SCHIMBĂM · CUM VERIFICĂM", "[D]"),
        ("Pompa primește motorina la câțiva bari și o ridică la aproape 2.000.",
         "DE LA CÂȚIVA BARI|LA APROAPE 2.000", "TEH: VW SSP 403"),
        ("Cama împinge tachetul cu rolă. Tachetul împinge pistonașul, iar pistonașul comprimă motorina în capul hidraulic.",
         "CAMĂ → TACHET CU ROLĂ|→ PISTONAȘ → CAP HIDRAULIC", "TEH: Bosch CP4"),
        ("Toate aceste piese sunt unse doar de motorină: în pompă nu există ulei.",
         "UNSĂ DOAR DE MOTORINĂ", "R5; TEH"),
        ("Dacă motorina vine cu aer, cu apă sau cu impurități, filmul de ungere se rupe: rola freacă pe camă, iar pistonașul se uzează în cilindrul lui.",
         "AER · APĂ · IMPURITĂȚI|→ FILMUL DE UNGERE SE RUPE", "R5; TEH"),
        ("Rezultă pilitură metalică. Pompa nu mai ține presiunea, iar pilitura pleacă mai departe, spre rampă și injectoare.",
         "PILITURĂ METALICĂ|PRESIUNEA SCADE", "R5"),
        ("În laborator, pompa este desfăcută complet, iar piesele se curăță cu ultrasunete.",
         "DESFĂCUTĂ COMPLET|CURĂȚARE CU ULTRASUNETE", "TD-P"),
        ("Managerul de laborator te sună și îți spune exact ce a găsit, înainte de orice reparație.",
         "AFLI CE AM GĂSIT|ÎNAINTE DE ORICE REPARAȚIE", "TD-P"),
        ("Înlocuim cu piese noi tot ce face presiunea și se uzează: tachetul, elementele hidraulice și capii hidraulici.",
         "PIESE NOI:|TACHET · ELEMENTE HIDRAULICE · CAPI HIDRAULICI", "S"),
        ("Carcasa pompei rămâne. De aici vine prețul.",
         "CARCASA: REFOLOSITĂ|DE AICI VINE PREȚUL", "S"),
        ("Pompa asamblată merge pe bancul de probă. Verificăm debitele, presiunea și etanșeitatea, după fișa de test a codului ei.",
         "BANC DE PROBĂ|DEBITE · PRESIUNE · ETANȘEITATE", "TD-P"),
        ("O primești înapoi cu fișa de testare, cu piesele înlocuite și cu certificatul de garanție, pentru 12 luni.",
         "FIȘA DE TESTARE · PIESELE VECHI|GARANȚIE 12 LUNI", "TD-P"),
        ("Nu facem rabat de la calitate. Dacă pompa este distrusă cu adevărat, îți spunem că ai nevoie de una nouă.",
         "DISTRUSĂ CU ADEVĂRAT|= POMPĂ NOUĂ", "S"),
        ("Dar opt–nouă pompe din zece care ajung la noi se pot recondiționa fără nicio problemă.",
         "8–9 DIN 10|SE POT RECONDIȚIONA", "S"),
        ("Și un lucru important: dacă pompa a făcut pilitură, nu ajunge să repari pompa. Pilitura este deja în rampă, în injectoare și, pe retur, în rezervor. Tot sistemul trebuie curățat, altfel pompa se strică din nou.",
         "PILITURA E ÎN TOT SISTEMUL|RAMPĂ · INJECTOARE · REZERVOR", "R5; [D]"),
        (FINAL, "", "S"),
    ])

D = dict(
    id="dpf", nr=4, final=["CURĂȚARE LA 5–10% DIN PREȚ", "RECONDIȚIONARE LA 30–40%"],
    titlu="Filtru de particule înfundat? Curățare sau recondiționare, nu filtru nou",
    piesa="FILTRUL DE PARTICULE",
    caps=[(1, "PE SCURT"), (6, "PE LUNG"), (7, "1 · CE SE ADUNĂ ÎN FILTRU"), (10, "2 · CURĂȚAREA"), (15, "3 · RECONDIȚIONAREA"),
          (20, "4 · CĂUTĂM ȘI CAUZA"), (22, "")],
    rows=[
        ("Un filtru de particule înfundat nu este un filtru stricat.",
         "FILTRU DE PARTICULE ÎNFUNDAT?|NU ESTE STRICAT", "[D]"),
        ("De cele mai multe ori, ceramica lui este întreagă: e doar plin de funingine și de cenușă.",
         "CERAMICA: ÎNTREAGĂ|PLIN DE FUNINGINE ȘI CENUȘĂ", "R2; R6"),
        ("Atunci îl curățăm, la 5–10% din prețul unui filtru nou.",
         "CURĂȚARE|5–10% DIN PREȚUL UNUI FILTRU NOU", "S"),
        ("Dacă ceramica este crăpată sau topită, îi punem un miez ceramic nou, în carcasa lui originală, la 30–40% din preț.",
         "RECONDIȚIONARE: MIEZ NOU|30–40% DIN PREȚ", "S; R2"),
        ("Și căutăm de ce s-a înfundat. Altfel se înfundă din nou.",
         "CĂUTĂM ȘI CAUZA", "R6"),
        ("Asta e pe scurt. Dacă vrei să vezi ce se adună într-un filtru și cum îl aducem înapoi, rămâi.",
         "PE LUNG|CE SE ADUNĂ · CURĂȚAREA · RECONDIȚIONAREA", "[D]"),
        ("Filtrul este un bloc ceramic cu mii de canale, închise alternativ la capete. Gazele trec prin pereții poroși, iar funinginea rămâne în canale.",
         "MII DE CANALE|GAZELE TREC PRIN PEREȚI · FUNINGINEA RĂMÂNE", "TEH"),
        ("Funinginea arde la regenerare. Cenușa, care vine din uleiul ars de motor, nu arde: se adună, kilometru după kilometru.",
         "FUNINGINEA ARDE|CENUȘA NU ARDE: SE ADUNĂ", "TEH"),
        ("Când canalele se umplu, gazele ies tot mai greu: motorul pierde putere, se aprinde martorul, mașina intră în avarie.",
         "PUTERE REDUSĂ · MARTOR|AVARIE", "TD-D; TEH"),
        ("La noi, filtrul este întâi verificat. Apoi injectăm o soluție specială, care desprinde depunerile și cenușa.",
         "VERIFICARE|SOLUȚIE CARE DESPRINDE DEPUNERILE", "TD-D"),
        ("În aparatul de curățare, apa și aerul la presiune mare scot totul din canale.",
         "APĂ ȘI AER|LA PRESIUNE MARE", "TD-D"),
        ("Urmează uscarea cu aer cald și testele finale de presiune.",
         "USCARE CU AER CALD|TESTE FINALE DE PRESIUNE", "TD-D"),
        ("Toată procedura este filmată, iar înregistrarea o primești pe e-mail.",
         "PROCEDURA ESTE FILMATĂ|O PRIMEȘTI PE E-MAIL", "TD-D"),
        ("Ceramica rămâne cea originală, de aceea plătești doar 5–10% din prețul înlocuirii, cu garanție de 24 de luni.",
         "5–10%|DIN PREȚUL ÎNLOCUIRII · GARANȚIE 24 LUNI", "S; TD-D"),
        ("Dar dacă filtrul ajunge la noi prea târziu, cu ceramica spartă, topită sau crăpată, curățarea nu îl mai salvează.",
         "SPARTĂ · TOPITĂ · CRĂPATĂ|CURĂȚAREA NU MAI AJUNGE", "R2"),
        ("Atunci schimbăm tot miezul ceramic și păstrăm carcasa originală, cu flanșele și cu locașurile senzorilor.",
         "MIEZ CERAMIC NOU|ÎN CARCASA ORIGINALĂ", "R2; flanșele și locașurile [D]"),
        ("Miezul nou este din carbură de siliciu, care suportă temperaturi mult mai mari decât cordierita.",
         "CARBURĂ DE SILICIU|REZISTĂ LA TEMPERATURI MULT MAI MARI", "R2; TEH: DieselNet"),
        ("Costul: 30–40% din prețul unui filtru original nou.",
         "30–40%|DIN PREȚUL UNUI FILTRU ORIGINAL NOU", "S; R2"),
        ("Atenție la filtrele ieftine: unele nu au încărcătura de metale prețioase a celui original și pot da eroare de eficiență.",
         "FILTRE IEFTINE|POT DA EROARE DE EFICIENȚĂ", "R2; [C]"),
        ("Și nu ne oprim la filtru. Filtrul este o piesă statică: altceva îl înfundă. Un injector, EGR-ul, turbina, un senzor. Căutăm cauza, ca filtrul să nu se înfunde din nou.",
         "FILTRUL E O PIESĂ STATICĂ|ALTCEVA ÎL ÎNFUNDĂ", "R6"),
        ("Opt–nouă filtre din zece care ajung la noi pot fi salvate. Doar când chiar este necesar îți cerem unul nou.",
         "8–9 DIN 10|POT FI SALVATE", "S"),
        ("Turbo Doctor. 5–10% pentru curățare, 30–40% pentru recondiționare. Iar diagnoza, la noi, este gratuită.",
         "", "S"),
    ])

FILME = [T, I, P, D]
BY = {f["id"]: f for f in FILME}

# rostirea pentru vocea de test (cifrele și simbolurile scrise cu litere)
FON = [
    ("30–40%", "treizeci, patruzeci la sută"), ("5–10%", "cinci, zece la sută"),
    ("200.000", "două sute de mii"), ("2.400", "două mii patru sute"), ("2.000", "două mii"),
    ("24 de luni", "douăzeci și patru de luni"), ("12 luni", "douăsprezece luni"),
    ("Opt–nouă", "Opt, nouă"), ("opt–nouă", "opt, nouă"), ("unu–doi", "unu, doi"),
    ("EGR-ul", "e-ge-re-ul"), ("e-mail", "imeil"), ("common rail", "comăn reil"),
]


def say(t):
    for a, b in FON:
        t = t.replace(a, b)
    return t


def stats(f):
    n = [len(say(r[0])) for r in f["rows"]]
    return dict(rows=len(n), chars=sum(n), scurt=sum(n[:5]), est=round(sum(n) / 13.6 + 0.5 * len(n)),
                est_scurt=round(sum(n[:5]) / 13.6 + 0.4 * 5))


def md(f):
    out = ["| # | Text rostit | Pe ecran | Sursa |", "| --- | --- | --- | --- |"]
    cap = dict(f["caps"])
    for i, (t, e, s) in enumerate(f["rows"], 1):
        if i in cap and cap[i]:
            out.append(f"| | **{cap[i]}** | | |")
        ecr = e.replace("|", " / ") if e else "cartonul de final"
        out.append(f"| {i} | {t} | {ecr} | {s} |")
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        print(md(BY[sys.argv[1]]))
    else:
        for f in FILME:
            print(f["id"], stats(f))
