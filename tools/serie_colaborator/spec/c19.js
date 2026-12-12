    const M = aw(1, 'dar') - .06, HE = upto(aw(1, 'funcționează'), 1.4);
    return { stk: 'sparkles', tag: 'ANALIZĂ TEHNICĂ · INJECTOR CURĂȚAT', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'INJECTOR CURAT', y: 1120, size: 118, col: GRN, sparks: true }, { t: aw(0, 'arată') - .03, end: M, txt: 'ARATĂ BINE', y: 1250, size: 118 },
        { t: aw(1, 'funcționează') - .03, end: HE, txt: 'DAR FUNCȚIONEAZĂ?', y: 1200, size: 108, col: RED, big: true }],
      stages: [[aw(2, 'Curățarea') - .05, 'CURĂȚAREA'], [aw(3, 'Testarea') - .05, 'TESTAREA'], [aw(4, 'După') - .05, 'REPARAȚIA'], [aw(6, 'Aspectul') - .05, 'CONCLUZIA']],
      tags: { 2: { uzura: 'r', defectele: 'r' }, 3: { testarea: 'g', parametrii: 'c', reparabil: 'g' }, 5: { codul: 'c', calibrare: 'c' }, 6: { aspectul: 'r' }, 7: { testarea: 'g', reconditionarea: 'g' } },
      items: [ FILE(aw(2, 'Curățarea'), ['INJECTOR', f(2, 'ajuta', 'CURĂȚAREA', 'AJUTĂ UNEORI', 'y', 'stethoscope'), f(2, 'uzura', 'UZURĂ, DEFECTE INTERNE', 'CER ALTE INTERVENȚII')], { ico: 'fuel_pump' }),
        LIST(aw(3, 'Testarea'), 'TESTAREA ARATĂ', [r(3, 'respectă', 'DACĂ RESPECTĂ PARAMETRII'), r(3, 'reparabil', 'DACĂ ESTE REPARABIL')], ew(3, 'reparabil') + .15, { w: 680 }),
        LIST(aw(4, 'După'), 'DUPĂ REPARAȚIE', [r(4, 'verificat', 'VERIFICAT DIN NOU'), r(5, 'codul', 'COD DE CALIBRARE')], ew(5, 'corespunzător') + .1),
        STAMP(aw(6, 'nu-ți'), 'ASPECTUL NU SPUNE TOT') ] };
