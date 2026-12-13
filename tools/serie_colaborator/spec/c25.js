    const M = aw(1, 'Oprești') - .06, B = upto(aw(1, 'dai'), 1.6);
    return { stk: 'fire', tag: 'ANALIZĂ TEHNICĂ · PORNIRE GREA LA CALD', hookEnd: M,
      hook: [{ t: .06, end: M, txt: 'DIMINEAȚA', y: 1120, size: 118, sparks: true }, { t: aw(0, 'pornește') - .03, end: M, txt: 'PORNEȘTE', y: 1265, size: 150, col: GRN }],
      booms: [{ t: aw(1, 'apoi') - .03, end: B, txt: 'LA CALD:', y: 1120, size: 118 }, { t: aw(1, 'dai') - .03, end: B, txt: 'DAI LA AUTOMAT', y: 1265, size: 108, col: RED, big: true }],
      stages: [[aw(2, 'La') - .05, 'CAUZELE'], [aw(3, 'Pe') - .05, 'INJECȚIA'], [aw(6, 'Contează') - .05, 'MĂSURĂTORILE'], [aw(8, 'La') - .05, 'VERIFICAREA']],
      tags: { 2: { grea: 'r', cald: 'r' }, 3: { presiunea: 'c' }, 4: { retur: 'r' }, 5: { nu: 'r' }, 6: { masuratorile: 'g' }, 8: { verificam: 'g' } },
      items: [ KIN(aw(2, 'grea'), 'GREU LA CALD', { size: 130, y: 1180, col: RED, dur: 1.3 }),
        FILE(aw(3, 'Pe'), ['DIESEL · PORNIRE GREA LA CALD', f(3, 'presiunea', 'VERIFICĂM', 'PRESIUNEA DE PORNIRE', 'y', 'stethoscope')], { ico: 'fuel_pump' }),
        LIST(aw(4, 'retur'), 'O EXPLICAȚIE POSIBILĂ', [r(4, 'retur', 'RETUR EXCESIV LA INJECTOARE', 'bad')], ew(4, 'explicații') + .1, { w: 700 }),
        STAMP(aw(5, 'automat'), 'NU ÎNSEAMNĂ AUTOMAT'),
        KIN(aw(6, 'măsurătorile'), 'MĂSURĂTORILE', { size: 128, y: 1180, col: GRN, dur: 1.2 }),
        LIST(aw(7, 'cât'), 'SPUNE-NE', [r(7, 'cât', 'CÂT A STAT OPRITĂ MAȘINA'), r(7, 'simptomul', 'DACĂ SE REPETĂ DE FIECARE DATĂ')], ew(7, 'dată') + .1, { w: 720 }) ] };
