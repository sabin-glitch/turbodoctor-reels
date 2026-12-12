    const A = aw(1, 'admisia'), HE = upto(A, 1.5);
    return { tag: 'ANALIZĂ TEHNICĂ · ADMISIA', hookEnd: A - .4,
      hook: [{ t: .06, end: A - .4, txt: 'AI GRIJĂ DE TURBINĂ', y: 1085, size: 98, col: GRN, sparks: true }],
      booms: [{ t: A - .03, end: HE, txt: 'DAR ADMISIA?', y: 1200, size: 150, col: RED, big: true }],
      stages: [[aw(2, 'Admisia') - .05, 'ADMISIA'], [aw(4, 'Dacă') - .05, 'CONSTATAREA'], [aw(5, 'Degeaba') - .05, 'TRASEUL']],
      tags: { 3: { ulei: 'r', mizerie: 'r', calamina: 'r' }, 4: { constatare: 'g', admisie: 'c' }, 5: { degeaba: 'r', restrictionat: 'r', murdar: 'r' }, 6: { admisiei: 'c' } },
      items: [ { k: 'list', t0: aw(1, 'încălzești') - .1, t1: A - .42, top: 1170, ico: 'wrench', title: 'CA LA CARTE', w: 640, rows: [r(1, 'încălzești', 'ÎNCĂLZEȘTI'), r(1, 'răcești', 'RĂCEȘTI'), r(1, 'uleiul', 'SCHIMBI ULEIUL LA TIMP')] },
        LIST(aw(2, 'depuneri'), 'DEPUNERI ÎN ADMISIE', [r(3, 'ulei', 'ULEI', 'bad'), r(3, 'mizerie', 'MIZERIE', 'bad'), r(3, 'calamină', 'CALAMINĂ', 'bad')], ew(3, 'calamină') + .3, { w: 560 }),
        KIN(aw(4, 'constatare'), 'ȘI ADMISIA', { size: 150, y: 1180, col: GRN, dur: 1.4 }),
        STAMP(aw(5, 'restricționat'), 'RESTRICȚIONAT ȘI MURDAR') ] };
