# -*- coding: utf-8 -*-
"""Textele din Biblioteca aplicației consilierilor pentru filmul lung „Sistemul AdBlue: cum funcționează” (0)
și seria „De ce se strică sistemul AdBlue” (1–17). Categoria „AdBlue / SCR” se deduce în aplicație din titlu,
de aceea fiecare titlu conține „AdBlue”.
python3 bib.py N [--dry]  -> pornește publica-biblioteca pentru filmul N (linkul video din push.log)."""
import sys, re, subprocess, os
S = 'De ce se strică sistemul AdBlue: '
B = {
    0: ('Sistemul AdBlue: cum funcționează',
        'Cum funcționează sistemul AdBlue (SCR) pe un diesel Euro 6: oxizii de azot, lichidul AdBlue (32,5 % uree), rezervorul cu pompa, senzorii de nivel, temperatură și calitate, încălzirile, conducta, injectorul de AdBlue, mixerul, catalizatorul SCR, senzorii NOx, avertizările din bord și numărătoarea până la pornirea imposibilă.',
        'Sistemul AdBlue transformă oxizii de azot în azot și apă și se supraveghează singur: când ceva nu merge, aprinde martorul și numără kilometrii până la pornirea imposibilă. Același mesaj poate avea multe cauze, de aceea căutăm cauza înainte să schimbăm piesa. Diagnoza este gratuită.'),
    1: (S + 'același mesaj, zeci de cauze',
        'Mesajul „Pornire imposibilă în 1.000 km” sau „Defecțiune SCR”: ce înseamnă, cum numără calculatorul kilometrii (2.400 km, 50 km), ce urmărește (nivel, calitate, dozare, NOx), de ce eroarea nu se șterge și de ce același mesaj are 51 de cauze.',
        'Mesajul din bord spune ce a observat calculatorul, nu ce piesă e stricată. Aceeași eroare poate veni de la lichid, pompă, injector, senzori sau chiar de la motor. De aceea căutăm cauza înainte să schimbăm piesa.'),
    2: (S + 'rezervorul gol și completarea greșită',
        'Ai pus AdBlue și mesajul n-a dispărut: consumul (1–3 l la 1.000 km), avertizările la 2.400, 1.000 și 200 km, cantitatea minimă pe care o recunoaște mașina (3,5–4 litri la Volkswagen, cel puțin 5 litri la Peugeot), rezervorul umplut până la refuz, bule pe senzorul de nivel, cât așteaptă mașina după completare.',
        'Puneți cel puțin cantitatea cerută în manual, nu umpleți până la refuz și lăsați mașina câteva minute pornită. Dacă mesajul rămâne și după asta, nu mai e vorba de nivel: este un defect și trebuie căutat.'),
    3: (S + 'AdBlue-ul vechi sau diluat',
        'Calitatea lichidului AdBlue: concentrația corectă (31,8–33,2 % uree), cât ține (18 luni la 25 °C, 6 luni la 35 °C), bidonul ținut în portbagaj, miros de amoniac, lichid diluat cu apă, eroarea de calitate sau de eficiență, măsurarea cu refractometrul.',
        'La o eroare de calitate sau de eficiență, primul lucru verificat este lichidul: măsurăm concentrația cu refractometrul. Lichidul vechi sau diluat se golește și se înlocuiește înainte să schimbăm vreo piesă.'),
    4: (S + 'lichidul greșit',
        'Motorină, apă de la robinet sau alt lichid pus în rezervorul de AdBlue, și AdBlue pus în rezervorul de motorină: ce se strică (pompă, garnituri, injector, senzori, catalizator; pompa de înaltă presiune și injectoarele de motorină), de ce nu se pornește motorul, golirea și spălarea sistemului.',
        'Dacă ați pus lichidul greșit, nu porniți motorul. Sistemul se golește, se spală și se verifică piesă cu piesă; pompa de înaltă presiune și injectoarele le verificăm pe stand.'),
    5: (S + 'cristalele de pe evacuare',
        'Cristale de uree (depuneri albe, „piatră”) pe injectorul de AdBlue, pe mixer și în țeava de evacuare: de ce se formează (gaze prea reci, drumuri scurte, frig, doză mare, pragul de 170–180 °C), injector înfundat, mixer astupat, mai puțin amoniac, eroare de eficiență sau de dozare.',
        'Depunerile de uree se curăță: nu înseamnă automat piese stricate. De aceea scoatem injectorul și ne uităm în țeavă înainte să vorbim despre piese.'),
    6: (S + 'injectorul și mixerul',
        'Injectorul de AdBlue (dozatorul): cum pulverizează (5–6,5 bar, impulsuri, răcit cu lichid), injector care picură, orificii înfundate, cristale la racord, mixerul, amoniacul citit de senzor ca NOx, proba de dozare.',
        'Ureea uscată de pe vârf nu înseamnă injector stricat: se spală. De aceea îl probăm, cu proba de dozare, înainte să-l schimbăm.'),
    7: (S + 'pompa și presiunea',
        'Pompa de AdBlue și eroarea de presiune: sorbul, filtrul, pompa cu membrană, presiunea de lucru (5–6,5 bar), senzorul de presiune sau presiunea dedusă din curentul pompei, lichid murdar sau nefiltrat, conductă înfundată, presiune prea mică sau prea mare, dozarea oprită.',
        'Măsurăm întâi presiunea și debitul și verificăm traseul: sorbul, filtrul și conducta. Abia apoi vorbim despre pompă.'),
    8: (S + 'scurgerile și cristalele din rezervor',
        'Cristale albe sub mașină: scurgeri de AdBlue la racordul injectorului și pe conductă (strivită, roasă, crăpată), cristale în rezervor pe senzor, sorb și pompă, modulul electronic prins pe rezervor, programul Stellantis pentru rezervoarele de uree (unele Peugeot, Citroën, DS și Opel din 2014–2020), spălarea.',
        'Urmele albe arată locul scurgerii. Căutăm urmele pe tot traseul și verificăm rezervorul pe dinăuntru: multe depuneri se pot spăla.'),
    9: (S + 'gerul și încălzirea',
        'AdBlue înghețat: lichidul îngheață la −11 °C și e normal; încălzirile din rezervor, pompă și conductă, dezghețul (20 de minute la −15 °C), curentul măsurat, rezistența, modulul de încălzire, senzorul de temperatură, dozarea care nu pornește pe ger.',
        'Înghețul e normal; ce nu e normal este o încălzire care nu mai merge. Măsurăm fiecare circuit: rezistența, senzorul, modulul și cablajul dintre ele.'),
    10: (S + 'golirea conductei și gheața',
         'Ce face mașina după ce oprești motorul: golirea conductei de AdBlue înapoi în rezervor (de la 5 secunde la un minut), de ce nu se deconectează bateria imediat, gheața care se dilată, dezghețul parțial, senzorul de nivel fără ecou, cât de plin se ține rezervorul pe ger (50–85 %, recomandarea Mercedes la Sprinter).',
         'Lăsați mașina să termine golirea după oprire și nu deconectați bateria imediat. Un senzor înghețat nu se schimbă: întâi dezghețăm, apoi măsurăm.'),
    11: (S + 'senzorii din rezervor',
         'Rezervorul e plin, dar bordul zice că e gol: senzorii de nivel (electrozi sau ultrasunete, impuls și ecou), de temperatură și de calitate (viteza sunetului), cristale, gheață și bule pe senzor, senzorul care se vinde cu tot rezervorul, bușonul.',
         'Citim nivelul, temperatura și calitatea în timp real și le comparăm cu ce este, de fapt, în rezervor. Verificăm întâi cauzele ieftine, înainte de rezervorul întreg.'),
    12: (S + 'senzorii NOx',
         'Senzorii NOx dinainte și de după catalizatorul SCR: cum măsoară (element ceramic încălzit peste 300 °C), ce îi omoară (șoc termic de la apă, funingine, ulei, cristale de uree, cablaj), senzorul care pornește târziu pe drumuri scurte, îmbătrânirea, doza greșită calculată după un senzor care arată greșit.',
         'Urmărim senzorii în mers, unul față de celălalt, înainte să schimbăm vreunul. Iar dacă îi schimbăm, îi adaptăm din tester.'),
    13: (S + 'catalizatorul',
         'Catalizatorul SCR: stratul cu cupru, îmbătrânirea termică, SCR pe filtrul de particule, catalizator otrăvit de ulei sau lichid de răcire din motor, depuneri pe față, eroarea de eficiență care rămâne după piese noi, ordinea corectă a verificărilor.',
         'Catalizatorul este ultimul pe listă, nu primul. Iar dacă motorul l-a otrăvit, întâi se repară motorul; altfel, catalizatorul nou are aceeași soartă.'),
    14: (S + 'motorul și evacuarea',
         'Eroarea de AdBlue care vine din motor: prea mulți oxizi de azot din cauza aerului, a EGR-ului blocat sau a răcitorului EGR înfundat, a injecției; termostatul blocat deschis, scăpări pe evacuare, senzorul de temperatură, catalizatorul de oxidare, proba cu fum.',
         'Citim toate erorile motorului, nu doar pe cea de AdBlue, și le rezolvăm întâi pe celelalte. Verificăm EGR-ul, termostatul și etanșeitatea evacuării.'),
    15: (S + 'partea electrică și softul',
         'Partea electrică a sistemului AdBlue: mufe și fire în care pătrunde AdBlue-ul (cupru, zinc, aluminiu), coroziune rapidă, modulul încălzirii contaminat, comunicația cu calculatorul, firul, siguranța și masa, actualizarea de soft pentru erorile cunoscute.',
         'Măsurăm alimentarea, masa și comunicația și căutăm versiunea de soft înainte să comandăm piesa. Uneori o mufă sau un soft rezolvă ce părea o piesă scumpă.'),
    16: (S + 'reparația făcută pe jumătate',
         'Ți-au șters eroarea și a revenit: după reparație mașina are cel mult 50 km ca să dovedească repararea, memoria care nu se șterge, piese schimbate după cod, conducte nespălate, garnituri vechi, adaptări nefăcute, drumul de probă, emulatoarele AdBlue.',
         'O reparație se termină cu adaptările și cu drumul de probă, nu cu ștergerea erorii. Noi nu montăm emulatoare: mașina nu mai respectă norma, iar circulația fără reactiv poate fi sancționată.'),
    17: (S + 'ce facem noi la Turbo Doctor',
         'Ce facem la Turbo Doctor cu un sistem AdBlue în avarie: diagnoză gratuită, toate erorile și parametrii, lichidul (refractometru), traseul, probele de presiune și de dozare, motorul, schimbăm numai ce trebuie, adaptări, probă de drum, piesele vechi înapoi la client.',
         'Căutăm cauza înainte să schimbăm piesa. Schimbăm numai ce trebuie, facem adaptările și proba, iar tu primești piesele vechi și explicația a ce am găsit. Diagnoza este gratuită.'),
}
assert all('adblue' in t.lower() for t, _, _ in B.values())
if __name__ == '__main__':
    n = int(sys.argv[1]); titlu, sub, con = B[n]
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'push.log')
    url = [re.search(r'(https://raw\S+)', l).group(1) for l in open(log) if l.startswith(f'#{n:02d} push_ok=1 HTTP 200')][0]
    r = subprocess.run(['gh', 'api', 'repos/sabin-glitch/turbodoctor-reels/actions/workflows/publica-biblioteca.yml/dispatches', '-f', 'ref=main', '-f', f'inputs[video_url]={url}',
                        '-f', f'inputs[titlu]={titlu}', '-f', f'inputs[subiect]={sub}', '-f', f'inputs[concluzie]={con}'] + (['-F', 'inputs[dry_run]=true'] if '--dry' in sys.argv else []), capture_output=True, text=True)
    print(n, r.returncode, r.stderr[:200], url)
