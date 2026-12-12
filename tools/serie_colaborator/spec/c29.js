    const M = aw(0, 'ca') - .06, HE = upto(aw(0, 'ca'), 1.6);
    return { stk: 'snowflake', tag: 'ANALIZĂ TEHNICĂ · MOTOR RECE', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'MOTOR RECE', y: 1120, size: 130, col: '#62D8FF', sparks: true }, { t: aw(0, 'Îi') - .03, end: M, txt: '„ÎI DAU A PATRA”', y: 1255, size: 100 },
        { t: aw(0, 'ca') - .03, end: HE, txt: 'SĂ NU URCE ÎN TURE?', y: 1200, size: 92, col: RED, big: true }],
      stages: [[aw(1, 'Turația') - .05, 'MITUL'], [aw(2, 'Când') - .05, 'EFORTUL'], [aw(3, 'Cu') - .05, 'CORECT'], [aw(5, 'Motorul') - .05, 'SIMPTOMELE']],
      tags: { 1: { nu: 'r', menajat: 'r' }, 2: { efort: 'r' }, 3: { incet: 'g', potrivita: 'g' }, 4: { evita: 'y' }, 5: { vibreaza: 'r', trage: 'r' }, 6: { gratuita: 'g' } },
      items: [ STAMP(aw(1, 'menajat'), 'NU E MENAJAT'),
        FILE(aw(2, 'Când'), ['MOTOR RECE', f(2, 'treaptă', 'TREAPTĂ', 'PREA MARE'), f(2, 'efort', 'EFORT', 'MULT, CU TUROMETRUL JOS')]),
        LIST(aw(3, 'accelerează'), 'CU MOTORUL RECE', [r(3, 'încet', 'ACCELEREZI ÎNCET'), r(3, 'treapta', 'TREAPTA POTRIVITĂ'), r(4, 'turațiile', 'EVIȚI TURAȚIILE MARI'), r(4, 'accelerația', 'EVIȚI ACCELERAȚIA LA MAXIMUM')], ew(4, 'maximum') + .1, { w: 720 }),
        KIN(aw(5, 'vibrează'), 'VIBREAZĂ? NU TRAGE?', { size: 92, y: 1180, col: RED, dur: 1.6 }) ] };
