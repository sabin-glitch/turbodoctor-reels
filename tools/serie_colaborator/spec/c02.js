    const HE = upto(aw(1, 'mașina'), 1.4), M = aw(1, 'Și') - .08;
    return { tag: 'ÎNAINTE DE SĂRBĂTORI · PROGRAMĂRI', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'TU PLECI VINERI', y: 1120, size: 118, sparks: true }, { t: aw(0, 'vecinul') - .03, end: M, txt: 'VECINUL: TOT VINERI', y: 1250, size: 96, col: '#FFD21F' },
        { t: aw(1, 'amândoi') - .03, end: HE, txt: 'AMÂNDOI VREȚI', y: 1120, size: 118 }, { t: aw(1, 'mașina') - .03, end: HE, txt: 'MAȘINA GATA JOI!', y: 1290, size: 128, col: '#FF4B4B', big: true }],
      stages: [[HE + .3, 'AGLOMERAȚIA'], [aw(3, 'Dacă') - .05, 'SIMPTOMELE'], [aw(4, 'O') - .05, 'CONSTATAREA'], [aw(6, 'Sună') - .05, 'DIAGNOZA']],
      tags: { 2: { aglomera: 'r' }, 3: { neregulat: 'r', zgomote: 'r', dificila: 'r', verifica: 'g' }, 4: { timp: 'r' }, 5: { devreme: 'g', organiza: 'g' }, 6: { diagnoza: 'g' } },
      items: [ KIN(aw(2, 'aglomera'), 'SE AGLOMEREAZĂ!', { size: 118, y: 1150, col: '#FF4B4B', dur: 1.5 }),
        { k: 'list', t0: aw(3, 'motorul') - .2, t1: ew(3, 'dificilă') + .5, top: 1005, ico: 'wrench', title: 'SEMNE DE VERIFICAT', w: 680,
          rows: [[aw(3, 'neregulat') - .04, 'MOTORUL MERGE NEREGULAT', 'bad'], [aw(3, 'zgomote') - .04, 'TURBINA FACE ZGOMOTE NOI', 'bad'], [aw(3, 'dificilă') - .04, 'PORNIRE DIFICILĂ', 'bad']] },
        { k: 'stamp', t: aw(4, 'timp'), t1: stop(aw(4, 'timp')), txt: 'MAI MULT TIMP', col: 'red', x: 540, y: 1130, s: .55, rot: -7 },
        { k: 'file', t0: prevCut(aw(5, 'afli')) + .12, t1: stop(aw(5, 'afli')), top: 800, ecg: 'ok', rows: [[prevCut(aw(5, 'afli')) + .25, 'PACIENT', 'MAȘINA TA', '', 'automobile'],
          [aw(5, 'devreme') - .04, 'DIAGNOSTIC', 'AFLAT DIN TIMP', 'g', 'stethoscope'], [aw(5, 'organiza') - .04, 'PLECAREA', 'ORGANIZATĂ', 'g', 'calendar']] } ] };
