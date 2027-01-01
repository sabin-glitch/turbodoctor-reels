// v2 – Reel r0192 – „Lipsă de putere? DPF topit și ulei în admisie” · Nissan Qashqai 1.6 dCi: problemă pe turbină și pe admisie (foarte mult ulei), DPF cu monolitul ceramic topit
// → turbina la laborator, admisia curățată profesional, capac culbutori + filtru epurator înlocuite (IMG_0192, un singur clip, fără tăieturi, 64 s)
// clip: compartimentul motor tot timpul (21–27 traseul de evacuare demontat, 36–42 turbina, 51–54 capacul motorului) · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027, „hook puternic, luat din ce spune videoclipul”): boom în trei trepte cu simptomul și cele două constatări spuse mai târziu
// („LIPSĂ DE PUTERE? / DPF TOPIT / ȘI ULEI ÎN ADMISIE!”), peste prima frază (mașina și unitatea); mașina pe un chip sus.
// Schemă nouă: `oilIntake` (filtru aer › turbină › admisie › motor, capacul culbutori cu filtrul epurator, DPF-ul), folosită de două ori: constatarea, reparația.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    nissan: aw(0, 'Nissan'), motorizare0: aw(0, 'motorizare'), n16: aw(0, '1.6'), dci0: aw(0, 'dCi,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'),
    probleme1: aw(1, 'probleme'), admisie1: aw(1, 'admisie'), unde1: aw(1, 'unde'), lipsa1: aw(1, 'lipsă'), putere1: aw(1, 'putere'),
    in2: aw(2, 'În'), problema2: aw(2, 'problemă'), turbina2: aw(2, 'turbină'), si2: aw(2, 'și'), admisie2: aw(2, 'admisie:'),
    foarte3: aw(3, 'foarte'), ulei3: aw(3, 'ulei.'), dpf3: aw(3, 'DPF-ul'), inlocuit3: aw(3, 'înlocuit,'), monolitul3: aw(3, 'monolitul'), topit3: aw(3, 'topit.'),
    turbina4: aw(4, 'Turbina'), demontata4: aw(4, 'demontată'), laboratorul4: aw(4, 'laboratorul'),
    sistemul5: aw(5, 'Sistemul'), curatat5: aw(5, 'curățat'), capacul5: aw(5, 'Capacul'), epurator5: aw(5, 'epurator'), inlocuit5: aw(5, 'înlocuit.'),
    urmand6: aw(6, 'Urmând'), remontare6: aw(6, 'remontare'), adaptari6: aw(6, 'adaptări'), probe6: aw(6, 'probe'), gata6: aw(6, 'gata'),
  };
  // HOOK: „LIPSĂ DE PUTERE?” (din primele cadre) → „DPF TOPIT” (impactul mare, pe „motorizare”) → „ȘI ULEI ÎN ADMISIE!” (pe „dCi”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.dci0 - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0192', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in2 - .1, 'CONSTATARE'], [A.turbina4 - .1, 'REPARAȚIA'], [A.urmand6 - .1, 'EXTERNARE']],
    tags: {
      0: { nissan: 'c', qashqai: 'c', 16: 'y', dci: 'c', turbo: 'g', doctor: 'g' },
      1: { probleme: 'r', admisie: 'c', evacuare: 'c', lipsa: 'r', putere: 'r' },
      2: { problema: 'r', turbina: 'c', admisie: 'c' },
      3: { foarte: 'r', mult: 'r', ulei: 'r', dpful: 'c', inlocuit: 'y', monolitul: 'c', ceramic: 'c', topit: 'r' },
      4: { turbina: 'c', demontata: 'y', laboratorul: 'g', verificari: 'g' },
      5: { admisie: 'c', demontat: 'y', curatat: 'g', profesional: 'g', capacul: 'c', culbutori: 'c', filtrul: 'c', epurator: 'c', inlocuit: 'g' },
      6: { remontare: 'g', completa: 'g', adaptari: 'g', probe: 'g', drum: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'LIPSĂ DE PUTERE?', y: 590, size: 118, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'DPF TOPIT', y: 805, size: 196, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'ȘI ULEI ÎN ADMISIE!', y: 1040, size: 106, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.nissan - .05, t1: HB - .1, y: 330, ph: [[A.nissan - .05, 'automobile', 'NISSAN QASHQAI', 'blue'], [A.n16 - .05, 'automobile', 'NISSAN QASHQAI · 1.6 dCi', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in2 - .3, no: '0192', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'NISSAN QASHQAI', 'c', 'automobile'], [HB + .45, 'MOTOR', '1.6 dCi', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.probleme1, 'PROBLEME', 'ADMISIE ȘI EVACUARE', 'r', 'warning'], [A.lipsa1, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'chart_down']] },
      { k: 'kin', t: A.lipsa1 - .03, dur: 1.5, txt: 'LIPSĂ DE PUTERE', col: '#FF3B30', y: 1100, size: 108, rot: -4 },
      // ---- constatarea: turbina, uleiul din admisie, DPF-ul topit (schemă sus)
      { k: 'schem', t0: A.in2 - .05, t1: A.turbina4 - .3, top: 268, h: 400, type: 'oilIntake', title: 'SCHEMĂ · TRASEUL AERULUI ȘI AL GAZELOR', sub: 'CONSTATAREA',
        stepNames: ['CONSTATARE', 'TURBINA', 'ADMISIA', 'DPF'],
        steps: [[A.in2 - .05, 'În urma constatării...', '', 'ok'], [A.problema2 - .05, 'O problemă pe partea de turbină', 'r', 'turbo'],
          [A.si2 - .05, 'Și pe partea de admisie: foarte mult ulei', 'r', 'oil'], [A.dpf3 - .05, 'DPF-ul va fi înlocuit: monolitul ceramic este topit', 'r', 'dpf']],
        sfx: [[A.topit3, 'impact', .5]] },
      { k: 'kin', t: A.foarte3 - .03, dur: 1.7, txt: 'FOARTE MULT ULEI', col: '#FFB020', y: 1100, size: 102, rot: -4 },
      { k: 'kin', t: A.topit3 - .03, dur: 1.5, txt: 'TOPIT!', col: '#FF3B30', y: 1100, size: 190, rot: -4 },
      // ---- reparația: turbina la laborator, admisia curățată, capac culbutori + filtru epurator
      { k: 'schem', t0: A.turbina4 - .05, t1: A.urmand6 - .3, top: 268, h: 400, type: 'oilIntake', title: 'SCHEMĂ · TRASEUL AERULUI ȘI AL GAZELOR', sub: 'REPARAȚIA',
        stepNames: ['TURBINA', 'ADMISIA', 'CAPACUL'],
        steps: [[A.turbina4 - .05, 'Turbina: demontată și trimisă în laboratorul nostru', 'y', 'lab'], [A.sistemul5 - .05, 'Admisia: demontată complet și curățată profesional', 'g', 'clean'],
          [A.capacul5 - .05, 'Capacul culbutori, împreună cu filtrul epurator, va fi înlocuit', 'g', 'cover']],
        sfx: [[A.curatat5, 'shimmer', .4], [A.inlocuit5, 'shimmer', .45]] },
      // ---- externarea
      { k: 'list', t0: A.urmand6 - .1, t1: A.gata6 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare6, 'REMONTARE COMPLETĂ'], [A.adaptari6, 'ADAPTĂRI NECESARE'], [A.probe6, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata6 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · ADMISIE ȘI EVACUARE', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Lipsă de putere? Se verifică turbina, admisia și DPF-ul'], [SEND + 1.15, 'droplet', 'Mult ulei în admisie: curățare profesională și filtru epurator nou'],
          [SEND + 1.95, 'fire', 'Monolit ceramic topit? DPF-ul trebuie înlocuit']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 805, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1040, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.lipsa1, a: .07, sh: 12 }, { k: 'glitch', t: A.in2 - .15, d: .12 }, { k: 'punch', t: A.turbina2, a: .05 }, { k: 'punch', t: A.foarte3, a: .07, sh: 12 },
      { k: 'flash', t: A.topit3 - .12, a: .3 }, { k: 'punch', t: A.topit3 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.turbina4 - .15, d: .12 }, { k: 'punch', t: A.curatat5, a: .05 }, { k: 'punch', t: A.inlocuit5, a: .05 }, { k: 'glitch', t: A.urmand6 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata6, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 805, 8, 560, 1.7], [A.topit3 + .02, 540, 1100, 6, 300, .9], [A.gata6, 540, 520, 6, 330, .8]],
  };
};
