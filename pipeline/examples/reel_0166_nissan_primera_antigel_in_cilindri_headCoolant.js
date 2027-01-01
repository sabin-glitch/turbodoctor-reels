// v2 – Reel r0166 – „Nu mai pornește? Antigel în cilindrii 3 și 4” · Nissan Primera 2 litri benzină: problemă pe chiulasă, testare de presiune pe vasul de expansiune
// + cameră endoscopică → cilindrii 3 și 4 se inundă cu antigel → chiulasa rectificată, simeringuri noi la supape (IMG_0166, un singur clip, fără tăieturi, 56 s)
// clip: 0–35 blocul motor cu pistoanele, chiulasa demontată · 36–44 chiulasa pe banc · 45–47 punga cu resturi · 48–56 chiulasa și axele cu came · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (cerut de Sabin pe 01.01.2027: „hook puternic, luat din ce spune videoclipul”): boom în trei trepte cu simptomul și cauza spuse mai târziu în clip
// („NU MAI PORNEȘTE? / ANTIGEL / ÎN CILINDRII 3 ȘI 4!”), peste prima frază (mașina și unitatea); mașina apare pe un chip sus, pe vorbele lui.
// Schemă nouă: `headCoolant` (motorul în secțiune cu cămașa de antigel, vasul de expansiune cu testerul de presiune, camera endoscopică; apoi rectificarea și simeringurile),
// folosită de trei ori: constatarea, testarea, reparația. Card de final nou (01.01.2027): harta + „Experți în…” + „Trimite acum un mesaj pe WhatsApp”.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    nissan: aw(0, 'Nissan'), motorizare0: aw(0, 'motorizare'), n2: aw(0, '2'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), din0: aw(0, 'din'), piatra: aw(0, 'Piatra'),
    unde1: aw(1, 'unde'), reclama1: aw(1, 'reclamă'), nu1: aw(1, 'nu'), porni1: aw(1, 'porni.'), in1: aw(1, 'În'), am1: aw(1, 'am'), problema1: aw(1, 'problemă'),
    chiulasa2: aw(2, 'chiulasă,'), respectiv2: aw(2, 'respectiv'), cilindrul2: aw(2, 'cilindrul'), sa2: aw(2, 'S-a'), testare2: aw(2, 'testare'), vasului2: aw(2, 'vasului'), si2b: aw(2, 'și', 1), camera2: aw(2, 'cameră'),
    in3: aw(3, 'în'), unde3: aw(3, 'unde'), cilindrul3: aw(3, 'cilindrul'), cilindrul3b: aw(3, 'cilindrul', 1),
    se4: aw(4, 'se'), inunda4: aw(4, 'inundă'), antigel4: aw(4, 'antigel.'), chiulasa4: aw(4, 'Chiulasa'), rectificata4: aw(4, 'rectificată'),
    la5: aw(5, 'la'), au5: aw(5, 'Au'), inlocuite5: aw(5, 'înlocuite'), simeringurile5: aw(5, 'simeringurile'),
    urmand6: aw(6, 'Urmând'), remontare6: aw(6, 'remontare'), adaptari6: aw(6, 'adaptări'), probe6: aw(6, 'probe'), gata6: aw(6, 'gata'),
  };
  // HOOK: „NU MAI PORNEȘTE?” (din primele cadre) → „ANTIGEL” (impactul mare, pe „motorizare”) → „ÎN CILINDRII 3 ȘI 4!” (pe „mașină”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.masina0 - .03, HB = A.din0 - .05;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0166', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in1 - .1, 'CONSTATARE'], [A.sa2 - .1, 'TESTAREA'], [A.chiulasa4 - .1, 'REPARAȚIA'], [A.urmand6 - .1, 'EXTERNARE']],
    tags: {
      0: { nissan: 'c', primera: 'c', 2: 'y', litri: 'y', benzina: 'c', turbo: 'g', doctor: 'g' },
      1: { nu: 'r', porni: 'r', problema: 'r' },
      2: { chiulasa: 'c', cilindrul: 'c', 3: 'y', 4: 'y', testare: 'g', presiune: 'g', vasului: 'c', expansiune: 'c', camera: 'y', endoscopica: 'y' },
      3: { cilindrilor: 'c', cilindrul: 'c', 3: 'y', 4: 'y' },
      4: { inunda: 'r', antigel: 'r', chiulasa: 'c', rectificata: 'g' },
      5: { inlocuite: 'g', simeringurile: 'c', supape: 'c' },
      6: { remontare: 'g', completa: 'g', adaptari: 'g', probe: 'g', drum: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte (simptomul și cauza, fidel cu ce spune mai târziu)
      { k: 'boom', t: B1, dur: HB - B1, txt: 'NU MAI PORNEȘTE?', y: 590, size: 118, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'ANTIGEL', y: 810, size: 214, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'ÎN CILINDRII 3 ȘI 4!', y: 1050, size: 104, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.nissan - .05, t1: HB - .1, y: 330, ph: [[A.nissan - .05, 'automobile', 'NISSAN PRIMERA', 'blue'], [A.n2 - .05, 'automobile', 'NISSAN PRIMERA · 2 LITRI BENZINĂ', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in1 - .3, no: '0166', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'NISSAN PRIMERA', 'c', 'automobile'], [HB + .45, 'MOTOR', '2 LITRI BENZINĂ', 'y', 'fuel_pump'],
        [HB + .8, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.reclama1, 'SIMPTOM', 'NU MAI PORNEȘTE', 'r', 'warning']] },
      { k: 'kin', t: A.porni1 - .03, dur: 1.0, txt: 'NU PORNEȘTE!', col: '#FF3B30', y: 1100, size: 140, rot: -4 },
      // ---- constatarea: chiulasa, cilindrii 3 și 4 (schemă sus)
      { k: 'schem', t0: A.in1 - .05, t1: A.sa2 - .25, top: 268, h: 420, type: 'headCoolant', title: 'SCHEMĂ · MOTORUL ÎN SECȚIUNE', sub: 'CONSTATAREA',
        stepNames: ['CONSTATARE', 'PROBLEMA', 'UNDE'],
        steps: [[A.in1 - .05, 'În urma constatării...', '', 'ok'], [A.problema1 - .05, 'O problemă pe partea de chiulasă', 'r', 'head'], [A.respectiv2 - .05, 'Respectiv la cilindrul 3 și 4', 'r', 'c34']],
        sfx: [[A.chiulasa2, 'impact', .5]] },
      { k: 'kin', t: A.cilindrul2 - .03, dur: 1.5, txt: 'CILINDRII 3 ȘI 4', col: '#FF3B30', y: 1100, size: 106, rot: -4 },
      // ---- testarea: presiune pe vasul de expansiune, camera endoscopică, rezultatul
      { k: 'schem', t0: A.sa2 - .05, t1: A.chiulasa4 - .3, top: 268, h: 420, type: 'headCoolant', title: 'SCHEMĂ · MOTORUL ÎN SECȚIUNE', sub: 'TESTAREA', P: { sw: A.cilindrul3b - A.unde3 + .05 },
        stepNames: ['TESTARE', 'ENDOSCOP', 'IDENTIFICAT', 'REZULTAT'],
        steps: [[A.sa2 - .05, 'Testare de presiune asupra vasului de expansiune', 'y', 'press'], [A.si2b - .05, 'Și o cameră endoscopică în capul cilindrilor', 'y', 'scope'],
          [A.unde3 - .05, 'Am identificat: cilindrul 3 și cilindrul 4...', 'r', 'scope'], [A.se4 - .05, '...se inundă cu antigel', 'r', 'flood']],
        sfx: [[A.antigel4, 'impact', .5]] },
      { k: 'kin', t: A.antigel4 - .03, dur: 1.5, txt: 'ANTIGEL!', col: '#FF3B30', y: 1100, size: 180, rot: -4 },
      // ---- reparația: chiulasa rectificată, simeringuri noi la supape
      { k: 'schem', t0: A.chiulasa4 - .05, t1: A.urmand6 - .3, top: 268, h: 420, type: 'headCoolant', title: 'SCHEMĂ · CHIULASA', sub: 'REPARAȚIA',
        stepNames: ['RECTIFICARE', 'SIMERINGURI'],
        steps: [[A.chiulasa4 - .05, 'Chiulasa a fost rectificată la partenerii noștri', 'g', 'skim'], [A.au5 - .05, 'Au fost înlocuite și simeringurile la supape', 'g', 'seals']],
        sfx: [[A.rectificata4 + .75, 'shimmer', .45], [A.simeringurile5, 'shimmer', .4]] },
      // ---- externarea
      { k: 'list', t0: A.urmand6 - .1, t1: A.gata6 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare6, 'REMONTARE COMPLETĂ'], [A.adaptari6, 'ADAPTĂRI NECESARE'], [A.probe6, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata6 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · CHIULASĂ', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Mașina nu mai pornește? Cauza poate fi antigel în cilindri'], [SEND + 1.15, 'magnifying_glass_tilted_left', 'Testul de presiune și camera endoscopică arată unde e problema'],
          [SEND + 1.95, 'hammer_and_wrench', 'Chiulasa se rectifică, iar simeringurile la supape se înlocuiesc']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 810, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1050, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.porni1, a: .07, sh: 12 }, { k: 'glitch', t: A.in1 - .15, d: .12 }, { k: 'punch', t: A.chiulasa2, a: .06 }, { k: 'punch', t: A.cilindrul2, a: .07, sh: 12 },
      { k: 'glitch', t: A.sa2 - .15, d: .12 }, { k: 'punch', t: A.camera2, a: .04 }, { k: 'flash', t: A.antigel4 - .12, a: .3 }, { k: 'punch', t: A.antigel4 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.chiulasa4 - .15, d: .12 }, { k: 'punch', t: A.rectificata4, a: .05 }, { k: 'punch', t: A.simeringurile5, a: .05 }, { k: 'glitch', t: A.urmand6 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata6, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 810, 8, 560, 1.7], [A.antigel4 + .02, 540, 1100, 6, 300, .9], [A.gata6, 540, 520, 6, 330, .8]],
  };
};
