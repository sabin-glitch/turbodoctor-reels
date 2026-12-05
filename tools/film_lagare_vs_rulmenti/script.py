# -*- coding: utf-8 -*-
"""Reel TikTok „Lagăre sau rulmenți? Turbina clasică vs. turbina ball bearing” (5.12.2026).
ROWS: (id, text rostit, text pe ecran, sursa). Scenele sunt în film.py (SHOTS, câte una pe rând)."""
ROWS = [
 ('hook', "Două turbine arată la fel pe dinafară. Una costă mult mai mult. Diferența este înăuntru: lagăre, sau rulmenți.",
  "LAGĂRE SAU RULMENȚI?", "-"),
 ('hidro', "La turbina clasică, axul plutește pe o peliculă de ulei, adus sub presiune de la motor. Este lagărul hidrodinamic.",
  "LAGĂR HIDRODINAMIC · AXUL PLUTEȘTE PE ULEI", "G1, G2"),
 ('flot', "Poate avea două bucșe flotante, care se rotesc și ele,",
  "BUCȘE FLOTANTE · SE ROTESC ȘI ELE", "G1"),
 ('fix', "sau un lagăr fix: o singură piesă, blocată cu un știft.",
  "LAGĂR FIX · NU SE ROTEȘTE", "G1"),
 ('axial', "Forțele din lungul axului le preia o piesă separată: lagărul axial.",
  "LAGĂR AXIAL · PIESĂ SEPARATĂ", "G1, G2"),
 ('frec', "Soluția este simplă, ieftină și fiabilă. Dar pelicula de ulei frânează axul.",
  "SIMPLU ȘI FIABIL · DAR ULEIUL FRÂNEAZĂ AXUL", "G2"),
 ('cartus', "La turbina cu rulmenți, sau ball bearing, în locul bucșelor este un cartuș cu două rânduri de bile.",
  "BALL BEARING · CARTUȘ CU DOUĂ RÂNDURI DE BILE", "G2, G3"),
 ('rost', "Bilele se rostogolesc, iar frecarea este mult mai mică.",
  "BILELE SE ROSTOGOLESC · FRECARE MULT MAI MICĂ", "G2, G3"),
 ('faraax', "Preiau și forțele axiale, în ambele sensuri, deci lagărul axial dispare.",
  "FĂRĂ LAGĂR AXIAL", "G3"),
 ('amort', "Cartușul stă într-o peliculă de ulei care amortizează vibrațiile, iar bilele cer mai puțin ulei.",
  "FILM DE AMORTIZARE · MAI PUȚIN ULEI", "G3, P1"),
 ('castig', "Ce câștigi? Turbina accelerează mai repede și presiunea vine mai devreme. Garrett indică un răspuns cu aproximativ cincisprezece la sută mai rapid.",
  "RĂSPUNS MAI RAPID · ≈15% (GARRETT)", "G3"),
 ('cost', "Ce pierzi? În primul rând, bani. Cartușul este o piesă de mare precizie, adesea cu bile ceramice, și costă mult mai mult decât bucșele din bronz.",
  "COSTUL: MULT MAI MARE", "G2; [C] costul"),
 ('schimb', "La reparație nu se recondiționează: se înlocuiește complet.",
  "CARTUȘUL SE ÎNLOCUIEȘTE COMPLET", "[C]"),
 ('murdar', "Nu iartă impuritățile: o particulă prinsă între bilă și calea de rulare lasă o urmă.",
  "SENSIBIL LA IMPURITĂȚI", "G2; [C] urma"),
 ('cald', "Și nu iartă căldura: dacă oprești motorul fierbinte, uleiul se arde pe rulment.",
  "OPRIREA LA CALD · ULEIUL SE ARDE PE RULMENT", "G2"),
 ('scurt', "Pe scurt: lagărele sunt soluția simplă și robustă, de pe majoritatea mașinilor de serie. Rulmenții aduc răspuns, la un cost mai mare.",
  "PE SCURT", "G1, G2, G3"),
 ('td', "Indiferent ce turbină ai, la Turbo Doctor căutăm și cauza, ca turbina să nu se strice din nou.",
  "", "-"),
]
SURSE = {
 'G1': 'Garrett, „Turbocharger Bearing Systems” (lagăre flotante la ~1/2 din turația axului; lagăr semi-flotant; lagăr axial separat)',
 'G2': 'Garrett Motion, „Ball Bearing Turbochargers” (newsroom, 7.07.2018): lagărele hidrodinamice sunt foarte fiabile, cer ulei curat; rulmentul absoarbe mult mai puțină putere; bile ceramice (hibrid); căldura după oprire oxidează uleiul pe rulment',
 'G3': 'Garrett, „Turbo Tech 101”: cartuș cu rulmenți cu contact unghiular la ambele capete; elimină lagărul axial; răspuns cu ~15% mai rapid; mai puțin ulei, restrictor; mai tolerant la ungere la limită',
 'P1': 'Brevete BorgWarner US 9068473 / US 9068598 și Honeywell US 5145334: cartușul plutește într-un film de ulei de amortizare (squeeze film), restrictor pe alimentare, știft de poziționare',
 '[C]': 'De confirmat cu Sabin (cunoștință generală, fără sursă de producător)',
}
if __name__ == '__main__':
    n = sum(len(r[1]) for r in ROWS); print(len(ROWS), 'rânduri,', n, 'caractere, ~%.0f s' % (n / 13.6))
