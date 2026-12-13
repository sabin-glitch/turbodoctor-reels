    const M = aw(0, 'dar') - .06, HE = upto(aw(0, 'măsurat'), 1.7);
    return { stk: 'magnifying_glass_tilted_left', tag: 'ANALIZĂ TEHNICĂ · REPARAȚIA DE MOTOR', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'PIESE NOI', y: 1120, size: 140, col: GRN, sparks: true }, { t: aw(0, 'pe') - .03, end: M, txt: 'PE MOTOR', y: 1260, size: 118 },
        { t: aw(0, 'măsurat') - .03, end: HE, txt: 'DAR AI MĂSURAT?', y: 1200, size: 124, col: RED, big: true }],
      stages: [[aw(0, 'La') - .05, 'MĂSURĂTORILE'], [aw(1, 'De') - .05, 'EXEMPLUL'], [aw(3, 'Măsurătorile') - .05, 'DECIZIA']],
      tags: { 0: { cotele: 'c', jocurile: 'c', suprafetele: 'c' }, 1: { segmenti: 'c', cilindrilor: 'c' }, 2: { deformari: 'r', uzura: 'r', insuficienta: 'r' }, 3: { pastra: 'g', prelucrari: 'y', inlocuiri: 'y' } },
      items: [ LIST(aw(0, 'contează'), 'CONTEAZĂ ȘI', [r(0, 'cotele', 'COTELE'), r(0, 'jocurile', 'JOCURILE'), r(0, 'suprafețele', 'SUPRAFEȚELE')], ew(0, 'funcționa') + .7, { w: 560 }),
        FILE(aw(1, 'De'), ['MOTOR ÎN REPARAȚIE', f(1, 'segmenți', 'PIESE NOI', 'SEGMENȚI', 'g', 'stethoscope'), f(1, 'evaluată', 'ÎNTÂI', 'STAREA CILINDRILOR', 'y', 'stethoscope')], { ecg: 'ok' }),
        STAMP(aw(2, 'insuficientă'), 'INSUFICIENT'),
        LIST(aw(3, 'arată'), 'MĂSURĂTORILE ARATĂ', [r(3, 'păstra', 'CE SE PĂSTREAZĂ'), r(3, 'prelucrări', 'CE SE PRELUCREAZĂ'), r(3, 'înlocuiri', 'CE SE ÎNLOCUIEȘTE')], ew(3, 'înlocuiri') + .2) ] };
