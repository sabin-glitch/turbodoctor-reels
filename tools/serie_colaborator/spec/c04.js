    const HE = upto(aw(1, 'alt'), 1.2), M = aw(1, 'S-ar') - .08;
    return { stk: 'snowflake', tag: 'ÎNAINTE DE PLECARE · DOAR O DIAGNOZĂ?', hookEnd: HE,
      hook: [{ t: .06, end: M, txt: 'DOAR O DIAGNOZĂ', y: 1120, size: 112, sparks: true }, { t: aw(0, 'plec') - .03, end: M, txt: 'ȘI PLEC LA MUNTE', y: 1250, size: 104, col: '#FFD21F' },
        { t: aw(1, 'alt') - .03, end: HE, txt: 'ALT PLAN?', y: 1200, size: 190, col: '#FF4B4B', big: true }],
      stages: [[HE + .3, 'DIAGNOZA'], [aw(3, 'Dacă') - .05, 'REPARAȚIA'], [aw(5, 'De') - .05, 'RISCUL'], [aw(6, 'Verificarea') - .05, 'SOLUȚIA']],
      tags: { 3: { reparare: 'r', timp: 'r' }, 5: { incurca: 'r', planurile: 'r' }, 6: { timp: 'g', decizie: 'g' } },
      items: [ { k: 'file', t0: HE + .2, t1: stop(aw(3, 'Dacă')), top: 800, ecg: 'crit', rows: [[HE + .3, 'PACIENT', 'MAȘINA TA', '', 'automobile'],
          [aw(2, 'identificăm') - .04, 'DIAGNOZA', 'IDENTIFICĂ PROBLEMA', 'y', 'stethoscope'], [aw(3, 'intervenția') - .04, 'REPARAȚIA', 'ARE TIMPUL EI', 'r', 'warning']] },
        { k: 'list', t0: aw(4, 'Pot') - .05, t1: ew(4, 'montaj') + .1, top: 941, ico: 'wrench', title: 'CE POATE URMA', w: 640,
          rows: [[aw(4, 'măsurători') - .04, 'MĂSURĂTORI'], [aw(4, 'demontare') - .04, 'DEMONTARE'], [aw(4, 'piese') - .04, 'PIESE'], [aw(4, 'verificări') - .04, 'VERIFICĂRI DUPĂ MONTAJ']] },
        { k: 'stamp', t: aw(5, 'încurca'), t1: stop(aw(5, 'încurca')), txt: 'PLANURI ÎNCURCATE', col: 'red', x: 540, y: 1130, s: .5, rot: -7 },
        KIN(aw(6, 'timp'), 'DIN TIMP', { size: 200, y: 1200, col: '#4ADE80', dur: 1.2 }) ] };
