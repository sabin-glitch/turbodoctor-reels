    const M = aw(1, 'Mașina') - .06, M2 = aw(2, 'Lasă') - .06, B = upto(aw(2, 'Până'), 1.8);
    return { stk: 'automobile', tag: 'DE SĂRBĂTORI · DRUMUL DE ÎNTOARCERE', hookEnd: M2,
      hook: [{ t: .06, end: M, txt: 'AI AJUNS LA AI TĂI', y: 1150, size: 100, col: GRN, sparks: true }, { t: aw(1, 'Mașina') - .03, end: M2, txt: 'MAȘINA FACE FIGURI', y: 1200, size: 100, col: RED, big: true }],
      booms: [{ t: aw(2, 'Până') - .03, end: B, txt: '„PÂNĂ DE SĂRBĂTORI', y: 1120, size: 92 }, { t: aw(2, 'o') - .03, end: B, txt: 'O REZOLV”', y: 1255, size: 130, col: YEL }],
      stages: [[aw(3, 'Dacă') - .05, 'VACANȚA'], [aw(4, 'Nu') - .05, 'LOCAȚIILE'], [aw(5, 'Contactează') - .05, 'DISPONIBILITATEA']],
      tags: { 3: { repara: 'g', vacanta: 'y' }, 5: { disponibilitatea: 'g' } },
      items: [ FILE(aw(3, 'Dacă'), ['MAȘINA TA, ÎN VACANȚĂ', f(3, 'Moldova', 'TRASEU', 'BUCUREȘTI → MOLDOVA', 'y', 'automobile'), f(3, 'repara', 'SE POATE REPARA', 'CÂT EȘTI PLECAT', 'g', 'stethoscope')], { ecg: 'ok' }),
        LIST(aw(4, 'locații'), 'LOCAȚII ȘI ÎN', [r(4, 'Iași', 'IAȘI'), r(4, 'Galați', 'GALAȚI'), r(4, 'Piatra', 'PIATRA NEAMȚ')], ew(4, 'Neamț') + .2, { w: 520 }) ] };
