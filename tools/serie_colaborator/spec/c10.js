    const M = aw(0, 'deci') - .06, HE = upto(aw(0, 'motorul'), 1.1);
    return { stk: 'thinking_face', tag: 'ANALIZĂ TEHNICĂ · TESTERUL', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'NICIO EROARE', y: 1120, size: 118, sparks: true }, { t: aw(0, 'tester') - .03, end: M, txt: 'PE TESTER', y: 1250, size: 118, col: GRN },
        { t: aw(0, 'motorul') - .03, end: HE, txt: 'MOTOR PERFECT?', y: 1200, size: 128, col: RED, big: true }],
      stages: [[aw(1, 'Citirea') - .05, 'TESTERUL'], [aw(2, 'Când') - .05, 'VERIFICĂRILE'], [aw(4, 'Un') - .05, 'MĂSURĂTORILE'], [aw(5, 'Dacă') - .05, 'SIMPTOMELE']],
      tags: { 1: { parte: 'y' }, 2: { mecanica: 'r' }, 3: { presiunea: 'c', compresia: 'c', inspectia: 'c' }, 4: { masuratori: 'g' }, 5: { zgomote: 'r', diferit: 'r', 'spune-ne': 'g' } },
      items: [ KIN(aw(0, 'Mai'), 'MAI AVEM DE VERIFICAT', { size: 92, y: 1180, dur: 1.2 }),
        FILE(aw(1, 'Citirea'), ['MOTOR „FĂRĂ ERORI”', f(1, 'parte', 'TESTERUL', 'DOAR O PARTE DIN DIAGNOZĂ', 'y', 'stethoscope')], { ecg: 'ok' }),
        LIST(aw(3, 'presiunea'), 'ALTE VERIFICĂRI', [r(3, 'presiunea', 'PRESIUNEA ULEIULUI'), r(3, 'compresia', 'COMPRESIA'), r(3, 'inspecția', 'INSPECȚIA COMPONENTELOR')], ew(3, 'caz') + .1),
        KIN(aw(4, 'măsurători'), 'MĂSURĂTORI', { size: 150, y: 1200, col: GRN, dur: 1.1 }),
        LIST(aw(5, 'auzi'), 'SPUNE-NE', [r(5, 'zgomote', 'ZGOMOTE NOI', 'bad'), r(5, 'diferit', 'CEVA MERGE DIFERIT', 'bad'), r(5, 'bord', 'CHIAR FĂRĂ MARTOR ÎN BORD')], ew(5, 'nimic') + .1, { w: 680 }) ] };
