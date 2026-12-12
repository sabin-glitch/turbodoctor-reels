    const M = aw(1, 'Serios') - .06, HE = upto(aw(1, 'Serios'), 1.0);
    return { stk: 'oil_drum', tag: 'ANALIZĂ TEHNICĂ · ULEIUL CREȘTE PE JOJĂ', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: '„MAȘINA MEA', y: 1120, size: 112, sparks: true }, { t: aw(0, 'produce') - .03, end: M, txt: 'PRODUCE ULEI”', y: 1250, size: 120, col: YEL },
        { t: aw(1, 'Serios') - .03, end: HE, txt: 'SERIOS?', y: 1200, size: 200, col: RED, big: true }],
      stages: [[aw(2, 'Ieri') - .05, 'SIMPTOMUL'], [aw(4, 'Mai') - .05, 'MĂSURAREA'], [aw(5, 'Dacă') - .05, 'CAUZA']],
      tags: { 2: { minim: 'y', maxim: 'r' }, 3: { rau: 'r' }, 4: { manual: 'c', corecte: 'g' }, 5: { creste: 'r', carburantul: 'r' } },
      items: [ { k: 'cmp', t0: Math.max(prevCut(aw(2, 'Ieri')) + .1, aw(2, 'Ieri') - .1), t1: stop(aw(2, 'Ieri')), top: 1005, w: 700, title: 'NIVELUL DE ULEI', big: true, aCls: 'ok', bCls: 'bad', a: [aw(2, 'minim') - .04, 'stethoscope', 'IERI', 'MINIM'], b: [aw(2, 'maxim') - .04, 'warning', 'ASTĂZI', 'MAXIM'] },
        KIN(aw(3, 'rău'), 'E DE RĂU', { size: 170, y: 1200, col: RED, dur: 1.1 }),
        LIST(aw(4, 'verifică'), 'MAI ÎNTÂI', [r(4, 'nivelul', 'VERIFICI NIVELUL'), r(4, 'manual', 'ÎN CONDIȚIILE DIN MANUAL'), r(4, 'măsurători', 'COMPARI MĂSURĂTORI CORECTE')], ew(4, 'corecte') + .1, { w: 720 }),
        FILE(aw(5, 'Dacă'), ['MOTORUL TĂU', f(5, 'crește', 'SIMPTOM', 'NIVELUL DE ULEI CREȘTE'), f(5, 'carburantul', 'CAUZĂ POSIBILĂ', 'CARBURANT AJUNS ÎN ULEI')]) ] };
