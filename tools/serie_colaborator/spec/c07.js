    const HE = upto(aw(0, 'Anunță'), 1.3);
    return { stk: 'speech_balloon', tag: 'DE SĂRBĂTORI · PROGRAMAREA TA', hookEnd: HE,
      hook: [{ t: .06, end: HE, txt: 'PLANURI SCHIMBATE?', y: 1120, size: 100, sparks: true }, { t: aw(0, 'Anunță') - .03, end: HE, txt: 'ANUNȚĂ SERVICE-UL!', y: 1260, size: 104, col: '#FF4B4B', big: true }],
      stages: [[HE + .3, 'TELEFONUL'], [aw(2, 'Intervalul') - .05, 'LOCUL LIBER'], [aw(3, 'Pentru') - .05, 'MODIFICAREA']],
      tags: { 1: { telefon: 'y', timp: 'g' }, 2: { util: 'g', diagnoza: 'c' }, 3: { modificarea: 'y' } },
      items: [ KIN(aw(1, 'telefon'), 'UN TELEFON', { size: 170, y: 1180, dur: 1.3 }),
        { k: 'file', t0: prevCut(aw(2, 'respectiv')) + .12, t1: stop(aw(2, 'respectiv')), top: 800, ecg: 'ok', rows: [[prevCut(aw(2, 'respectiv')) + .25, 'PACIENT', 'ALT ȘOFER', '', 'automobile'],
          [aw(2, 'util') - .04, 'LOCUL TĂU', 'ÎI POATE FI UTIL', 'g', 'calendar'], [aw(2, 'diagnoză') - .04, 'AȘTEAPTĂ', 'O DIAGNOZĂ ÎNAINTE DE PLECARE', 'y', 'stethoscope']] } ] };
