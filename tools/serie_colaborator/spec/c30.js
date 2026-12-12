    const M = aw(1, 'Motorul') - .06, HE = upto(aw(1, 'încă'), 1.6);
    return { stk: 'thermometer', tag: 'ANALIZĂ TEHNICĂ · MOTORUL RĂMÂNE RECE', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'TU AI AJUNS', y: 1150, size: 124, col: GRN, sparks: true },
        { t: aw(1, 'Motorul') - .03, end: HE, txt: 'MOTORUL TĂU', y: 1120, size: 118 }, { t: aw(1, 'încă') - .03, end: HE, txt: 'ÎNCĂ SE ÎNCĂLZEȘTE?', y: 1250, size: 92, col: RED, big: true }],
      stages: [[aw(2, 'Dar') - .05, 'SIMPTOMUL'], [aw(3, 'Un') - .05, 'TERMOSTATUL'], [aw(4, 'Asta') - .05, 'URMĂRILE']],
      tags: { 2: { greu: 'r', scade: 'r', verificat: 'g' }, 3: { termostat: 'c', radiator: 'c' }, 4: { rece: 'r', consumul: 'r', deteriora: 'r' }, 5: { gratuit: 'g' } },
      items: [ { k: 'gauge', t0: prevCut(aw(2, 'Dar')) + .12, t1: stop(aw(2, 'Dar')), top: 790, ico: 'thermometer', title: 'TEMPERATURA MOTORULUI', sub: 'IARNA',
          needle: [[prevCut(aw(2, 'Dar')) + .12, .06], [aw(2, 'ajunge'), .1], [aw(2, 'obișnuită') + .2, .3], [aw(2, 'scade'), .32], [aw(2, 'scade') + .7, .14]],
          zones: [[0, .4, '#62D8FF'], [.4, .72, '#4ADE80'], [.72, 1, '#FF4B4B']], ends: ['RECE', 'FIERBINTE'], mid: 'NORMAL',
          read: [[aw(2, 'greu') - .05, 'SE ÎNCĂLZEȘTE MULT MAI GREU', '#FFD21F'], [aw(2, 'scade') - .05, 'TEMPERATURA INDICATĂ SCADE', '#FF4B4B'], [aw(2, 'merită') - .05, 'MERITĂ VERIFICAT', '#4ADE80']] },
        KIN(aw(3, 'termostat'), 'TERMOSTAT DESCHIS', { size: 108, y: 1180, dur: 1.4 }),
        LIST(aw(4, 'Asta'), 'URMĂRI', [r(4, 'rece', 'MOTOR PREA RECE', 'bad'), r(4, 'consumul', 'CONSUM MAI MARE', 'bad'), r(4, 'deteriora', 'UZURĂ PE TERMEN LUNG', 'bad')], ew(4, 'lung') + .1) ] };
