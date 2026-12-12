    const M = aw(1, 'Îi') - .06, M2 = aw(2, 'Sper') - .06, HE = upto(aw(2, 'Sper'), 1.0);
    return { tag: 'ÎNAINTE DE DRUM · „A PORNIT, DECI PLECĂM”', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: '„A PORNIT”', y: 1120, size: 130, col: GRN, sparks: true }, { t: aw(0, 'acum') - .03, end: M, txt: 'ACUM 2 SĂPTĂMÂNI', y: 1250, size: 100 },
        { t: aw(1, 'Îi') - .03, end: M2, txt: '„ÎI DAU CURENT”', y: 1120, size: 108 }, { t: aw(1, 'ține') - .03, end: M2, txt: 'ȘI ȚINE PÂNĂ LA MUNTE', y: 1250, size: 86, col: YEL },
        { t: aw(2, 'Sper') - .03, end: HE, txt: 'SPER!', y: 1200, size: 230, col: RED, big: true }],
      stages: [[aw(3, 'Faptul') - .05, 'SEMNELE'], [aw(4, 'Dacă') - .05, 'VERIFICAREA'], [aw(5, 'Programează') - .05, 'DIAGNOZA']],
      tags: { 3: { zgomotul: 'r', pierderea: 'r', martorul: 'r' }, 4: { verifica: 'g' }, 5: { diagnoza: 'g', gratuita: 'g' } },
      items: [ LIST(aw(3, 'motorul'), 'PORNIREA NU LĂMUREȘTE', [r(3, 'zgomotul', 'ZGOMOTUL NOU', 'bad'), r(3, 'pierderea', 'PIERDEREA DE PUTERE', 'bad'), r(3, 'martorul', 'MARTORUL DIN BORD', 'bad')], ew(3, 'apare') + 1.0, { w: 700 }),
        STAMP(aw(4, 'verifică'), 'ÎNAINTE DE DRUM', 'green') ] };
