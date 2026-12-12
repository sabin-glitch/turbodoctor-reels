    const HE = upto(aw(0, 'nu'), 1.3);
    return { stk: 'warning', tag: 'DE CRĂCIUN · MARTORI ÎN BORD', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'BECURILE DE CRĂCIUN', y: 1085, size: 96, sparks: true }, { t: aw(0, 'brad') - .03, end: HE, txt: 'ÎN BRAD,', y: 1200, size: 118, col: '#4ADE80' },
        { t: aw(0, 'nu') - .03, end: HE, txt: 'NU ÎN BORD!', y: 1335, size: 150, col: '#FF4B4B', big: true }],
      stages: [[HE + .3, 'MARTORUL'], [aw(3, 'Urmează') - .05, 'VERIFICAREA'], [aw(5, 'Contactează') - .05, 'AVERTIZAREA']],
      tags: { 2: { martor: 'r', decoratiune: 'y' }, 3: { verifica: 'g' }, 4: { importanta: 'r' }, 5: { avertizari: 'r' } },
      items: [ KIN(aw(1, 'bradul'), 'BRADUL APRINS?', { size: 128, y: 1180, dur: 1.5 }),
        { k: 'file', t0: Math.max(prevCut(aw(2, 'martor')) + .12, aw(2, 'Nu') - .1), t1: stop(aw(2, 'martor')), top: 800, ecg: 'crit', rows: [[aw(2, 'Nu'), 'PACIENT', 'MAȘINA TA', '', 'automobile'],
          [aw(2, 'martor') - .04, 'SIMPTOM', 'MARTOR NOU ÎN BORD', 'r', 'warning'], [aw(2, 'decorațiune') - .04, 'NU ESTE', 'DECORAȚIUNE DE SEZON', 'y', 'stethoscope']] },
        { k: 'list', t0: Math.max(prevCut(aw(3, 'indicațiile')) + .1, aw(3, 'Urmează') - .1), t1: ew(3, 'problema') + .3, top: 1005, ico: 'wrench', title: 'CE FACI', w: 680,
          rows: [[aw(3, 'indicațiile') - .04, 'URMEZI INDICAȚIILE MAȘINII'], [aw(3, 'verifică') - .04, 'VERIFICI PROBLEMA']] },
        { k: 'stamp', t: aw(4, 'importantă'), t1: stop(aw(4, 'importantă')), txt: 'IMPORTANT', col: 'red', x: 540, y: 1130, s: .6, rot: -7 } ] };
