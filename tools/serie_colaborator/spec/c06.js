    const HE = upto(aw(1, 'pe'), 1.3), M = aw(1, 'Piesele') - .08;
    return { stk: 'hourglass', tag: 'ÎNAINTE DE SĂRBĂTORI · PIESELE', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'CADOURILE:', y: 1120, size: 118, sparks: true }, { t: aw(0, 'din') - .03, end: M, txt: 'DIN NOIEMBRIE', y: 1250, size: 118, col: '#4ADE80' },
        { t: aw(1, 'Piesele') - .03, end: HE, txt: 'PIESELE:', y: 1120, size: 118 }, { t: aw(1, 'pe') - .03, end: HE, txt: 'PE 23 DECEMBRIE?', y: 1280, size: 118, col: '#FF4B4B', big: true }],
      stages: [[HE + .3, 'PIESELE'], [aw(4, 'Toate') - .05, 'TIMPUL'], [aw(6, 'Termenul') - .05, 'TERMENUL']],
      tags: { 2: { piese: 'c', constatare: 'y' }, 3: { reconditionare: 'c', masuratori: 'c', verificari: 'c' }, 4: { timpul: 'y' }, 5: { semne: 'r', 'anunta-ne': 'g' }, 6: { termenul: 'y' } },
      items: [ { k: 'list', t0: HE + .15, t1: ew(3, 'montaj') + .1, top: 941, ico: 'wrench', title: 'CE CERE O REPARAȚIE', w: 640,
          rows: [[aw(2, 'piese') - .04, 'PIESE COMANDATE'], [aw(3, 'recondiționare') - .04, 'RECONDIȚIONARE'], [aw(3, 'măsurători') - .04, 'MĂSURĂTORI'], [aw(3, 'verificări') - .04, 'VERIFICĂRI']] },
        { k: 'file', t0: prevCut(aw(4, 'Toate')) + .12, t1: stop(aw(4, 'Toate')), top: 800, ecg: 'ok', rows: [[prevCut(aw(4, 'Toate')) + .25, 'PACIENT', 'LUCRAREA TA', '', 'automobile'],
          [aw(4, 'timpul') - .04, 'TIMP NECESAR', 'TOATE ETAPELE', 'y', 'stethoscope'], [aw(4, 'programările') - .04, 'PLUS', 'PROGRAMĂRILE EXISTENTE', 'y', 'calendar']] },
        KIN(aw(5, 'anunță-ne'), 'ANUNȚĂ-NE DIN TIMP', { size: 104, y: 1150, col: '#4ADE80', dur: 1.6 }),
        { k: 'stamp', t: aw(6, 'aflăm'), t1: stop(aw(6, 'aflăm')), txt: 'DUPĂ CONSTATARE', col: 'green', x: 540, y: 1130, s: .5, rot: -7 } ] };
