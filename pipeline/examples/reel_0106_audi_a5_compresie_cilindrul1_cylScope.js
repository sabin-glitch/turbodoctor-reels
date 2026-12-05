// v2 – Reel r0106 – „Recondiționare completă a motoarelor: Audi A5 2.0 diesel, consum foarte mare de ulei → camera endoscopică: segmenți și cilindri, lipsă de compresie la cilindrul 1” (IMG_0106, un singur clip, fără tăieturi)
// clip: 0–79 compartimentul motor, Audi A5 2.0 TDI (5–7 grila, fără plăcuță vizibilă) · fără fețe
// Hook: titlu boom în patru trepte pe prima frază („DIN CE ÎN CE MAI DES / RECONDIȚIONARE / COMPLETĂ / A MOTOARELOR”), impactul mare pe „COMPLETĂ”. Fără CTA pe imagine (25.10):
// îndemnul lui de la final („noi te putem ajuta…”) rămâne doar cu subtitrări; înainte, lista problemelor pe care le enumeră.
// Schemă nouă: `cylScope` (camera endoscopică în cilindru → segmenți și cilindri → compresie pe cilindri, C1 scăzut).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    primim: aw(0, 'Primim'), des0: aw(0, 'des'), recond0: aw(0, 'recondiționare'), completa0: aw(0, 'completă'), motoarelor0: aw(0, 'motoarelor.'), audi: aw(0, 'Audi'),
    motorizare1: aw(1, 'motorizare'), masina1: aw(1, 'mașină'), piatra: aw(1, 'Piatra'), consum1: aw(1, 'consum'), ulei1: aw(1, 'ulei'),
    lipsa2: aw(2, 'lipsă'), in2: aw(2, 'În'), camera2: aw(2, 'camera'), problema2: aw(2, 'problemă'), segmenti2: aw(2, 'segmenți'), cilindri2: aw(2, 'cilindri,'),
    bine3: aw(3, 'bineînțeles'), lipsa3: aw(3, 'lipsă'), compresie3: aw(3, 'compresie'), cilindrul3: aw(3, 'cilindrul'), n1: aw(3, '1.'), motorul3: aw(3, 'Motorul'),
    demontare4: aw(4, 'demontare'), dezechipat4: aw(4, 'dezechipat'), chiulasa4: aw(4, 'Chiulasa'), verificari4: aw(4, 'verificări.'),
    blocul5: aw(5, 'Blocul'), recond5: aw(5, 'recondiționat'), sistemul5: aw(5, 'Sistemul'), curatat5: aw(5, 'curățat'),
    sistemul6: aw(6, 'Sistemul'), injectie6: aw(6, 'injecție'), verificare6: aw(6, 'verificare'), iar6: aw(6, 'Iar'), clipuri6: aw(6, 'clipuri'),
    acesta7: aw(7, 'acesta.'), de7: aw(7, 'De'), consum7: aw(7, 'consum'), admisie7: aw(7, 'admisie,'), evacuare7: aw(7, 'evacuare,'),
    sistem8: aw(8, 'sistem'), noi8: aw(8, 'noi'),
  };
  // HOOK: „DIN CE ÎN CE MAI DES” → „RECONDIȚIONARE” → „COMPLETĂ” (impactul mare) → „A MOTOARELOR”
  const B1 = .15, B2 = A.recond0 - .03, B3 = A.completa0 - .03, B4 = A.motoarelor0 - .03, HB = A.audi - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0106', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in2 - .1, 'CONSTATARE'], [A.motorul3 - .1, 'REPARAȚIA'], [A.sistemul5 - .1, 'ANEXELE'], [A.de7 - .1, 'ATENȚIE']],
    tags: {
      0: { des: 'y', reconditionare: 'g', completa: 'g', motoarelor: 'c', audi: 'c', a5: 'c' },
      1: { 2: 'y', litri: 'y', diesel: 'c', turbo: 'g', doctor: 'g', consum: 'r', foarte: 'r', mare: 'r', ulei: 'r' },
      2: { lipsa: 'r', putere: 'r', camera: 'y', endoscopica: 'y', problema: 'r', segmenti: 'c', cilindri: 'c' },
      3: { lipsa: 'r', compresie: 'r', cilindrul: 'c', numarul: 'y', 1: 'y' },
      4: { demontare: 'y', completa: 'y', dezechipat: 'y', complet: 'y', chiulasa: 'c', verificari: 'g' },
      5: { blocul: 'c', motor: 'c', reconditionat: 'g', complet: 'g', admisie: 'c', evacuare: 'c', curatat: 'g', laboratorul: 'g' },
      6: { injectie: 'c', verificare: 'g', completa: 'g', clipuri: 'y', video: 'y' },
      7: { probleme: 'r', consum: 'r', ulei: 'r', admisie: 'c', evacuare: 'c' },
      8: { injectie: 'c', remedierea: 'g' },
    },
    items: [
      // ---- hook: boom în patru trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'DIN CE ÎN CE MAI DES', y: 560, size: 100, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'RECONDIȚIONARE', y: 760, size: 116, col: '#4ADE80', from: 2.8, sh: 16, ca: 20, riser: false, bg: .7, glow: 'rgba(74,222,128,.55)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'COMPLETĂ', y: 965, size: 168, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B4, dur: HB - B4, txt: 'A MOTOARELOR', y: 1160, size: 118, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in2 - .3, no: '0106', ecg: 'crit', rows: [[A.audi, 'PACIENT', 'AUDI A5', 'c', 'automobile'], [A.motorizare1, 'MOTOR', '2.0 DIESEL', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.consum1, 'SIMPTOM', 'CONSUM FOARTE MARE DE ULEI', 'r', 'oil_drum'], [A.lipsa2, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'warning']] },
      // ---- constatarea cu camera endoscopică (schemă sus)
      { k: 'schem', t0: A.in2 - .05, t1: A.motorul3 - .3, top: 268, h: 420, type: 'cylScope', title: 'SCHEMĂ · CONSTATARE ÎN CILINDRU', sub: 'CAMERA ENDOSCOPICĂ', P: { h: 420, low: 1 },
        stepNames: ['CONSTATARE', 'PROBLEMA', 'COMPRESIA'],
        steps: [[A.in2 - .05, 'Constatare cu camera endoscopică', 'y', 'scope'], [A.problema2 - .05, 'Problemă pe partea de segmenți și cilindri', 'r', 'rings'],
          [A.lipsa3 - .05, 'Lipsă de compresie la cilindrul numărul 1', 'r', 'comp']],
        sfx: [[A.compresie3, 'impact', .5]] },
      { k: 'kin', t: A.cilindrul3 - .03, dur: 1.5, txt: 'CILINDRUL 1!', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- reparația: protocolul
      { k: 'pipe', t0: A.motorul3 - .1, t1: A.sistemul5 - .3, ico: 'hammer_and_wrench', title: 'PROTOCOL DE REPARAȚIE · AUDI A5 2.0',
        steps: [[A.demontare4, 'wrench', 'DEMONTARE<br>COMPLETĂ'], [A.chiulasa4, 'microscope', 'CHIULASA<br>LA VERIFICĂRI'], [A.blocul5, 'nutbolt', 'BLOC MOTOR<br>RECONDIȚIONAT']] },
      { k: 'kin', t: A.recond5 - .02, dur: 1.2, txt: 'RECONDIȚIONAT', col: '#4ADE80', y: 1100, size: 120, rot: -4 },
      // ---- anexele: admisie + evacuare, injecție
      { k: 'list', t0: A.sistemul5 - .1, t1: A.iar6 - .3, ico: 'test_tube', title: 'ÎN LABORATORUL TURBO DOCTOR',
        rows: [[A.sistemul5 + .1, 'ADMISIE ȘI EVACUARE: CURĂȚATE'], [A.injectie6, 'INJECȚIA: VERIFICARE COMPLETĂ']] },
      { k: 'chip', t0: A.iar6 - .05, t1: A.de7 - .3, y: 330, ph: [[A.iar6 - .05, 'camera', 'URMEAZĂ CLIPURI DIN DEMONTARE', 'blue'], [A.clipuri6 - .05, 'camera', 'ȘI DIN REMONTAREA MOTORULUI', 'blue']] },
      // ---- problemele pe care le enumeră (îndemnul lui rămâne doar cu subtitrări)
      { k: 'list', t0: A.de7 - .05, t1: A.noi8 - .25, ico: 'warning', title: 'DACĂ AI PROBLEME PE:',
        rows: [[A.consum7, 'CONSUM DE ULEI'], [A.admisie7, 'ADMISIE'], [A.evacuare7, 'EVACUARE'], [A.sistem8, 'SISTEM DE INJECȚIE']] },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'oil_drum', 'Consum mare de ulei + lipsă de putere? Verifică segmenții și compresia'],
          [SEND + 1.15, 'camera', 'Camera endoscopică vede în cilindru, fără demontare'],
          [SEND + 1.95, 'hammer_and_wrench', 'La recondiționare se verifică și chiulasa, admisia și injecția']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .45 }, { k: 'punch', t: B2, a: .09, sh: 18 },
      { k: 'flash', t: B3 - .11, a: .75 }, { k: 'punch', t: B3, a: .16, sh: 34 }, { k: 'glitch', t: B3, d: .2 }, { k: 'shock', t: B3 + .01, x: 540, y: 965, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B4 - .11, a: .4 }, { k: 'punch', t: B4, a: .08, sh: 16 },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.consum1, a: .06, sh: 10 }, { k: 'punch', t: A.lipsa2, a: .05 }, { k: 'glitch', t: A.in2 - .15, d: .12 }, { k: 'punch', t: A.problema2, a: .05 },
      { k: 'flash', t: A.cilindrul3 - .12, a: .3 }, { k: 'punch', t: A.cilindrul3 - .02, a: .1, sh: 18 }, { k: 'glitch', t: A.motorul3 - .15, d: .12 }, { k: 'punch', t: A.recond5, a: .05 },
      { k: 'glitch', t: A.sistemul5 - .15, d: .12 }, { k: 'glitch', t: A.iar6 - .15, d: .12 }, { k: 'glitch', t: A.de7 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6]],
    bursts: [[B3 + .04, 540, 965, 8, 560, 1.7], [A.cilindrul3 + .02, 540, 1100, 6, 300, .9], [A.recond5 + .05, 540, 1100, 6, 300, .8]],
  };
};
