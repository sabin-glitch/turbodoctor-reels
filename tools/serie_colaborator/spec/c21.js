    const M = aw(1, 'dar') - .06, B = upto(aw(1, 'filtrul'), 2.2);
    return { stk: 'fuel_pump', tag: 'ANALIZĂ TEHNICĂ · FILTRUL DE MOTORINĂ', hookEnd: M,
      hook: [{ t: .06, end: M, txt: 'FILTRUL DE ULEI:', y: 1120, size: 104, sparks: true }, { t: aw(0, 'timp') - .03, end: M, txt: 'LA TIMP', y: 1250, size: 130, col: GRN }],
      booms: [{ t: aw(1, 'filtrul') - .03, end: B, txt: 'FILTRUL DE', y: 1120, size: 118 }, { t: aw(1, 'motorină') - .03, end: B, txt: 'MOTORINĂ?', y: 1270, size: 160, col: RED, big: true }],
      stages: [[aw(2, 'Toată') - .05, 'ULEIUL'], [aw(4, 'Nu') - .05, 'MOTORINA'], [aw(6, 'Schimbă') - .05, 'REVIZIA']],
      tags: { 2: { rau: 'r' }, 4: { motorina: 'c' }, 5: { impuritatile: 'r', apa: 'r', injectie: 'c' }, 6: { motorina: 'c', revizie: 'g' }, 7: { curatare: 'g', lubrifiere: 'g' } },
      items: [ KIN(aw(4, 'filtrul'), 'FILTRUL DE MOTORINĂ', { size: 92, y: 1180, dur: .85 }),
        { k: 'schem', t0: aw(5, 'Impuritățile') - .15, t1: stop(aw(5, 'Impuritățile')), type: 'fuelFilterFlow', h: 440, title: 'SCHEMĂ · CIRCUITUL DE MOTORINĂ', sub: 'FILTRUL UITAT', P: { noShav: true, heads: { 1: 'IMPURITĂȚI ȘI APĂ ÎN MOTORINĂ', 4: 'COMPONENTELE INJECȚIEI POT FI AFECTATE' } },
          stepNames: ['FILTRUL', 'EFECTUL'], steps: [[aw(5, 'Impuritățile') - .15, 'Impuritățile și apa în filtru', 'r', 1], [aw(5, 'afecta') - .05, 'Pot afecta componentele injecției', 'r', 4]] },
        STAMP(aw(6, 'fiecare'), 'LA FIECARE REVIZIE', 'green'),
        LIST(aw(7, 'asigură'), 'FILTRUL ASIGURĂ', [r(7, 'curățare', 'CARBURANT CURAT'), r(7, 'lubrifiere', 'LUBRIFIERE CORECTĂ')], ew(7, 'injecție') + .1) ] };
