    const HE = upto(aw(0, 'dimineața'), 1.3);
    return { stk: 'cold_face', tag: 'ANALIZĂ TEHNICĂ · ZGOMOT LA RECE', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'SE AUDE DOAR', y: 1120, size: 118, sparks: true }, { t: aw(0, 'dimineața') - .03, end: HE, txt: 'DIMINEAȚA', y: 1270, size: 160, col: RED, big: true }],
      stages: [[aw(1, 'Acum') - .05, 'SEZONUL RECE'], [aw(2, 'Dacă') - .05, 'DIAGNOSTICUL'], [aw(3, 'Uneori') - .05, 'ASCULTAREA'], [aw(5, 'Programează') - .05, 'CONSTATAREA']],
      tags: { 1: { rece: 'c', sunete: 'r' }, 2: { zgomot: 'r', greu: 'r' }, 3: { rece: 'c' }, 4: { nu: 'r', suficienta: 'r' }, 5: { constatare: 'g', rece: 'c' } },
      items: [ KIN(aw(1, 'tot'), 'TOT FELUL DE SUNETE', { size: 96, y: 1180, dur: 1.2 }),
        FILE(aw(2, 'Dacă'), ['MOTOR LA RECE', f(2, 'zgomot', 'SIMPTOM', 'ZGOMOT NOU LA RECE'), f(2, 'greu', 'DIAGNOSTIC', 'MAI GREU DE PUS', 'y', 'stethoscope')]),
        LIST(aw(3, 'Uneori'), 'DE CE AVEM NEVOIE', [r(3, 'zi', 'O ZI, DOUĂ'), r(3, 'asculta', 'ASCULTĂM MAȘINA DIMINEAȚA'), r(3, 'pornirea', 'LA PORNIREA LA RECE')], ew(3, 'rece') + .1, { w: 680 }),
        STAMP(aw(4, 'suficientă'), 'NU E SUFICIENTĂ'),
        KIN(aw(5, 'rece'), 'APARE LA RECE', { size: 120, y: 1180, col: '#62D8FF', dur: 1.2 }) ] };
