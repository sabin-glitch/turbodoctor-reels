    const HE = upto(aw(0, 'tot'), 1.3), M = aw(0, 'zgomotul') - .08;
    return { stk: 'package', tag: 'LISTA DE CRĂCIUN · ZGOMOTUL DE MOTOR', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'COZONAC', y: 1085, size: 112, sparks: true }, { t: aw(0, 'cadouri') - .03, end: M, txt: 'CADOURI', y: 1195, size: 112 }, { t: aw(0, 'portocale') - .03, end: M, txt: 'PORTOCALE', y: 1305, size: 112 },
        { t: aw(0, 'zgomotul') - .03, end: HE, txt: 'ZGOMOTUL DE MOTOR', y: 1120, size: 100, col: '#FF4B4B', big: true }, { t: aw(0, 'tot') - .03, end: HE, txt: 'TOT PE LISTĂ?', y: 1260, size: 118, col: '#FFD21F' }],
      stages: [[HE + .3, 'LISTA'], [aw(2, 'Ocupă-te') - .05, 'SIMPTOMELE'], [aw(3, 'Trece') - .05, 'PE LISTĂ']],
      tags: { 1: { ultima: 'r' }, 2: { simptome: 'g' }, 3: { programare: 'g' } },
      items: [ { k: 'list', t0: HE + .15, t1: ew(1, 'pornește') + .1, top: 1005, ico: 'wrench', title: 'LISTA DE CRĂCIUN', w: 600,
          rows: [[HE + .35, 'COZONAC'], [HE + .6, 'CADOURI'], [aw(1, 'ultima') - .04, 'MAȘINA: ULTIMA', 'bad']] },
        KIN(aw(2, 'simptome'), 'SIMPTOMELE ÎNTÂI', { size: 112, y: 1150, col: '#4ADE80', dur: 1.5 }),
        { k: 'list', t0: prevCut(aw(3, 'programare')) + .1, t1: ew(3, 'Crăciun') + .2, top: 1005, ico: 'wrench', title: 'LISTA DE CRĂCIUN', w: 640,
          rows: [[prevCut(aw(3, 'programare')) + .2, 'COZONAC'], [prevCut(aw(3, 'programare')) + .3, 'CADOURI'], [aw(3, 'programare') - .04, 'VERIFICAREA MAȘINII']] } ] };
