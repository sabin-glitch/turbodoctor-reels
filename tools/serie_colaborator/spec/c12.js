    const HE = upto(aw(0, 'am'), 1.2);
    return { stk: 'svc_motor', tag: 'ANALIZĂ TEHNICĂ · REPAR SAU SCHIMB MOTORUL?', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'MOTOR DIN', y: 1100, size: 118, sparks: true }, { t: aw(0, 'dezmembrări') - .03, end: HE, txt: 'DEZMEMBRĂRI', y: 1225, size: 128, col: YEL },
        { t: aw(0, 'am') - .03, end: HE, txt: 'ȘI AM SCĂPAT?', y: 1360, size: 128, col: RED, big: true }],
      stages: [[aw(1, 'Bun') - .05, 'ÎNTREBAREA'], [aw(2, 'Înainte') - .05, 'COMPARAȚIA'], [aw(5, 'Un') - .05, 'COSTUL'], [aw(7, 'Alegerea') - .05, 'ALEGEREA']],
      tags: { 1: { stii: 'y' }, 5: { mic: 'r', costul: 'y' }, 6: { constatare: 'g', deviz: 'g' }, 7: { ambele: 'g' } },
      items: [ KIN(aw(1, 'știi'), 'CE ȘTII DESPRE EL?', { size: 104, y: 1180, dur: 1.5 }),
        LIST(aw(3, 'ce'), 'COMPARĂ', [r(3, 'defect', 'CE DEFECT ARE MOTORUL TĂU'), r(3, 'repara', 'DACĂ SE POATE REPARA'), r(4, 'stare', 'STAREA CELUI DE SCHIMB'), r(4, 'montajul', 'CE PRESUPUNE MONTAJUL')], ew(4, 'montajul') + .15, { w: 700 }),
        STAMP(aw(5, 'automat'), 'PREȚ MIC ≠ COST TOTAL', 'red', stop(aw(5, 'automat'))),
        FILE(aw(6, 'repararea'), ['MOTORUL EXISTENT', f(6, 'constatare', 'SE JUSTIFICĂ PRIN', 'CONSTATARE', 'g', 'stethoscope'), f(6, 'deviz', 'ȘI PRIN', 'DEVIZ', 'g', 'stethoscope')], { ecg: 'ok' }),
        KIN(aw(7, 'ambele'), 'AMBELE VARIANTE', { size: 112, y: 1180, col: GRN, dur: 1.3 }) ] };
