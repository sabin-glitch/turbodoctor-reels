    const M = aw(1, 'Îi') - .06, M2 = aw(2, 'Sper') - .06, HE = upto(aw(2, 'Sper'), 1.0);
    return { stk: 'battery', tag: 'ÎNAINTE DE DRUM · „A PORNIT, DECI PLECĂM”', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: '„A PORNIT”', y: 1120, size: 130, col: GRN, sparks: true }, { t: aw(0, 'acum') - .03, end: M, txt: 'ACUM 2 SĂPTĂMÂNI', y: 1250, size: 100 },
        { t: aw(1, 'Îi') - .03, end: M2, txt: '„ÎI DAU CURENT”', y: 1120, size: 108 }, { t: aw(1, 'ține') - .03, end: M2, txt: 'ȘI ȚINE PÂNĂ LA MUNTE', y: 1250, size: 86, col: YEL },
        { t: aw(2, 'Sper') - .03, end: HE, txt: 'SPER!', y: 1200, size: 230, col: RED, big: true }],
      stages: [[aw(3, 'Faptul') - .05, 'SEMNELE'], [aw(4, 'Dacă') - .05, 'VERIFICAREA'], [aw(5, 'Programează') - .05, 'DIAGNOZA']],
      tags: { 3: { zgomotul: 'r', pierderea: 'r', martorul: 'r' }, 4: { verifica: 'g' }, 5: { diagnoza: 'g', gratuita: 'g' } },
      items: [ { k: 'schem', t0: Math.max(prevCut(aw(3, 'Faptul')) + .12, aw(3, 'Faptul') - .08), t1: stop(aw(3, 'Faptul')), type: 'symptomMap', h: 400, title: 'SCHEMĂ · CE NU LĂMUREȘTE PORNIREA', sub: 'ÎNAINTE DE DRUM',
          P: { h: 400, items: [[aw(3, 'zgomotul') - .04, 'ZGOMOTUL NOU', 'bell'], [aw(3, 'pierderea') - .04, 'PIERDERE DE PUTERE', 'chart_down'], [aw(3, 'martorul') - .04, 'MARTORUL DIN BORD', 'warning', 'DIN CÂND ÎN CÂND']] },
          stepNames: ['PORNEȘTE', 'SIMPTOM', 'SIMPTOM', 'SIMPTOM'],
          steps: [[Math.max(prevCut(aw(3, 'Faptul')) + .12, aw(3, 'Faptul') - .08), 'Pornește, dar nu lămurește...', 'y'], [aw(3, 'zgomotul') - .05, 'Zgomotul nou', 'r'], [aw(3, 'pierderea') - .05, 'Pierderea de putere', 'r'],
            [aw(3, 'martorul') - .05, 'Martorul care apare din când în când', 'r']] },
        STAMP(aw(4, 'verifică'), 'ÎNAINTE DE DRUM', 'green') ] };
