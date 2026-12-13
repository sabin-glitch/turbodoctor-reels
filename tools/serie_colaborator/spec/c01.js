    const HE = nextCut(aw(0, 'motorul')) - .02;
    return { stk: 'calendar',
      tag: 'ÎNAINTE DE SĂRBĂTORI · MOTORUL BATE',
      hook: [
        { t: .06, end: aw(0, 'Pe', 1) - .1, txt: 'PE 24 DECEMBRIE', y: 1120, size: 118, sparks: true },
        { t: aw(0, 'drum') - .03, end: aw(0, 'Pe', 1) - .1, txt: 'DRUM LUNG', y: 1250, size: 130, col: '#FFD21F' },
        { t: aw(0, 'Pe', 1) - .03, end: HE, txt: 'PE 23:', y: 1120, size: 118 },
        { t: aw(0, 'motorul') - .03, end: HE, txt: 'MOTORUL BATE!', y: 1290, size: 150, col: '#FF4B4B', big: true },
      ],
      hookEnd: HE,
      stages: [[HE + .3, 'AMÂNAREA'], [aw(2, 'Constatarea') - .05, 'TIMPUL'], [aw(3, 'Lasă') - .05, 'PROGRAMAREA']],
      tags: { 1: { amanata: 'r', repede: 'r', sarbatorile: 'y' }, 2: { timp: 'y' }, 3: { calendar: 'g', masina: 'g' }, 4: { verificare: 'g' } },
      items: [
        { k: 'file', t0: HE + .2, t1: stop(aw(1, 'O')), top: 800, ecg: 'crit', rows: [[HE + .3, 'PACIENT', 'MAȘINA TA', '', 'automobile'], [aw(1, 'amânată') - .04, 'SIMPTOM', 'MOTORUL BATE', 'r', 'warning'],
          [aw(1, 'repede') - .04, 'AMÂNAREA', 'NU O REPARĂ', 'y', 'stethoscope']] },
        { k: 'list', t0: aw(2, 'Constatarea') - .1, t1: ew(2, 'timp') + .15, top: 1005, ico: 'wrench', title: 'O REPARAȚIE CERE TIMP', w: 640,
          rows: [[aw(2, 'Constatarea') - .04, 'CONSTATAREA'], [aw(2, 'piesele') - .04, 'PIESELE'], [aw(2, 'intervenția') - .04, 'INTERVENȚIA']] },
        KIN(aw(3, 'calendar'), 'UN LOC ÎN CALENDAR', { size: 120, y: 1150, col: '#4ADE80', dur: 1.6 }),
      ],
    };
