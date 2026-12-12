    const HE = upto(aw(0, 'Mai'), 1.6);
    return { stk: 'police_light', tag: 'ANALIZĂ TEHNICĂ · PRESIUNEA ULEIULUI', hookEnd: HE,
      hook: [{ t: .06, end: aw(0, 'Mai') - .06, txt: 'MARTORUL DE ULEI', y: 1120, size: 112, col: RED, sparks: true }, { t: aw(0, 'presiune') - .03, end: aw(0, 'Mai') - .06, txt: 'S-A APRINS?', y: 1250, size: 128 }],
      booms: [{ t: aw(0, 'Mai') - .03, end: HE, txt: '„MAI MERG PUȚIN”', y: 1120, size: 104 }, { t: aw(0, 'costa') - .03, end: HE, txt: 'COSTĂ MULT!', y: 1270, size: 150, col: RED, big: true }],
      stages: [[HE + .3, 'OPREȘTE'], [aw(2, 'Chiar') - .05, 'PRESIUNEA'], [aw(3, 'Contactează') - .05, 'PLATFORMA']],
      tags: { 1: { opreste: 'r', motorul: 'c' }, 2: { presiune: 'r', nu: 'r' }, 3: { 200: 'y', '20.000': 'r' } },
      items: [ LIST(aw(1, 'avertizarea'), 'CE FACI PE LOC', [r(1, 'siguranță', 'OPREȘTI ÎN SIGURANȚĂ'), [aw(1, 'oprește', 1) - .04, 'OPREȘTI MOTORUL']], ew(1, 'motorul', 1) + .15),
        FILE(aw(2, 'Chiar'), ['MOTORUL TĂU', f(2, 'nivelul', 'NIVEL ULEI', 'CORECT', 'g', 'stethoscope'), f(2, 'presiune', 'PRESIUNE', 'POSIBILĂ PROBLEMĂ', 'r')]),
        STAMP(aw(2, 'Nu'), 'NU CONTINUA DRUMUL', 'red', stop(aw(2, 'Nu'))),
        { k: 'cmp', t0: aw(3, 'platformă') - .15, t1: ew(3, '20.000') + .35, top: 1005, w: 700, title: 'CE ALEGI', big: true, aCls: 'ok', bCls: 'bad', a: [aw(3, 'platformă') - .04, 'automobile', 'PLATFORMĂ', '200 LEI'], b: [aw(3, 'reparație') - .04, 'warning', 'REPARAȚIE', '20.000 LEI'] } ] };
