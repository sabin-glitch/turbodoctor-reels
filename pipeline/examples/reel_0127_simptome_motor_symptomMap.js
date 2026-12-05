// v2 – Reel r0127 – „Consum de ulei, lipsă de compresie, presiunea de ulei, lipsă de putere, sunet metalic la pornire? Te putem ajuta” (IMG_0127, un singur clip, fără tăieturi, 36 s)
// clip: 0–4 un piston · 4–10 cuzineții și pistolul pneumatic · 10–19 chiulasa · 19–24 piesele pe banc · 24–27 blocul cu arborele cotit · 27–36 motorul pe stand · fără fețe
// Hook: titlu boom în trei trepte pe primele simptome („CONSUM DE ULEI / SAU LIPSĂ DE COMPRESIE / LA MOTORUL TĂU?”). Fără CTA pe imagine (25.10):
// îndemnul lui de la final („te așteptăm… diagnosticare gratuită”) rămâne doar cu subtitrări.
// Schemă nouă: `symptomMap` (motorul la mijloc, simptomele se aprind în jur pe măsură ce le spune, apoi „diagnoză” la mijloc, totul verde).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    consum0: aw(0, 'Consum'), lipsa0: aw(0, 'lipsă'), compresie0: aw(0, 'compresie'), asupra0: aw(0, 'asupra'), motorului0: aw(0, 'motorului'), sau0b: aw(0, 'sau', 1), presiunea0: aw(0, 'presiunea'),
    asupra1: aw(1, 'asupra'), lipsa1: aw(1, 'lipsă'), sunet1: aw(1, 'sunet'), metalic1: aw(1, 'metalic'),
    pornire2: aw(2, 'pornire,'), dimineata2: aw(2, 'dimineața'), rece2: aw(2, 'rece?'), noi2: aw(2, 'Noi'), diagnoza2: aw(2, 'diagnoză,'), constatare2: aw(2, 'constatare,'),
    remedierea3: aw(3, 'remedierea'), daca3: aw(3, 'Dacă'), simptomele3: aw(3, 'simptomele'),
    te4: aw(4, 'te'), diagnosticare4: aw(4, 'diagnosticare'),
  };
  // HOOK: „CONSUM DE ULEI” (impactul mare) → „SAU LIPSĂ DE COMPRESIE” → „LA MOTORUL TĂU?”
  const B1 = .12, B2 = A.lipsa0 - .06, B3 = A.motorului0 - .03, HB = A.sau0b - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · SIMPTOME MOTOR', end: HB },
    hideCap: [[0, HB - .05]],
    stages: null,
    tags: {
      0: { consum: 'r', ulei: 'r', lipsa: 'r', compresie: 'r', motorului: 'c', probleme: 'r', presiunea: 'r' },
      1: { lipsa: 'r', putere: 'r', motorului: 'c', sunet: 'r', metalic: 'r' },
      2: { pornire: 'r', dimineata: 'y', rece: 'y', diagnoza: 'g', constatare: 'g' },
      3: { remedierea: 'g', tuturor: 'g', problemelor: 'g', simptomele: 'y' },
      4: { turbo: 'g', doctor: 'g', diagnosticare: 'g', gratuita: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'CONSUM DE ULEI', y: 650, size: 150, col: '#FFB020', from: 3.8, sh: 24, ca: 30, bg: 1, glow: 'rgba(255,176,32,.6)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'SAU LIPSĂ DE COMPRESIE', y: 870, size: 96, col: '#FF3B30', from: 2.8, sh: 16, ca: 20, riser: false, bg: .75, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'LA MOTORUL TĂU?', y: 1060, size: 124, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      // ---- harta simptomelor (schemă sus): se aprind pe ce spune, apoi „diagnoză” la mijloc
      { k: 'schem', t0: HB + .02, t1: A.daca3 - .3, top: 268, h: 420, type: 'symptomMap', title: 'SCHEMĂ · SIMPTOMELE MOTORULUI', sub: 'LE AI?',
        P: { h: 420, items: [[HB + .1, 'CONSUM DE ULEI', 'oil_drum'], [HB + .3, 'LIPSĂ DE COMPRESIE', 'counter'], [A.presiunea0, 'PRESIUNE DE ULEI', 'droplet'],
          [A.lipsa1, 'LIPSĂ DE PUTERE', 'chart_down'], [A.sunet1, 'SUNET METALIC', 'bell', 'LA PORNIRE']], sub2: [A.dimineata2, 4, 'DIMINEAȚA, LA RECE'], dx: [A.diagnoza2, 'DIAGNOZĂ'] },
        stepNames: ['SIMPTOM', 'SIMPTOM', 'SIMPTOM', 'SIMPTOM', 'SOLUȚIA', 'SOLUȚIA'],
        steps: [[HB + .02, 'Consum de ulei sau lipsă de compresie', 'y'], [A.presiunea0 - .05, 'Probleme cu presiunea de ulei', 'y'], [A.lipsa1 - .05, 'Lipsă de putere', 'y'],
          [A.sunet1 - .05, 'Sunet metalic la pornire, dimineața la rece', 'y'], [A.noi2 - .05, 'Diagnoză, constatare', 'g'], [A.remedierea3 - .05, 'Remedierea tuturor problemelor', 'g']],
        sfx: [[A.presiunea0, 'pop', .5], [A.lipsa1, 'pop', .5], [A.sunet1, 'pop', .5], [A.diagnoza2, 'shimmer', .5]] },
      { k: 'kin', t: A.metalic1 - .03, dur: 1.4, txt: 'SUNET METALIC!', col: '#FF3B30', y: 1100, size: 130, rot: -4 },
      { k: 'kin', t: A.dimineata2 - .03, dur: 1.2, txt: 'DIMINEAȚA, LA RECE', col: '#62D8FF', y: 1100, size: 104, rot: -4 },
      // ---- întrebarea lui (fără grafică de îndemn peste „te așteptăm…”)
      { k: 'chip', t0: A.daca3 - .05, t1: A.te4 - .3, y: 330, ph: [[A.daca3 - .05, 'thinking_face', 'AI UNUL DINTRE SIMPTOME?', 'yellow']] },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'oil_drum', 'Consumă ulei? Nu doar completa: află de unde vine'], [SEND + 1.15, 'bell', 'Sunet metalic la pornire, la rece: nu-l ignora'],
          [SEND + 1.95, 'stethoscope', 'Mai multe simptome odată? Diagnoza arată cauza comună']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .75 }, { k: 'punch', t: B1, a: .16, sh: 34 }, { k: 'glitch', t: B1, d: .2 }, { k: 'shock', t: B1 + .01, x: 540, y: 650, r: 760, n: 2, col: '#FFB020' },
      { k: 'flash', t: B2 - .11, a: .5 }, { k: 'punch', t: B2, a: .1, sh: 20 }, { k: 'shock', t: B2 + .01, x: 540, y: 870, r: 560, n: 1, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .4 }, { k: 'punch', t: B3, a: .08, sh: 16 },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.presiunea0, a: .05 }, { k: 'punch', t: A.lipsa1, a: .05 }, { k: 'flash', t: A.metalic1 - .12, a: .3 }, { k: 'punch', t: A.metalic1 - .02, a: .09, sh: 16 },
      { k: 'punch', t: A.dimineata2, a: .05 }, { k: 'glitch', t: A.noi2 - .15, d: .12 }, { k: 'punch', t: A.diagnoza2, a: .06 }, { k: 'glitch', t: A.daca3 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6]],
    bursts: [[B1 + .04, 540, 650, 8, 560, 1.7], [A.metalic1 + .02, 540, 1100, 6, 300, .9], [A.diagnoza2 + .05, 540, 520, 6, 330, .8]],
  };
};
