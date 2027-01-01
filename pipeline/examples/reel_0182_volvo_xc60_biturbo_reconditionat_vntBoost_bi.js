// v2 – Reel r0182 – „Biturbo recondiționat: 24 luni garanție, fără limită de km” · Volvo XC60 2.4 biturbo (partea 2, același Volvo ca în r0170): lipsă de putere și pornire foarte grea dimineața
// → eroare de tip underboost pe ansamblul biturbo (deja recondiționat, garanție 24 de luni fără limită de kilometri), problemă pe pompa de înaltă (deja recondiționată), admisia urmează a fi curățată
// (IMG_0182, un singur clip, fără tăieturi, 56 s) · clip: compartimentul motor · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027): boom în trei trepte cu rezultatul spus mai târziu („BITURBO RECONDIȚIONAT / 24 LUNI GARANȚIE / FĂRĂ LIMITĂ DE KM!”), peste prima frază; mașina pe un chip sus.
// Schemă: `vntBoost` cu `P.bi` (ansamblul biturbo + presiunea cerută / reală): normal → underboost → recondiționat. Pompa de înaltă pe un `list`.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    volvo: aw(0, 'Volvo'), motorizare0: aw(0, 'motorizare'), n24: aw(0, '2.4'), biturbo0: aw(0, 'biturbo,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'), lipsa0: aw(0, 'lipsă'),
    pornire1: aw(1, 'pornire'), grea1: aw(1, 'grea'), in1: aw(1, 'În'), am1: aw(1, 'am'),
    eroare2: aw(2, 'eroare'), underboost2: aw(2, 'underboost'), ansamblul2: aw(2, 'ansamblul'), acesta2: aw(2, 'Acesta'), recond2: aw(2, 'recondiționat,'),
    unde3: aw(3, 'unde'), garantie3: aw(3, 'garanție'), n24b: aw(3, '24'), fara3: aw(3, 'fără'), sistemul3: aw(3, 'Sistemul'),
    demontat4: aw(4, 'demontat'), unde4: aw(4, 'unde'), problema4: aw(4, 'problemă'), pompa4: aw(4, 'pompa'),
    aceasta5: aw(5, 'Aceasta'), recond5: aw(5, 'recondiționată.'), sistemul5: aw(5, 'Sistemul'), demontat5: aw(5, 'demontat'),
    curatat6: aw(6, 'curățat'), urmand6: aw(6, 'urmând'), remontare6: aw(6, 'remontare'), adaptarile6: aw(6, 'adaptările'), probe6: aw(6, 'probe'),
    gata7: aw(7, 'gata'),
  };
  // HOOK: „BITURBO RECONDIȚIONAT” (din primele cadre) → „24 LUNI GARANȚIE” (impactul mare, pe „motorizare”) → „FĂRĂ LIMITĂ DE KM!” (pe „biturbo”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.biturbo0 - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0182', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in1 - .1, 'BITURBO'], [A.sistemul3 - .1, 'INJECȚIA'], [A.sistemul5 - .1, 'ADMISIA'], [A.urmand6 - .1, 'EXTERNARE']],
    tags: {
      0: { volvo: 'c', xc60: 'c', 24: 'y', biturbo: 'c', turbo: 'g', doctor: 'g', lipsa: 'r', putere: 'r' },
      1: { pornire: 'r', foarte: 'r', grea: 'r', dimineata: 'y' },
      2: { eroare: 'r', underboost: 'r', ansamblul: 'c', biturbo: 'c', reconditionat: 'g' },
      3: { garantie: 'g', 24: 'y', luni: 'y', fara: 'g', limita: 'g', kilometri: 'g', injectie: 'c' },
      4: { demontat: 'y', complet: 'y', problema: 'r', pompa: 'c', inalta: 'c' },
      5: { reconditionata: 'g', admisie: 'c', demontat: 'y' },
      6: { curatat: 'g', complet: 'g', profesional: 'g', remontare: 'g', completa: 'g', adaptarile: 'g', probe: 'g', drum: 'g' },
      7: { gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'BITURBO RECONDIȚIONAT', y: 590, size: 98, col: '#4ADE80', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(74,222,128,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: '24 LUNI GARANȚIE', y: 790, size: 130, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'FĂRĂ LIMITĂ DE KM!', y: 1000, size: 110, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.volvo - .05, t1: HB - .1, y: 330, ph: [[A.volvo - .05, 'automobile', 'VOLVO XC60', 'blue'], [A.n24 - .05, 'automobile', 'VOLVO XC60 · 2.4 BITURBO', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in1 - .3, no: '0182', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'VOLVO XC60', 'c', 'automobile'], [HB + .45, 'MOTOR', '2.4 BITURBO', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.lipsa0, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'chart_down'], [A.pornire1, 'SIMPTOM', 'PORNIRE FOARTE GREA DIMINEAȚA', 'r', 'alarm_clock']] },
      { k: 'kin', t: A.grea1 - .03, dur: 1.4, txt: 'PORNEȘTE GREU!', col: '#FF3B30', y: 1100, size: 116, rot: -4 },
      // ---- biturbo: underboost → recondiționat (schemă sus)
      { k: 'schem', t0: A.in1 - .05, t1: A.unde3 - .25, top: 268, h: 400, type: 'vntBoost', title: 'SCHEMĂ · ANSAMBLUL BITURBO ȘI PRESIUNEA LUI', sub: 'CONSTATAREA', P: { bi: true },
        stepNames: ['CONSTATARE', 'EROAREA', 'REZOLVAT'],
        steps: [[A.in1 - .05, 'În urma constatării am identificat...', '', 'ok'], [A.eroare2 - .05, 'O eroare de tip underboost pe ansamblul biturbo', 'r', 'under'],
          [A.acesta2 - .05, 'Acesta a fost deja recondiționat', 'g', 'fixed']],
        sfx: [[A.underboost2, 'impact', .5], [A.recond2, 'shimmer', .45]] },
      { k: 'kin', t: A.underboost2 - .03, dur: 1.3, txt: 'UNDERBOOST', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- garanția
      { k: 'chip', t0: A.unde3 - .05, t1: A.sistemul3 - .3, y: 330, ph: [[A.unde3 - .05, 'shield', 'BITURBO RECONDIȚIONAT', 'green'], [A.garantie3 - .05, 'shield', 'GARANȚIE 24 DE LUNI', 'green'], [A.fara3 - .05, 'shield', '24 LUNI · FĂRĂ LIMITĂ DE KILOMETRI', 'green']] },
      { k: 'kin', t: A.n24b - .03, dur: 1.0, txt: '24 LUNI GARANȚIE', col: '#4ADE80', y: 1100, size: 104, rot: -3 },
      { k: 'kin', t: A.fara3 - .02, dur: 1.5, txt: 'FĂRĂ LIMITĂ DE KM', col: '#4ADE80', y: 1100, size: 100, rot: -3 },
      // ---- injecția: pompa de înaltă
      { k: 'list', t0: A.sistemul3 - .1, t1: A.sistemul5 - .3, ico: 'test_tube', title: 'SISTEMUL DE INJECȚIE',
        rows: [[A.demontat4, 'DEMONTAT COMPLET'], [A.problema4, 'PROBLEMĂ PE POMPA DE ÎNALTĂ', 'bad'], [A.recond5, 'POMPA: DEJA RECONDIȚIONATĂ']] },
      { k: 'kin', t: A.pompa4 - .03, dur: 1.6, txt: 'POMPA DE ÎNALTĂ', col: '#FF3B30', y: 1100, size: 106, rot: -4 },
      // ---- admisia
      { k: 'chip', t0: A.sistemul5 - .05, t1: A.urmand6 - .3, y: 330, ph: [[A.sistemul5 - .05, 'wrench', 'ADMISIA: URMEAZĂ A FI DEMONTATĂ', 'yellow'], [A.curatat6 - .05, 'broom', 'ȘI CURĂȚATĂ COMPLET, PROFESIONAL', 'green']] },
      // ---- externarea
      { k: 'list', t0: A.urmand6 - .1, t1: A.gata7 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare6, 'REMONTARE COMPLETĂ'], [A.adaptarile6, 'ADAPTĂRILE NECESARE'], [A.probe6, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata7 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · BITURBO ȘI INJECȚIE', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Lipsă de putere și pornire grea? Se verifică turbinele și injecția'], [SEND + 1.15, 'shield', 'Biturbo recondiționat: garanție 24 de luni, fără limită de kilometri'],
          [SEND + 1.95, 'fuel_pump', 'Pompa de înaltă cu probleme se recondiționează']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 790, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1000, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.lipsa0, a: .05 }, { k: 'punch', t: A.grea1, a: .07, sh: 12 }, { k: 'glitch', t: A.in1 - .15, d: .12 }, { k: 'flash', t: A.underboost2 - .12, a: .3 }, { k: 'punch', t: A.underboost2 - .02, a: .1, sh: 18 },
      { k: 'punch', t: A.recond2, a: .05 }, { k: 'punch', t: A.n24b, a: .07, sh: 12 }, { k: 'punch', t: A.fara3, a: .06 }, { k: 'glitch', t: A.sistemul3 - .15, d: .12 }, { k: 'punch', t: A.pompa4, a: .07, sh: 12 },
      { k: 'punch', t: A.recond5, a: .05 }, { k: 'glitch', t: A.sistemul5 - .15, d: .12 }, { k: 'glitch', t: A.urmand6 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata7, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 790, 8, 560, 1.7], [A.fara3 + .02, 540, 1100, 6, 300, .9], [A.gata7, 540, 520, 6, 330, .8]],
  };
};
