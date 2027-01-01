// v2 – Reel r0198 – „Merge neregulat, dar nicio eroare? Regulatorul de presiune!” · Seat Ibiza 1.6 TDI: mers neregulat al motorului și întreruperi → constatare pe tot sistemul de injecție,
// injectoare curățate și recalibrate, supapa regulator de presiune (de dozare a motorinei) înlocuită: nu funcționa în parametri normali la ralanti, deși mașina nu avea nicio eroare
// (IMG_0198, un singur clip, fără tăieturi, 58 s) · clip: compartimentul motor tot timpul · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027): boom în trei trepte cu simptomul, surpriza și cauza spuse mai târziu („MERGE NEREGULAT / NICIO EROARE? / REGULATORUL DE PRESIUNE!”), peste prima frază; mașina pe un chip sus.
// Schemă: `liveData` (presiunea cerută și cea citită la diagnoză; `P.heads` = textele fazelor, după ce spune el): normal cât spune „nicio eroare”, instabil pe „nu funcționează în parametri normali”.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    seat: aw(0, 'Seat'), motorizare0: aw(0, 'motorizare'), n16: aw(0, '1.6'), tdi0: aw(0, 'TDI,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'), mers0: aw(0, 'mers'), neregulat0: aw(0, 'neregulat'),
    si1: aw(1, 'și'), intrerupere1: aw(1, 'întrerupere'), bine1: aw(1, 'Bineînțeles,'), constatare1: aw(1, 'constatare'), injectoarele1: aw(1, 'Injectoarele'), curatate1: aw(1, 'curățate'),
    recalibrate2: aw(2, 'recalibrate'), va2: aw(2, 'Va'), inlocuita2: aw(2, 'înlocuită'),
    supapa3: aw(3, 'supapă,'), regulator3: aw(3, 'regulator'), sau3: aw(3, 'sau,'), dozare3: aw(3, 'dozare'), deoarece3: aw(3, 'deoarece'),
    aceasta4: aw(4, 'aceasta'), desi4: aw(4, 'deși'), nicio4: aw(4, 'nicio'), eroare4: aw(4, 'eroare.'),
    dar5: aw(5, 'Dar'), am5: aw(5, 'am'), nu5: aw(5, 'nu'), parametri5: aw(5, 'parametri'), ralanti5: aw(5, 'ralanti.'),
    urmeaza6: aw(6, 'Urmează'), piesa6: aw(6, 'piesa'), remontata6: aw(6, 'remontată,'), adaptari6: aw(6, 'adaptări'), probe6: aw(6, 'probe'), gata6: aw(6, 'gata'),
  };
  // HOOK: „MERGE NEREGULAT” (din primele cadre) → „NICIO EROARE?” (impactul mare, pe „motorizare”) → „REGULATORUL DE PRESIUNE!” (pe „TDI”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.tdi0 - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0198', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.bine1 - .1, 'INJECȚIA'], [A.va2 - .1, 'CAUZA'], [A.aceasta4 - .1, 'DIAGNOZĂ'], [A.urmeaza6 - .1, 'EXTERNARE']],
    tags: {
      0: { seat: 'c', ibiza: 'c', 16: 'y', tdi: 'c', turbo: 'g', doctor: 'g', mers: 'r', neregulat: 'r' },
      1: { intrerupere: 'r', constatare: 'g', injectie: 'c', injectoarele: 'c', curatate: 'g' },
      2: { recalibrate: 'g', laboratorul: 'g', inlocuita: 'y' },
      3: { supapa: 'c', regulator: 'c', presiune: 'c', dozare: 'c', motorinei: 'c' },
      4: { nu: 'r', functioneaza: 'r', corespunzator: 'r', nicio: 'y', eroare: 'y' },
      5: { diagnozei: 'g', nu: 'r', parametri: 'r', normali: 'r', ralanti: 'y' },
      6: { piesa: 'c', noua: 'g', remontata: 'g', adaptari: 'g', probe: 'g', drum: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'MERGE NEREGULAT', y: 590, size: 124, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'NICIO EROARE?', y: 800, size: 152, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'REGULATORUL DE PRESIUNE!', y: 1010, size: 86, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.seat - .05, t1: HB - .1, y: 330, ph: [[A.seat - .05, 'automobile', 'SEAT IBIZA', 'blue'], [A.n16 - .05, 'automobile', 'SEAT IBIZA · 1.6 TDI', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.bine1 - .3, no: '0198', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'SEAT IBIZA', 'c', 'automobile'], [HB + .45, 'MOTOR', '1.6 TDI', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.mers0, 'SIMPTOM', 'MERS NEREGULAT AL MOTORULUI', 'r', 'warning'], [A.intrerupere1, 'SIMPTOM', 'ÎNTRERUPERI', 'r', 'warning']] },
      { k: 'kin', t: A.neregulat0 - .03, dur: 1.4, txt: 'MERS NEREGULAT', col: '#FF3B30', y: 1100, size: 112, rot: -4 },
      { k: 'kin', t: A.intrerupere1 - .03, dur: 1.4, txt: 'ÎNTRERUPERI', col: '#FF3B30', y: 1100, size: 140, rot: -4 },
      // ---- injecția: constatare, injectoare curățate și recalibrate
      { k: 'pipe', t0: A.bine1 - .1, t1: A.va2 - .3, ico: 'test_tube', title: 'SISTEMUL DE INJECȚIE · LABORATOR',
        steps: [[A.constatare1, 'magnifying_glass_tilted_left', 'CONSTATARE<br>PE TOT SISTEMUL'], [A.curatate1, 'soap', 'INJECTOARE<br>CURĂȚATE'], [A.recalibrate2, 'test_tube', 'RECALIBRATE<br>ÎN LABORATOR']] },
      // ---- piesa: supapa regulator de presiune (de dozare a motorinei)
      { k: 'def', t0: A.va2 - .05, t1: A.aceasta4 - .3, term: 'SUPAPA REGULATOR DE PRESIUNE', text: 'Reglează presiunea motorinei din sistemul de injecție. Unii îi spun și supapa de dozare a motorinei.' },
      { k: 'kin', t: A.inlocuita2 - .03, dur: 1.2, txt: 'ÎNLOCUITĂ', col: '#FFD21F', y: 1100, size: 150, rot: -4 },
      // ---- diagnoza: nicio eroare, dar valorile reale nu sunt în parametri la ralanti (schemă sus)
      { k: 'schem', t0: A.aceasta4 - .05, t1: A.urmeaza6 - .3, top: 268, h: 420, type: 'liveData', title: 'SCHEMĂ · VALORI REALE', sub: 'REGULATORUL DE PRESIUNE',
        P: { heads: [['PRESIUNEA CERUTĂ ȘI CEA CITITĂ', '#62D8FF'], ['VALORI ÎN AFARA PARAMETRILOR', '#FF4B4B'], ['LA RALANTI: ÎN AFARA PARAMETRILOR NORMALI', '#FF4B4B']] },
        stepNames: ['PIESA', 'SURPRIZA', 'DIAGNOZA'],
        steps: [[A.aceasta4 - .05, 'Aceasta nu funcționează corespunzător...', 'r', 0], [A.desi4 - .05, '...deși mașina nu prezintă nicio eroare', 'y', 0],
          [A.dar5 - .05, 'În urma diagnozei: nu funcționează în parametri normali la ralanti', 'r', 2]],
        sfx: [[A.nu5, 'impact', .45]] },
      { k: 'kin', t: A.nicio4 - .03, dur: 1.5, txt: 'NICIO EROARE', col: '#FFD21F', y: 1100, size: 130, rot: -4 },
      { k: 'kin', t: A.ralanti5 - .03, dur: 1.2, txt: 'LA RALANTI', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- externarea
      { k: 'list', t0: A.urmeaza6 - .1, t1: A.gata6 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.piesa6, 'PIESA NOUĂ: REMONTATĂ'], [A.adaptari6, 'ADAPTĂRI NECESARE'], [A.probe6, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata6 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · INJECȚIE', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Merge neregulat și se întrerupe? Se verifică tot sistemul de injecție'], [SEND + 1.15, 'magnifying_glass_tilted_left', 'Nicio eroare nu înseamnă nicio problemă: diagnoza arată valorile reale'],
          [SEND + 1.95, 'gear', 'Regulatorul de presiune care nu lucrează în parametri se înlocuiește']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 800, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1010, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.neregulat0, a: .07, sh: 12 }, { k: 'punch', t: A.intrerupere1, a: .07, sh: 12 }, { k: 'glitch', t: A.bine1 - .15, d: .12 }, { k: 'punch', t: A.recalibrate2, a: .05 },
      { k: 'glitch', t: A.va2 - .15, d: .12 }, { k: 'punch', t: A.inlocuita2, a: .06 }, { k: 'glitch', t: A.aceasta4 - .15, d: .12 }, { k: 'punch', t: A.nicio4, a: .07, sh: 12 },
      { k: 'flash', t: A.nu5 - .12, a: .25 }, { k: 'punch', t: A.nu5, a: .07, sh: 12 }, { k: 'punch', t: A.ralanti5, a: .07, sh: 12 }, { k: 'glitch', t: A.urmeaza6 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata6, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 800, 8, 560, 1.7], [A.gata6, 540, 520, 6, 330, .8]],
  };
};
