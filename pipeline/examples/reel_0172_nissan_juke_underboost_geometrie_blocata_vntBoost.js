// v2 – Reel r0172 – „Underboost? Joc foarte mărit și geometrie blocată” · Nissan Juke 1.5 dCi: lipsă de putere, eroare tip underboost a turbinei → la demontare: joc axial și radial
// foarte mărit + geometrie blocată → admisia curățată, filtrul de particule curățat, revizie completă (IMG_0172, un singur clip, fără tăieturi, 53 s)
// clip: compartimentul motor · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027): boom în trei trepte cu eroarea și cele două constatări spuse mai târziu („UNDERBOOST? / JOC FOARTE MĂRIT / ȘI GEOMETRIE BLOCATĂ!”), peste prima frază; mașina pe un chip sus.
// Schemă nouă: `vntBoost` (geometria variabilă + presiunea turbo cerută / reală), folosită de două ori (underboost, apoi geometria blocată); între ele `turboPlay` (joc axial, joc radial).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    nissan: aw(0, 'Nissan'), motorizare0: aw(0, 'motorizare'), n15: aw(0, '1.5'), dci0: aw(0, 'dCi,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'), unde0: aw(0, 'unde'),
    lipsa1: aw(1, 'lipsă'), putere1: aw(1, 'putere'), in1: aw(1, 'În'), am1: aw(1, 'am'), eroare1: aw(1, 'eroare'), underboost1: aw(1, 'underboost'),
    turbina2: aw(2, 'Turbina'), demontata2: aw(2, 'demontată'), trimisa2: aw(2, 'trimisă'), la2: aw(2, 'La'), un2: aw(2, 'un'), joc2: aw(2, 'joc'), axial2: aw(2, 'axial'), radial2: aw(2, 'radial'), marit2: aw(2, 'mărit'),
    si2c: aw(2, 'și', 2), geometrie2: aw(2, 'geometrie'), blocata2: aw(2, 'blocată.'),
    sistemul3: aw(3, 'Sistemul'), curatat3: aw(3, 'curățat'), filtrul3: aw(3, 'Filtrul'), curatat3b: aw(3, 'curățat', 1), remontat3: aw(3, 'remontat'),
    motorul4: aw(4, 'Motorul'), revizie4: aw(4, 'revizie'), iar4: aw(4, 'iar'), remontare4: aw(4, 'remontare,'), adaptari4: aw(4, 'adaptări'), probe4: aw(4, 'probe'), gata4: aw(4, 'gata'),
  };
  // HOOK: „UNDERBOOST?” (din primele cadre) → „JOC FOARTE MĂRIT” (pe „motorizare”) → „ȘI GEOMETRIE BLOCATĂ!” (pe „dCi”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.dci0 - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0172', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in1 - .1, 'DIAGNOZĂ'], [A.turbina2 - .1, 'TURBINA'], [A.sistemul3 - .1, 'LABORATOR'], [A.iar4 - .1, 'EXTERNARE']],
    tags: {
      0: { nissan: 'c', juke: 'c', 15: 'y', dci: 'c', turbo: 'g', doctor: 'g' },
      1: { lipsa: 'r', putere: 'r', constatarii: 'g', diagnozei: 'g', eroare: 'r', underboost: 'r', turbinei: 'c' },
      2: { turbina: 'c', demontata: 'y', laboratorul: 'g', verificari: 'g', joc: 'r', axial: 'r', radial: 'r', foarte: 'r', marit: 'r', geometrie: 'c', blocata: 'r' },
      3: { admisie: 'c', curatat: 'g', complet: 'g', filtrul: 'c', particule: 'c', laboratorul: 'g', remontat: 'g' },
      4: { motorul: 'c', revizie: 'g', completa: 'g', remontare: 'g', adaptari: 'g', probe: 'g', drum: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'UNDERBOOST?', y: 590, size: 170, col: '#FFD21F', from: 3.4, sh: 22, ca: 26, riser: false, bg: .9 },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'JOC FOARTE MĂRIT', y: 815, size: 124, col: '#FF3B30', from: 3.6, sh: 22, ca: 28, bg: 1, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'ȘI GEOMETRIE BLOCATĂ!', y: 1020, size: 98, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.nissan - .05, t1: HB - .1, y: 330, ph: [[A.nissan - .05, 'automobile', 'NISSAN JUKE', 'blue'], [A.n15 - .05, 'automobile', 'NISSAN JUKE · 1.5 dCi', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in1 - .3, no: '0172', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'NISSAN JUKE', 'c', 'automobile'], [HB + .45, 'MOTOR', '1.5 dCi', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.lipsa1, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'chart_down']] },
      { k: 'kin', t: A.lipsa1 - .03, dur: 1.5, txt: 'LIPSĂ DE PUTERE', col: '#FF3B30', y: 1100, size: 108, rot: -4 },
      // ---- diagnoza: eroare tip underboost (schemă sus)
      { k: 'schem', t0: A.in1 - .05, t1: A.turbina2 - .3, top: 268, h: 400, type: 'vntBoost', title: 'SCHEMĂ · TURBINA ȘI PRESIUNEA EI', sub: 'DIAGNOZA',
        stepNames: ['DIAGNOZĂ', 'EROAREA'],
        steps: [[A.in1 - .05, 'În urma constatării și a diagnozei...', '', 'ok'], [A.eroare1 - .05, 'O eroare tip underboost a turbinei', 'r', 'under']],
        sfx: [[A.underboost1, 'impact', .5]] },
      { k: 'kin', t: A.underboost1 - .03, dur: 1.5, txt: 'UNDERBOOST', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- turbina la laborator
      { k: 'chip', t0: A.turbina2 - .05, t1: A.la2 - .3, y: 330, ph: [[A.turbina2 - .05, 'wrench', 'TURBINA: DEMONTATĂ', 'yellow'], [A.trimisa2 - .05, 'test_tube', 'TRIMISĂ ÎN LABORATORUL NOSTRU', 'blue']] },
      // ---- la demontare: joc axial și radial foarte mărit
      { k: 'schem', t0: A.la2 - .05, t1: A.si2c - .22, top: 268, h: 420, type: 'turboPlay', title: 'SCHEMĂ · AXUL TURBINEI', sub: 'LA DEMONTARE',
        stepNames: ['CONSTATARE', 'DEFECT 1', 'DEFECT 2'],
        steps: [[A.la2 - .05, 'La demontare s-a identificat...', '', 0], [A.un2 - .05, 'Un joc axial...', 'r', 1], [A.radial2 - .05, '...și radial foarte mărit', 'r', 2]] },
      // ---- și o geometrie blocată
      { k: 'schem', t0: A.si2c - .02, t1: A.sistemul3 - .3, top: 268, h: 400, type: 'vntBoost', title: 'SCHEMĂ · TURBINA ȘI PRESIUNEA EI', sub: 'LA DEMONTARE',
        stepNames: ['DEFECT 3'], steps: [[A.si2c - .02, 'Și o geometrie blocată', 'r', 'stuck']], sfx: [[A.blocata2, 'impact', .5]] },
      { k: 'kin', t: A.blocata2 - .03, dur: 1.4, txt: 'BLOCATĂ!', col: '#FF3B30', y: 1100, size: 170, rot: -4 },
      // ---- admisia, filtrul de particule
      { k: 'list', t0: A.sistemul3 - .1, t1: A.motorul4 - .3, ico: 'test_tube', title: 'ÎN LABORATORUL TURBO DOCTOR',
        rows: [[A.curatat3, 'ADMISIA: CURĂȚATĂ COMPLET'], [A.curatat3b, 'FILTRUL DE PARTICULE: DEJA CURĂȚAT'], [A.remontat3, 'DPF: REMONTAT PE MAȘINĂ']] },
      { k: 'chip', t0: A.motorul4 - .05, t1: A.iar4 - .3, y: 330, ph: [[A.motorul4 - .05, 'oil_drum', 'MOTORUL: REVIZIE COMPLETĂ', 'green']] },
      // ---- externarea
      { k: 'list', t0: A.iar4 - .1, t1: A.gata4 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare4, 'REMONTARE'], [A.adaptari4, 'ADAPTĂRI NECESARE'], [A.probe4, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata4 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · TURBINĂ', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Lipsă de putere și eroare underboost? Se verifică turbina'], [SEND + 1.15, 'gear', 'Joc mărit pe ax sau geometrie blocată: turbina merge în laborator'],
          [SEND + 1.95, 'broom', 'Se curăță și admisia și filtrul de particule, apoi revizie completă']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .6 }, { k: 'punch', t: B1, a: .12, sh: 24 }, { k: 'shock', t: B1 + .01, x: 540, y: 590, r: 640, n: 1, col: '#FFD21F' },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 815, r: 760, n: 2, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1020, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.lipsa1, a: .07, sh: 12 }, { k: 'glitch', t: A.in1 - .15, d: .12 }, { k: 'flash', t: A.underboost1 - .12, a: .3 }, { k: 'punch', t: A.underboost1 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.turbina2 - .15, d: .12 }, { k: 'glitch', t: A.la2 - .15, d: .12 }, { k: 'punch', t: A.axial2, a: .06 }, { k: 'punch', t: A.radial2, a: .06 },
      { k: 'flash', t: A.blocata2 - .12, a: .3 }, { k: 'punch', t: A.blocata2 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.sistemul3 - .15, d: .12 }, { k: 'punch', t: A.curatat3b, a: .05 }, { k: 'glitch', t: A.motorul4 - .15, d: .12 }, { k: 'glitch', t: A.iar4 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata4, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 815, 8, 560, 1.7], [A.blocata2 + .02, 540, 1100, 6, 300, .9], [A.gata4, 540, 520, 6, 330, .8]],
  };
};
