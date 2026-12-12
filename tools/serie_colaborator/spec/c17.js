    const M = aw(0, 'Te') - .06, M2 = aw(0, 'Și') - .06, HE = upto(aw(0, 'Și'), 1.4);
    return { stk: 'eyes', tag: 'ANALIZĂ TEHNICĂ · GEOMETRIA VARIABILĂ', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: '„N-ARE JOC”', y: 1120, size: 118, sparks: true }, { t: aw(0, 'bună') - .03, end: M, txt: '„E BUNĂ TURBINA”', y: 1250, size: 104, col: GRN },
        { t: aw(0, 'Te') - .03, end: M2, txt: '„TE FURĂ ĂȘTIA”', y: 1190, size: 116, col: RED, big: true }, { t: aw(0, 'Și') - .03, end: HE, txt: 'ȘI DA, ȘI NU', y: 1200, size: 140, col: YEL }],
      stages: [[aw(1, 'La') - .05, 'MECANISMUL'], [aw(2, 'O') - .05, 'PRESIUNEA'], [aw(3, 'Pentru') - .05, 'VERIFICAREA']],
      tags: { 1: { mecanismul: 'c', actuatorul: 'c', comanda: 'c' }, 2: { presiunea: 'r', ok: 'g' }, 3: { verificarea: 'g' } },
      items: [ LIST(aw(1, 'contează'), 'CONTEAZĂ ȘI', [r(1, 'mecanismul', 'MECANISMUL DE REGLAJ'), r(1, 'actuatorul', 'ACTUATORUL'), r(1, 'comanda', 'COMANDA ACTUATORULUI')], ew(1, 'acestuia') + .2),
        { k: 'schem', t0: prevCut(aw(2, 'O')) + .12, t1: stop(aw(2, 'O')), type: 'causeEffect', h: 340, title: 'SCHEMĂ · GEOMETRIA VARIABILĂ', sub: 'SUPRAALIMENTAREA',
          P: { sym: ['chart_down', 'PRESIUNE AFECTATĂ'], causes: [['gear', 'MECANISMUL'], ['nutbolt', 'ACTUATORUL'], ['brain', 'COMANDA']], sweep: 1.4, l0: 'CAUZA POATE FI ÎN SISTEMUL DE REGLAJ', l1: 'DE VERIFICAT ȘI SISTEMUL DE COMANDĂ' },
          stepNames: ['PROBLEMA', 'DE VERIFICAT'],
          steps: [[prevCut(aw(2, 'O')) + .12, 'O problemă aici poate afecta presiunea', 'r', 0], [aw(2, 'chiar') - .05, 'Chiar dacă rotorul arată ok', 'y', 1]] } ] };
