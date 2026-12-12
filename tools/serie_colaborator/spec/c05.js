    const HE = upto(aw(2, 'La'), 1.2);
    return { tag: 'DUPĂ REVELION? · CARE REVELION?', hookEnd: HE,
      hook: [{ t: .06, end: aw(1, 'Întrebarea') - .08, txt: 'O REPAR DUPĂ REVELION', y: 1160, size: 92, sparks: true },
        { t: aw(1, 'care') - .03, end: aw(2, 'La') - .06, txt: 'CARE REVELION?', y: 1200, size: 128, col: '#FF4B4B', big: true },
        { t: aw(2, 'La') - .03, end: HE, txt: 'LA MULȚI ANI, 2002!', y: 1200, size: 100, col: '#FFD21F' }],
      stages: [[HE + .3, 'SIMPTOMELE'], [aw(4, 'Poate') - .05, 'AMÂNAREA'], [aw(8, 'Află') - .05, 'SOLUȚIA']],
      tags: { 3: { zgomot: 'r', pierdere: 'r', grea: 'r', verificate: 'g' }, 6: { strica: 'r', autostrada: 'r' }, 8: { afla: 'g' }, 9: { verificare: 'g', frigul: 'r' } },
      items: [ { k: 'list', t0: HE + .15, t1: ew(3, 'kilometri') + .1, top: 1005, ico: 'wrench', title: 'MERITĂ VERIFICATE', w: 640,
          rows: [[aw(3, 'zgomot') - .04, 'ZGOMOT NOU', 'bad'], [aw(3, 'pierdere') - .04, 'PIERDERE DE PUTERE', 'bad'], [aw(3, 'pornire') - .04, 'PORNIRE GREA', 'bad']] },
        { k: 'file', t0: aw(6, 'dar') - .05, t1: stop(aw(6, 'dar')), top: 800, ecg: 'crit', rows: [[aw(6, 'dar'), 'PACIENT', 'MAȘINA AMÂNATĂ', '', 'automobile'],
          [aw(6, 'strică') - .04, 'CEDEAZĂ', 'ÎNTRE CRĂCIUN ȘI REVELION', 'r', 'warning'], [aw(6, 'autostradă') - .04, 'UNDE', 'PE AUTOSTRADĂ, LA 2 NOAPTEA', 'r', 'warning']] },
        KIN(aw(7, 'seară'), 'O SEARĂ DE COLECȚIE', { size: 100, y: 1150, dur: 1.4 }),
        { k: 'stamp', t: aw(9, 'frigul'), t1: ew(9, 'platforma') + .2, txt: 'FRIG PE AUTOSTRADĂ', col: 'red', x: 540, y: 1130, s: .5, rot: -7 } ] };
