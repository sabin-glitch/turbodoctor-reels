    const M = aw(1, 'Ce') - .06, HE = upto(aw(1, 'neverificat'), 1.3);
    return { stk: 'svc_turbo', tag: 'ANALIZĂ TEHNICĂ · A DOUA TURBINĂ', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'AI SCHIMBAT TURBINA', y: 1120, size: 98, sparks: true }, { t: aw(0, 'problema') - .03, end: M, txt: 'PROBLEMA A REVENIT', y: 1250, size: 100, col: RED, big: true },
        { t: aw(1, 'Ce') - .03, end: HE, txt: 'CE A RĂMAS', y: 1120, size: 118 }, { t: aw(1, 'neverificat') - .03, end: HE, txt: 'NEVERIFICAT?', y: 1265, size: 128, col: YEL }],
      stages: [[aw(2, 'O') - .05, 'CAUZA'], [aw(4, 'Dacă') - .05, 'RISCUL'], [aw(5, 'De') - .05, 'INTERVENȚIA']],
      tags: { 2: { afara: 'y' }, 3: { insuficienta: 'r', contaminat: 'r', defectiuni: 'r' }, 4: { motivul: 'r', afectata: 'r' }, 5: { cauzei: 'g', verificarea: 'g' } },
      items: [ KIN(aw(2, 'afara'), 'DIN AFARA EI', { size: 130, y: 1180, dur: 1.2 }),
        LIST(aw(3, 'Alimentarea'), 'DE INVESTIGAT', [r(3, 'insuficientă', 'ALIMENTARE INSUFICIENTĂ CU ULEI', 'bad'), r(3, 'contaminat', 'ULEI CONTAMINAT', 'bad'), r(3, 'defecțiuni', 'ALTE DEFECȚIUNI ALE MOTORULUI', 'bad')], ew(3, 'investigate') + .1, { w: 740 }),
        FILE(aw(4, 'Dacă'), ['TURBINA NOUĂ', f(4, 'rămâne', 'CAUZA', 'A RĂMAS'), f(4, 'afectată', 'RISC', 'CEDEAZĂ DIN NOU')]),
        { k: 'schem', t0: prevCut(aw(5, 'De')) + .12, t1: stop(aw(5, 'De')), type: 'causeEffect', h: 340, title: 'SCHEMĂ · INTERVENȚIA CORECTĂ', sub: 'ÎNAINTE DE MONTAJ',
          P: { sym: ['svc_turbo', 'TURBINA CEDEAZĂ'], causes: [['droplet', 'ULEI PUȚIN'], ['oil_drum', 'CONTAMINAT'], ['svc_motor', 'ALT DEFECT']], sweep: 1.1, l0: 'CAUZA POATE FI ÎN AFARA TURBINEI', l1: 'CĂUTAREA CAUZEI', l2: 'VERIFICAREA SISTEMELOR DE CARE DEPINDE' },
          stepNames: ['INTERVENȚIA', 'CAUZA', 'SISTEMELE'],
          steps: [[prevCut(aw(5, 'De')) + .12, 'O intervenție corectă include...', 'y', 0], [aw(5, 'căutarea') - .05, 'Căutarea cauzei', 'y', 1], [aw(5, 'verificarea') - .05, 'Și verificarea sistemelor turbinei', 'g', 2]] } ] };
