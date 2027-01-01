// v2 – Reel r0185 – „2 litri de ulei la 1000 km?” · Dacia Logan 1.5 dCi, aproximativ 500.000 km: consum foarte mare de ulei → camera endoscopică: problemă pe blocul motor, pe segmenți
// → motor demontat; chiulasa la recondiționare, bloc recondiționat complet, admisie și evacuare curățate, turbina și injecția la laborator → „o nouă viață” (IMG_0185, un singur clip, fără tăieturi, 113 s)
// clip: 0–96 motorul pe stand (chiulasa, blocul) · 97–112 mașina fără motor · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027): boom în trei trepte cu cifra spusă mai târziu și mașina („2 LITRI DE ULEI / LA 1000 KM? / DACIA LOGAN 1.5 dCi”), peste prima frază.
// Scheme: `cylScope` (camera endoscopică › segmenții) și `systemMap` ca protocol de recondiționare. Îndemnul lui vorbit de la final („te așteptăm… diagnoza este gratuită”): subtitrări și un chip, fără alt CTA.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    motorizare0: aw(0, 'Motorizare'), n15: aw(0, '1.5'), dci0: aw(0, 'dCi,'), dacia: aw(0, 'Dacia'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'),
    consum1: aw(1, 'consum'), ulei1: aw(1, 'ulei'), aproximativ1: aw(1, 'aproximativ'), n2: aw(1, '2'), n1000: aw(1, '1000'),
    de2: aw(2, 'De'), masina2: aw(2, 'mașina'), n500: aw(2, '500.000'), in2: aw(2, 'În'), camera2: aw(2, 'camera'),
    am3: aw(3, 'am'), problema3: aw(3, 'problemă'), bloc3: aw(3, 'bloc'), mai3: aw(3, 'mai'), segmenti3: aw(3, 'segmenți.'), motorul3: aw(3, 'Motorul'),
    dezechipat4: aw(4, 'dezechipat'), chiulasa4: aw(4, 'Chiulasa'), trimisa4: aw(4, 'trimisă'), recond4: aw(4, 'recondiționare.'),
    blocul5: aw(5, 'Blocul'), recond5: aw(5, 'recondiționat'), sistemul5: aw(5, 'Sistemul'), evacuare5: aw(5, 'evacuare'), curatare5: aw(5, 'curățare'),
    turbina6: aw(6, 'Turbina'), sistemul6: aw(6, 'sistemul'), trimise6: aw(6, 'trimise'),
    ulterior7: aw(7, 'Ulterior'), remontare7: aw(7, 'remontare,'), motorul7: aw(7, 'motorul'),
    noua8: aw(8, 'nouă'), ceea8: aw(8, 'ceea'), chiulasa8: aw(8, 'chiulasă'), ax8: aw(8, 'ax'), tacheti8: aw(8, 'tacheți,'), simeringuri8: aw(8, 'simeringuri,'), supape8: aw(8, 'supape.'),
    blocul9: aw(9, 'Blocul'), cuzineti9: aw(9, 'cuzineți,'), segmenti9: aw(9, 'segmenți'), urmand9: aw(9, 'Urmând'),
    echipat10: aw(10, 'echipat'), piesele10: aw(10, 'piesele'), iar10: aw(10, 'iar'), probe10: aw(10, 'probe'),
    adaptarile11: aw(11, 'adaptările'), gata11: aw(11, 'gata'), daca11: aw(11, 'Dacă'),
    probleme12: aw(12, 'probleme'), te12: aw(12, 'te'),
  };
  // HOOK: „2 LITRI DE ULEI” (din primele cadre) → „LA 1000 KM?” (impactul mare, pe „1.5”) → „DACIA LOGAN 1.5 dCi” (pe „Dacia”)
  const B1 = .12, B2 = A.n15 - .03, B3 = A.dacia - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0185', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in2 - .1, 'CONSTATARE'], [A.motorul3 - .1, 'PROTOCOL'], [A.ulterior7 - .1, 'REMONTARE'], [A.iar10 - .1, 'EXTERNARE']],
    tags: {
      0: { 15: 'y', dci: 'c', dacia: 'c', logan: 'c', turbo: 'g', doctor: 'g' },
      1: { consum: 'r', foarte: 'r', mare: 'r', ulei: 'r', 2: 'y', litri: 'y', 1000: 'y', kilometri: 'y' },
      2: { 500000: 'y', kilometri: 'y', camera: 'y', endoscopica: 'y' },
      3: { problema: 'r', bloc: 'c', motor: 'c', segmenti: 'r', demontat: 'y' },
      4: { dezechipat: 'y', complet: 'y', chiulasa: 'c', partenerii: 'g', verificari: 'g', reconditionare: 'g' },
      5: { blocul: 'c', motor: 'c', reconditionat: 'g', complet: 'g', admisie: 'c', evacuare: 'c', curatare: 'g', profesionala: 'g', laboratorul: 'g' },
      6: { turbina: 'c', injectie: 'c', laboratorul: 'g', verificari: 'g' },
      7: { remontare: 'g', motorul: 'c' },
      8: { noua: 'g', viata: 'g', chiulasa: 'c', rectificata: 'g', complet: 'g', ax: 'c', came: 'c', tacheti: 'c', simeringuri: 'c', supape: 'c' },
      9: { blocul: 'c', motor: 'c', cuzineti: 'c', segmenti: 'c', noi: 'g' },
      10: { echipat: 'g', complet: 'g', piesele: 'c', probe: 'g', drum: 'g' },
      11: { adaptarile: 'g', gata: 'g', predare: 'g' },
      12: { motorizare: 'c', probleme: 'r', consumul: 'r', ulei: 'r' },
      13: { diagnoza: 'g', gratuita: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: '2 LITRI DE ULEI', y: 590, size: 132, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'LA 1000 KM?', y: 805, size: 178, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'DACIA LOGAN 1.5 dCi', y: 1030, size: 104, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.de2 - .3, no: '0185', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'DACIA LOGAN', 'c', 'automobile'], [HB + .45, 'MOTOR', '1.5 dCi', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.consum1, 'SIMPTOM', 'CONSUM FOARTE MARE DE ULEI', 'r', 'oil_drum'], [A.n2, 'CONSUM', '≈ 2 LITRI LA 1000 KM', 'r', 'droplet']] },
      { k: 'kin', t: A.n2 - .03, dur: 2.2, txt: '2 LITRI / 1000 KM', col: '#FF3B30', y: 1100, size: 100, rot: -4 },
      // ---- kilometrajul
      { k: 'stat', t0: A.de2 - .05, t1: A.in2 - .3, ico: 'counter', title: 'DACIA LOGAN · 1.5 dCi', unit: 'KM', from: 0, to: 500000, step: 1000, at: A.masina2, dur: A.n500 + .45 - A.masina2, sub: 'APROXIMATIV' },
      // ---- constatarea cu camera endoscopică: segmenții (schemă sus)
      { k: 'schem', t0: A.in2 - .05, t1: A.motorul3 - .3, top: 268, h: 420, type: 'cylScope', title: 'SCHEMĂ · CONSTATARE ÎN CILINDRU', sub: 'CAMERA ENDOSCOPICĂ',
        P: { h: 420, labels: { rings: ['PROBLEMĂ PE PARTEA DE SEGMENȚI', '#FF4B4B'] } },
        stepNames: ['CONSTATARE', 'PROBLEMA', 'MAI EXACT'],
        steps: [[A.in2 - .05, 'În urma constatării cu camera endoscopică...', 'y', 'scope'], [A.am3 - .05, 'O problemă pe partea de bloc motor', 'r', 'scope'],
          [A.mai3 - .05, 'Mai exact, pe partea de segmenți', 'r', 'rings']],
        sfx: [[A.segmenti3, 'impact', .5]] },
      { k: 'kin', t: A.segmenti3 - .03, dur: 1.4, txt: 'SEGMENȚI!', col: '#FF3B30', y: 1100, size: 170, rot: -4 },
      // ---- protocolul de recondiționare
      { k: 'schem', t0: A.motorul3 - .05, t1: A.ulterior7 - .3, top: 268, h: 300, type: 'systemMap', title: 'PROTOCOL TURBO DOCTOR · LOGAN 1.5 dCi', sub: 'RECONDIȚIONARE',
        P: {
          nodes: [[150, 70, 'CHIULASĂ', 'gear'], [457, 70, 'BLOC MOTOR', 'nutbolt'], [764, 70, 'TURBINĂ', 'dashing_away'], [300, 210, 'INJECȚIE', 'fuel_pump'], [614, 210, 'ADMISIE', 'broom']],
          links: [[0, 1], [1, 2], [3, 4], [0, 3, true], [2, 4, true]],
          events: [[A.motorul3 - .05, 1, 'bad'], [A.trimisa4, 0, 'lab'], [A.recond5, 1, 'lab'], [A.sistemul5, 4, 'lab'], [A.curatare5, 4, 'ok'], [A.turbina6, 2, 'lab'], [A.sistemul6, 3, 'lab']],
        },
        stepNames: ['MOTORUL', 'CHIULASA', 'BLOCUL', 'ADMISIA', 'TURBINA'],
        steps: [[A.motorul3 - .05, 'Motorul: demontat, urmează a fi dezechipat complet', 'y'], [A.chiulasa4 - .05, 'Chiulasa: la partenerii noștri, verificări și recondiționare', 'y'],
          [A.blocul5 - .05, 'Blocul motor: recondiționat complet în unitatea noastră', 'g'], [A.sistemul5 - .05, 'Admisia și evacuarea: curățare profesională în laborator', 'g'],
          [A.turbina6 - .05, 'Turbina și injecția: trimise deja către laboratorul nostru', 'y']],
        sfx: [[A.curatare5, 'shimmer', .4]] },
      // ---- remontarea: o nouă viață
      { k: 'chip', t0: A.ulterior7 - .05, t1: A.ceea8 - .3, y: 330, ph: [[A.ulterior7 - .05, 'hammer_and_wrench', 'URMEAZĂ: REMONTAREA', 'yellow'], [A.motorul7 - .05, 'sparkles', 'MOTORUL PRIMEȘTE O NOUĂ VIAȚĂ', 'green']] },
      { k: 'kin', t: A.noua8 - .03, dur: 1.6, txt: 'O NOUĂ VIAȚĂ', col: '#4ADE80', y: 1100, size: 136, rot: -3 },
      { k: 'list', t0: A.ceea8 - .1, t1: A.blocul9 - .3, ico: 'sparkles', title: 'O NOUĂ VIAȚĂ · CE INCLUDE',
        rows: [[A.chiulasa8, 'CHIULASĂ RECTIFICATĂ COMPLET'], [A.ax8, 'AX CAME'], [A.tacheti8, 'TACHEȚI'], [A.simeringuri8, 'SIMERINGURI'], [A.supape8, 'SUPAPE']] },
      { k: 'list', t0: A.blocul9 - .1, t1: A.urmand9 - .3, ico: 'nutbolt', title: 'BLOCUL MOTOR', rows: [[A.cuzineti9, 'CUZINEȚI NOI'], [A.segmenti9, 'SEGMENȚI NOI']] },
      { k: 'chip', t0: A.urmand9 - .05, t1: A.iar10 - .3, y: 330, ph: [[A.urmand9 - .05, 'wrench', 'LA FINAL: MOTORUL ECHIPAT COMPLET', 'yellow'], [A.piesele10 - .05, 'package', 'CU PIESELE NECESARE', 'yellow']] },
      // ---- externarea
      { k: 'list', t0: A.iar10 - .1, t1: A.gata11 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE', rows: [[A.probe10, 'PROBE DE DRUM'], [A.adaptarile11, 'ADAPTĂRILE NECESARE']] },
      { k: 'stamp', t: A.gata11 - .05, t1: A.daca11 - .2, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      // ---- îndemnul lui vorbit: subtitrări + un chip
      { k: 'chip', t0: A.daca11 - .05, t1: SEND - .2, y: 330, ph: [[A.daca11 - .05, 'gear', 'AI ȘI TU MOTORUL 1.5 dCi?', 'blue'], [A.probleme12 - .05, 'oil_drum', 'PROBLEME CU CONSUMUL DE ULEI?', 'red'], [A.te12 - .05, 'stethoscope', 'TE AȘTEPTĂM ÎN UNITATEA NOASTRĂ', 'green']] },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'oil_drum', 'Consum mare de ulei? Camera endoscopică arată unde e problema'], [SEND + 1.15, 'nutbolt', 'Problemă pe segmenți: blocul motor se recondiționează complet'],
          [SEND + 1.95, 'sparkles', 'O nouă viață: chiulasă rectificată, cuzineți și segmenți noi']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 805, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1030, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.consum1, a: .05 }, { k: 'punch', t: A.n2, a: .07, sh: 12 }, { k: 'glitch', t: A.de2 - .15, d: .12 }, { k: 'punch', t: A.n500, a: .07, sh: 12 },
      { k: 'glitch', t: A.in2 - .15, d: .12 }, { k: 'flash', t: A.segmenti3 - .12, a: .3 }, { k: 'punch', t: A.segmenti3 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.motorul3 - .15, d: .12 }, { k: 'punch', t: A.recond5, a: .05 }, { k: 'punch', t: A.curatare5, a: .05 }, { k: 'glitch', t: A.ulterior7 - .15, d: .12 },
      { k: 'punch', t: A.noua8, a: .07, sh: 12 }, { k: 'glitch', t: A.ceea8 - .15, d: .12 }, { k: 'glitch', t: A.blocul9 - .15, d: .12 }, { k: 'glitch', t: A.iar10 - .15, d: .12 }, { k: 'glitch', t: A.daca11 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata11, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 805, 8, 560, 1.7], [A.segmenti3 + .02, 540, 1100, 6, 300, .9], [A.noua8 + .02, 540, 1100, 6, 300, .9], [A.gata11, 540, 520, 6, 330, .8]],
  };
};
