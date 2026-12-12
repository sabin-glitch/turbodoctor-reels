    const HE = upto(aw(0, 'codarea'), 1.6);
    return { stk: 'svc_injector', tag: 'ANALIZĂ TEHNICĂ · CODAREA INJECTORULUI', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'INJECTOR MONTAT', y: 1120, size: 112, col: GRN, sparks: true }, { t: aw(0, 'codarea') - .03, end: HE, txt: 'DAR CODAREA?', y: 1265, size: 130, col: RED, big: true }],
      stages: [[aw(1, 'La') - .05, 'CODUL'], [aw(3, 'Codarea') - .05, 'LIMITA'], [aw(4, 'Pentru') - .05, 'ECHIPAMENTELE']],
      tags: { 1: { codul: 'c', calibrare: 'c', calculatorului: 'c' }, 2: { montaj: 'g' }, 3: { nu: 'r', defect: 'r' }, 4: { verificarea: 'g', reconditionarea: 'g', codarea: 'g' } },
      items: [ FILE(aw(1, 'codul'), ['INJECTOR NOU MONTAT', f(1, 'codul', 'COD DE CALIBRARE', 'CARACTERISTICILE INJECTORULUI', 'y', 'stethoscope'), f(1, 'calculatorului', 'SE TRANSMITE', 'CALCULATORULUI', 'y', 'stethoscope')], { ecg: 'ok', ico: 'fuel_pump' }),
        KIN(aw(2, 'parte'), 'PARTE DIN MONTAJ', { size: 108, y: 1180, col: GRN, dur: 1.3 }),
        STAMP(aw(3, 'repară'), 'CODAREA NU REPARĂ'),
        LIST(aw(4, 'verificarea'), 'INJECTOARE', [r(4, 'verificarea', 'VERIFICARE'), r(4, 'recondiționarea', 'RECONDIȚIONARE'), r(4, 'codarea', 'CODARE')], ew(4, 'Doctor') + .2, { w: 560 }) ] };
