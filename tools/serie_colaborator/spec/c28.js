    const M = aw(0, 'iar') - .06, HE = upto(aw(0, 'mașina'), 1.6);
    return { tag: 'ANALIZĂ TEHNICĂ · ADITIVUL-MINUNE', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'UN FLACON ÎN REZERVOR', y: 1120, size: 88, sparks: true }, { t: aw(0, 'și') - .03, end: M, txt: 'UN FLACON ÎN MOTOR', y: 1240, size: 88 },
        { t: aw(0, 'mașina') - .03, end: HE, txt: 'MAȘINA „CA NOUĂ”?', y: 1200, size: 106, col: RED, big: true }],
      stages: [[aw(2, 'Un') - .05, 'ADITIVUL'], [aw(3, 'Dacă') - .05, 'CAUZA'], [aw(5, 'Pentru') - .05, 'DIAGNOZA']],
      tags: { 2: { nu: 'r', uzate: 'r', defect: 'r' }, 3: { greu: 'r', neregulat: 'r', putere: 'r', cauza: 'y' }, 4: { rau: 'r' }, 5: { diagnoza: 'g', gratuita: 'g' } },
      items: [ KIN(aw(1, 'simplu'), 'DACĂ AR FI AȘA SIMPLU…', { size: 84, y: 1180, dur: 1.6 }),
        LIST(aw(2, 'aditiv'), 'UN ADITIV NU', [r(2, 'înlocuiește', 'ÎNLOCUIEȘTE PIESELE UZATE', 'bad'), r(2, 'repară', 'REPARĂ O POMPĂ', 'bad'), r(2, 'injector', 'REPARĂ UN INJECTOR DEFECT', 'bad')], ew(2, 'defect') + .15, { w: 720 }),
        FILE(aw(3, 'Dacă'), ['MOTORUL TĂU', f(3, 'greu', 'SIMPTOME', 'PORNEȘTE GREU, MERGE NEREGULAT'), f(3, 'aflată', 'DE AFLAT', 'CAUZA', 'y', 'stethoscope')]),
        STAMP(aw(4, 'rău'), 'MAI MULT RĂU DECÂT BINE') ] };
