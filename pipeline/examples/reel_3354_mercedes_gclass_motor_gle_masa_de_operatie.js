// v2 – Reel r3354 – „Mercedes G-Class pe elevator, motor 2.0 de Mercedes pe masa de operație” (IMG_3354 + IMG_3355, 2 clipuri în ordinea filmării, fără tăieturi, 14.12.2026)
// clipuri: 0 IMG_3354 (0–1.5 G-Class pe elevator · 1.5–13 motorul vechi de GLE, dezmembrat, pe masă · 15–41 motorul din dezmembrări pe stand; fără fețe, vocea din spatele camerei)
//          42.37 IMG_3355 (selfie filmat de aproape, mergând prin hală: părul urcă până la y ≈ 190, bărbia coboară până la y ≈ 1265)
// placa G-Class-ului din spatele lui (42.37–43.1, marginea stângă) e estompată înainte de new_reel.sh (tools/plates/plates.py).
// Hook: titlu boom pe prima frază, în două părți: „MERCEDES G-CLASS / PE ELEVATOR” cât se vede mașina, apoi „MOTOR 2.0 DE MERCEDES / PE MASA DE / OPERAȚIE!” peste motor,
//       sus, ca piesele de pe masă (jumătatea de jos) să rămână la vedere. Fără CTA pe imagine (25.10).
// Clipul 1: bara `band` „MERCEDES ÎN SERVICE” în locul barei de etape, fișa pacientului, ștampila TRANSPLANT, planul de lucru (`pipe`) pe ce enumeră.
// Clipul 2 (selfie de aproape): doar chip-uri deasupra capului (y 236) și cifra „70–80%” sus; fără bara de etape, fără `kin` sub bărbie, subtitrările la 1340. Fără Rețetă (se termină pe selfie).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    acesta: aw(1, 'Acesta'), gle1: aw(1, 'GLE'), nu1: aw(1, 'nu'), reparat1: aw(1, 'reparat'),
    avem: aw(2, 'Avem'), alt2: aw(2, 'alt'), deoarece: aw(2, 'deoarece'), motorul2: aw(2, 'motorul'), complet2: aw(2, 'complet'),
    urmeaza: aw(2, 'Urmează'), echiparea: aw(2, 'echiparea'),
    montajul: aw(3, 'montajul'), admisie: aw(3, 'admisie'), curatat: aw(3, 'curățat'),
    turbinele: aw(4, 'turbinele'), recond4: aw(4, 'recondiționate'), garantia: aw(4, 'garanția'), gle4: aw(4, 'GLE'),
    o5: aw(5, 'o'), suntem: aw(5, 'suntem'), dar: aw(5, 'dar'), ci: aw(5, 'ci'), la5: aw(5, 'La'), cu5: aw(5, 'cu'), atunci: aw(5, 'atunci'),
    va5: aw(5, 'vă'), daca5: aw(5, 'dacă'),
    sau: aw(6, 'sau'), n7080: aw(6, '70-80%'), motoare: aw(6, 'motoare'), turbine: aw(6, 'turbine'), injectoare: aw(6, 'injectoare'), dpf: aw(6, 'DPF'),
    rezolvate: aw(6, 'rezolvate'), readuse: aw(6, 'readuse'), la6: aw(6, 'la', 1), in6b: aw(6, 'În', 1), trebuie6: aw(6, 'trebuie', 1),
  };
  const CLIP = [0, 42.367];
  // HOOK: momentele sunt începuturile de cuvânt din anvelopa vocii („Mercedes” .05 · „pe elevator” 1.08 · „Motor” 2.44 · „pe masa” 4.62 · „operație” 5.07)
  const B1 = .12, B2 = 1.08, P1 = 2.3, B3 = 2.44, B4 = 4.62, B5 = 5.07, HB = A.acesta - .12;
  return {
    hook: { tag: 'MERCEDES ÎN SERVICE · CAZ #3354', end: HB },
    hideCap: [[0, HB - .05]],
    stages: null,
    capTop: 1340,
    tags: {
      1: { gle: 'c', nu: 'r', orice: 'r', merita: 'r', reparat: 'r' },
      2: { alt: 'g', dezmembrari: 'y', vechi: 'r', complet: 'r', distrus: 'r', echiparea: 'g', componentele: 'c' },
      3: { montajul: 'g', admisie: 'c', evacuare: 'c', curatat: 'g' },
      4: { turbinele: 'c', reconditionate: 'g', garantia: 'g', toata: 'g', lucrarea: 'g', gle: 'c', 2021: 'y' },
      5: { specializata: 'g', reconditionare: 'g', nu: 'r', carpeasca: 'r', orice: 'r', dimpotriva: 'y', turbo: 'g', doctor: 'g', reconditionam: 'g', profesional: 'g',
        garantie: 'g', adevarat: 'y', piesa: 'c', refacuta: 'g' },
      6: { schimbata: 'r', 7080: 'y', motoare: 'c', turbine: 'c', injectoare: 'c', dpf: 'c', rezolvate: 'g', readuse: 'g', viata: 'g', cost: 'g', bun: 'g', alta: 'y', componenta: 'c' },
    },
    items: [
      // ---- hook, partea 1: G-Class-ul pe elevator
      { k: 'boom', t: B1, dur: P1 - B1, txt: 'MERCEDES G-CLASS', y: 400, size: 116, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, cg: 0, gg: 0, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: P1 - B2, txt: 'PE ELEVATOR', y: 562, size: 156, col: '#FFD21F', from: 3.4, sh: 20, ca: 24, riser: false, cg: 0, gg: 0, bg: .85 },
      // ---- hook, partea 2: motorul pe masa de operație
      { k: 'boom', t: B3, dur: HB - B3, txt: 'MOTOR 2.0 DE MERCEDES', y: 372, size: 98, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, cg: 0, gg: 0, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B4, dur: HB - B4, txt: 'PE MASA DE', y: 506, size: 118, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, cg: 0, gg: 0, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'boom', t: B5, dur: HB - B5, txt: 'OPERAȚIE!', y: 694, size: 200, col: '#FF3B30', from: 3.8, sh: 24, ca: 30, riser: false, cg: 0, gg: 0, bg: 1, glow: 'rgba(255,75,75,.6)' },
      // ---- clipul 1: bara de sus în locul barei de etape
      { k: 'band', t0: HB, t1: CLIP[1] - .005, y: 222, w: 980, h: 76, kicker: 'MERCEDES ÎN SERVICE',
        ph: [[HB, 'GLE · MOTOR 2.0', 'DIAGNOSTIC'], [A.avem - .1, 'GLE · MOTOR 2.0', 'ALT MOTOR'], [A.urmeaza - .1, 'GLE · MOTOR 2.0', 'PLAN DE LUCRU'], [A.garantia - .1, 'GLE · MOTOR 2.0', 'GARANȚIE'], [A.gle4 - .05, 'GLE 2021 · MOTOR 2.0', 'GARANȚIE']] },
      // ---- fișa pacientului: motorul vechi
      { k: 'file', t0: HB + .02, t1: A.avem - .3, no: '3354', ecg: 'crit', rows: [[A.gle1, 'PACIENT', 'MERCEDES GLE', 'c', 'automobile'], [A.gle1 + .45, 'MOTOR', '2.0', 'y', 'svc_motor'],
        [A.nu1, 'VERDICT', 'NU MAI MERITĂ REPARAT', 'r', 'warning']] },
      // ---- alt motor, din dezmembrări
      { k: 'chip', t0: A.avem - .05, t1: A.urmeaza - .3, y: 330, ph: [[A.avem - .05, 'svc_motor', 'ALT MOTOR, DIN DEZMEMBRĂRI', 'green'], [A.motorul2 - .05, 'warning', 'MOTORUL VECHI', 'red']] },
      { k: 'stamp', t: A.alt2 + .2, t1: A.deoarece - .25, txt: 'TRANSPLANT', y: 480, col: 'green', s: .85, rot: -7 },
      { k: 'kin', t: A.complet2 - .02, dur: 1.15, txt: 'COMPLET DISTRUS!', col: '#FF3B30', y: 1090, size: 112, rot: -4 },
      // ---- planul de lucru: pașii se aprind pe ce enumeră
      { k: 'pipe', t0: A.urmeaza - .1, t1: A.garantia - .35, ico: 'hammer_and_wrench', title: 'PLANUL DE LUCRU · MERCEDES GLE',
        steps: [[A.echiparea, 'nutbolt', 'ECHIPARE<br>MOTOR'], [A.montajul, 'wrench', 'MONTAJ<br>PE MAȘINĂ'], [A.admisie, 'broom', 'ADMISIE +<br>EVACUARE'], [A.turbinele, 'svc_turbo', 'TURBINE']] },
      { k: 'kin', t: A.curatat - .02, dur: 1.0, txt: 'CURĂȚAT', col: '#4ADE80', y: 1090, size: 130, rot: -4 },
      { k: 'kin', t: A.recond4 - .02, dur: 1.15, txt: 'RECONDIȚIONATE', col: '#4ADE80', y: 1090, size: 112, rot: -4 },
      { k: 'kin', t: A.garantia - .02, dur: 1.3, txt: 'GARANȚIE', col: '#FFD21F', y: 1090, size: 150, rot: -4 },
      { k: 'chip', t0: A.garantia - .05, t1: CLIP[1] - .25, y: 330, ph: [[A.garantia - .05, 'shield', 'GARANȚIE PENTRU TOATĂ LUCRAREA', 'green'], [A.gle4 - .05, 'automobile', 'MERCEDES GLE 2021', 'blue']] },
      // ---- clipul 2 (selfie de aproape): chip-uri deasupra capului
      { k: 'chip', t0: A.o5 - .05, t1: A.la5 - .3, y: 236, ph: [[A.o5 - .05, 'speech_balloon', 'O SĂ O TOT REPETĂM:', 'yellow'], [A.suntem - .05, 'hammer_and_wrench', 'FIRMĂ SPECIALIZATĂ ÎN RECONDIȚIONARE', 'blue'],
        [A.dar - .05, 'cross_mark', 'NU CÂRPIM ORICE', 'red'], [A.ci - .05, 'pointing_right', 'CI DIMPOTRIVĂ!', 'yellow']] },
      { k: 'chip', t0: A.la5 - .05, t1: A.atunci - .3, y: 236, ph: [[A.la5 - .05, 'check_mark_button', 'RECONDIȚIONĂM PROFESIONAL', 'green'], [A.cu5 - .05, 'shield', 'PROFESIONAL, CU GARANȚIE', 'green']] },
      { k: 'chip', t0: A.atunci - .05, t1: A.n7080 - .3, y: 236, ph: [[A.atunci - .05, 'round_pushpin', 'CÂND AJUNGEȚI LA NOI', 'blue'], [A.va5 - .05, 'speech_balloon', 'VĂ SPUNEM CU ADEVĂRAT:', 'blue'],
        [A.daca5 - .05, 'wrench', 'PIESA MAI POATE FI REFĂCUTĂ?', 'green'], [A.sau - .05, 'warning', 'SAU TREBUIE SCHIMBATĂ CU TOTUL?', 'yellow']] },
      { k: 'kin', t: A.n7080 - .02, dur: 1.45, txt: '70–80% DIN CAZURI', col: '#FFD21F', y: 214, size: 108, rot: -3 },   // sus, deasupra capului
      { k: 'chip', t0: A.motoare - .05, t1: A.in6b - .3, y: 236, ph: [[A.motoare - .05, 'svc_motor', 'MOTOARE', 'blue'], [A.turbine - .05, 'svc_turbo', 'MOTOARE · TURBINE', 'blue'],
        [A.injectoare - .05, 'svc_injector', 'MOTOARE · TURBINE · INJECTOARE', 'blue'], [A.dpf - .05, 'svc_dpf', 'MOTOARE · TURBINE · INJECTOARE · DPF', 'blue'],
        [A.rezolvate - .05, 'check_mark_button', 'POT FI REZOLVATE', 'green'], [A.readuse - .05, 'sparkles', 'READUSE LA VIAȚĂ', 'green'], [A.la6 - .05, 'money_bag', 'LA UN COST FOARTE BUN', 'green']] },
      { k: 'chip', t0: A.in6b - .05, t1: SEND - .2, y: 236, ph: [[A.in6b - .05, 'warning', 'ÎN ALTE CAZURI...', 'yellow'], [A.trebuie6 - .05, 'package', 'ALTĂ COMPONENTĂ CU TOTUL', 'yellow']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .55 }, { k: 'punch', t: B2, a: .12, sh: 24 }, { k: 'shock', t: B2 + .01, x: 540, y: 562, r: 600, n: 1, col: '#FFD21F' },
      { k: 'glitch', t: P1 - .04, d: .14 },
      { k: 'flash', t: B3 - .11, a: .35 }, { k: 'punch', t: B3, a: .07, sh: 14 },
      { k: 'punch', t: B4, a: .06, sh: 12 },
      { k: 'flash', t: B5 - .11, a: .75 }, { k: 'punch', t: B5, a: .16, sh: 34 }, { k: 'glitch', t: B5, d: .2 }, { k: 'shock', t: B5 + .01, x: 540, y: 694, r: 760, n: 2, col: '#FF4B4B' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.nu1, a: .04 }, { k: 'glitch', t: A.avem - .15, d: .12 }, { k: 'punch', t: A.complet2, a: .05 }, { k: 'glitch', t: A.urmeaza - .15, d: .12 },
      { k: 'punch', t: A.garantia, a: .05 }, { k: 'glitch', t: CLIP[1] - .04, d: .14 }, { k: 'punch', t: A.n7080, a: .05 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [CLIP[1] - .08, 'whoosh', .5]],
    bursts: [[B2 + .04, 540, 562, 8, 520, 1.5]],
  };
};
