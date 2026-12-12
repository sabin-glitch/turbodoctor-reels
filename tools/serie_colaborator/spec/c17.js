    const M = aw(0, 'Te') - .06, M2 = aw(0, 'Și') - .06, HE = upto(aw(0, 'Și'), 1.4);
    return { tag: 'ANALIZĂ TEHNICĂ · GEOMETRIA VARIABILĂ', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: '„N-ARE JOC”', y: 1120, size: 118, sparks: true }, { t: aw(0, 'bună') - .03, end: M, txt: '„E BUNĂ TURBINA”', y: 1250, size: 104, col: GRN },
        { t: aw(0, 'Te') - .03, end: M2, txt: '„TE FURĂ ĂȘTIA”', y: 1190, size: 116, col: RED, big: true }, { t: aw(0, 'Și') - .03, end: HE, txt: 'ȘI DA, ȘI NU', y: 1200, size: 140, col: YEL }],
      stages: [[aw(1, 'La') - .05, 'MECANISMUL'], [aw(2, 'O') - .05, 'PRESIUNEA'], [aw(3, 'Pentru') - .05, 'VERIFICAREA']],
      tags: { 1: { mecanismul: 'c', actuatorul: 'c', comanda: 'c' }, 2: { presiunea: 'r', ok: 'g' }, 3: { verificarea: 'g' } },
      items: [ LIST(aw(1, 'contează'), 'CONTEAZĂ ȘI', [r(1, 'mecanismul', 'MECANISMUL DE REGLAJ'), r(1, 'actuatorul', 'ACTUATORUL'), r(1, 'comanda', 'COMANDA ACTUATORULUI')], ew(1, 'acestuia') + .2),
        FILE(aw(2, 'problemă'), ['TURBINĂ CU GEOMETRIE VARIABILĂ', f(2, 'presiunea', 'POATE AFECTA', 'PRESIUNEA DE SUPRAALIMENTARE'), f(2, 'rotorul', 'ROTORUL', 'ARATĂ ȘI SE ROTEȘTE OK', 'g', 'stethoscope')]) ] };
