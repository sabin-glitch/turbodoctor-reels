    const HE = upto(aw(0, 'turbina'), 1.0), B = upto(aw(1, 'Furtunurile'), 1.7);
    return { stk: 'svc_turbo', tag: 'ANALIZĂ TEHNICĂ · TURBINA ACUZATĂ PE NEDREPT', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'NU MAI TRAGE', y: 1085, size: 124, sparks: true }, { t: aw(0, 'toată') - .03, end: HE, txt: 'TOȚI ACUZĂ', y: 1205, size: 110 },
        { t: aw(0, 'turbina') - .03, end: HE, txt: 'TURBINA!', y: 1350, size: 180, col: RED, big: true }],
      booms: [{ t: aw(1, 'Furtunurile') - .03, end: B, txt: 'FURTUNURILE?', y: 1200, size: 140, col: YEL, big: true }],
      stages: [[aw(2, 'O') - .05, 'CAUZA'], [aw(3, 'Înainte') - .05, 'VERIFICAREA'], [aw(4, 'Vino') - .05, 'CONSTATAREA']],
      tags: { 2: { neetanseitate: 'r', pierdere: 'r', zgomote: 'r' }, 3: { turbina: 'c', circuitul: 'c', aerul: 'c' }, 4: { constatare: 'g' } },
      items: [ FILE(aw(2, 'neetanșeitate'), ['MAȘINA CARE NU TRAGE', f(2, 'neetanșeitate', 'CAUZĂ POSIBILĂ', 'NEETANȘEITATE PE TRASEU'), f(2, 'pierdere', 'EFECT', 'PIERDERE DE PUTERE, ZGOMOTE', 'y')]),
        LIST(aw(3, 'hai'), 'ÎNAINTE DE VERDICT', [r(3, 'verificăm', 'VERIFICĂM CIRCUITUL DE AER'), r(3, 'ajunge', 'DE LA TURBINĂ LA MOTOR')], ew(3, 'motor') + .15, { w: 680 }),
        STAMP(aw(4, 'constatare'), 'ÎNTÂI CONSTATAREA', 'green') ] };
