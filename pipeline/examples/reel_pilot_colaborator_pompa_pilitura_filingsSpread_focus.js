// v2 – PILOT (12.12.2026, trimis lui Sabin spre aprobare, încă neaprobat): clip filmat și montat de un colaborator, „22 · Injecție · Ai schimbat pompa. Pilitura a rămas” (prezentator în cadru tot timpul, 25 fps).
// Sursa: montajul lui, curățat cu tools/pilot_colaborator/clean22.py (subtitrările lui arse scoase prin inpainting, pictograma rotundă scoasă cu o placă curată
// din același cadru, flash-ul galben dintre cadre înlocuit cu stop-cadru, cardul lui de final tăiat). Nimic mutat, nimic repetat: cadrele rulează în ordinea lor.
// Capul lui stă sus în cadru (y 270–770), deci grafica merge pe piept (y 775–1330), sub față, iar subtitrările coboară cu 22 px (capTop 1312), ca să nu atingă panourile.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const BOOMS = (B) => { const items = [], fx = [], bursts = [];
    B.forEach((b, i) => { const big = !!b.big;
      items.push({ k: 'boom', t: b.t, dur: b.end - b.t, txt: b.txt, y: b.y, size: b.size, col: b.col || '#FFFFFF', from: big ? 3.8 : 2.6, sh: big ? 24 : 14, ca: big ? 30 : 18, riser: !!b.riser, rg: b.rg, bg: b.bg ?? (big ? 1 : .6), cg: b.cg, gg: b.gg, glow: b.glow || (big ? undefined : 'rgba(98,216,255,.55)') });
      if (big) fx.push({ k: 'flash', t: b.t - .11, a: .45 });   // blitz scurt doar pe impactul mare
      fx.push({ k: 'punch', t: b.t, a: big ? .14 : .07, sh: big ? 30 : 14 }); if (b.ring !== false) fx.push({ k: 'shock', t: b.t + .01, x: 540, y: b.y, r: b.ring ? b.ring[0] : (big ? 720 : 480), n: b.ring ? b.ring[1] : (big ? 2 : 1), w: b.ring ? b.ring[2] : undefined, col: b.col === '#FF4B4B' ? '#FF4B4B' : '#FFFFFF' });
      if (b.sparks) bursts.push([b.t + .04, 540, b.y, 6, 420, 1.3]); });
    return { items, fx, bursts }; };
  const A = {
    produs: aw(0, 'produs'), pilitura0: aw(0, 'pilitură'), naspa: aw(1, 'Nașpa'),
    ai: aw(2, 'Ai'), schimbat: aw(2, 'schimbat'), carpa: aw(2, 'cârpă'), gata: aw(2, 'gata'),
    nu: aw(3, 'Nu'), arunci: aw(3, 'Arunci'), banii: aw(3, 'banii'),
    daca4: aw(4, 'Dacă'), contaminat: aw(4, 'contaminat'), problema: aw(4, 'problema'), pompa4: aw(4, 'pompa'),
    trebuie: aw(5, 'Trebuie'), rezervor: aw(6, 'Rezervor'), conducte: aw(6, 'conducte'), injectoare: aw(6, 'injectoare'), tot: aw(6, 'tot'), totE: ew(6, 'tot'),
    particulele: aw(7, 'Particulele'), ramase: aw(7, 'rămase'), montateE: ew(7, 'montate'),
    deaceea: aw(8, 'De'), pilitura8: aw(8, 'pilitură'), planifica: aw(8, 'planifică'), intregului: aw(8, 'întregului'), sistemE: ew(8, 'sistem'),
    la9: aw(9, 'La'), curatam: aw(9, 'curățăm'), carburant: aw(9, 'carburant'), situatiiE: ew(9, 'situații'),
  };
  const CUT1 = 2.20, CUT2 = 3.20, CUT4 = 7.96, CUT8 = 17.80, CUT9 = 21.88, CUT10 = 26.56, CUT11 = 30.72;   // tăieturile lui (CUT4: tăietura reală de sub flash-ul galben, refăcut cadru cu cadru: fără stop-cadru, 12.12.2026)
  const HE = CUT1 - .01;            // primele două rânduri stau până la planul apropiat alb-negru („Nașpa!”), unde ar acoperi gura
  const PT = 775;                   // marginea de sus a panourilor: imediat sub barbă
  // hook: prima lui frază, în trei trepte, pe piept (fața rămâne liberă)
  const HB = BOOMS([
    { t: .06, end: HE, txt: 'POMPA DE ÎNALTĂ', y: 1085, size: 118, sparks: true, bg: .5, cg: .25 },
    { t: A.produs - .03, end: HE, txt: 'A PRODUS', y: 1202, size: 96, bg: .3, cg: 0, gg: 0 },
    { t: A.pilitura0 - .03, end: A.naspa - .06, txt: 'PILITURĂ!', y: 1368, size: 215, col: '#FF4B4B', big: true, bg: .6, cg: 0, gg: 0, glow: 'rgba(255,75,75,.6)', ring: [430, 1, 30] },   // fără riser, pocnet și glitch: zgomotul dinaintea lui „pi-” făcea ASR-ul să audă „spiritură”; rămâne bubuitura joasă   // cuvântul-cheie rămâne și peste pauza dinaintea lui „Nașpa!”
  ]);
  // „Nu! Arunci cu banii!”
  const NB = BOOMS([
    { t: A.arunci - .03, end: CUT4, txt: 'ARUNCI', y: 1150, size: 170, bg: .3, cg: 0, gg: 0 },   // doar bubuitura joasă: pocnetul și glitch-ul cădeau pe începutul cuvântului și ASR-ul auzea „Pagunci” (verificat pe mix)
    { t: A.banii - .03, end: CUT4, txt: 'CU BANII!', y: 1335, size: 190, col: '#FF4B4B', big: true, bg: .5, cg: 0, gg: 0, glow: 'rgba(255,75,75,.6)', ring: false },   // fără inele: ar trece peste tăietură
  ]);
  const FS = (o) => Object.assign({ k: 'schem', type: 'filingsSpread', top: PT }, o);
  return {
    capTop: 1312,
    hideCap: [[0, CUT2 + .08], [A.arunci - .12, CUT4 + .08], [A.tot - .08, CUT8 + .08], [CUT9, CUT9 + .08]],   // +.08 după tăietură: altfel ultimul cuvânt al frazei dinainte clipește un cadru pe cadrul nou
    tags: { 0: { pilitura: 'r' }, 2: { pompa: 'c', carpa: 'y', gata: 'y' }, 3: { nu: 'r' }, 4: { contaminat: 'r', particule: 'r', metalice: 'r', depasi: 'r' },
      5: { curatat: 'g', intreg: 'y' }, 6: { rezervor: 'c', conducte: 'c' }, 7: { particulele: 'r', metalice: 'r', ramase: 'r', afecta: 'r', reparate: '', nou: '', montate: '' },
      8: { pilitura: 'r', contaminarea: 'r', intregului: 'y' }, 9: { curatam: 'g', intreg: 'y' }, 10: { reconditionarea: 'g', tarziu: 'r' } },
    hook: { tag: 'ANALIZĂ TEHNICĂ · POMPĂ CU PILITURĂ', end: CUT1 - .04 },
    stages: [[CUT2 + .4, 'GREȘEALA'], [CUT4 + .06, 'CAUZA'], [CUT9 + .1, 'PLANUL'], [CUT10 + .08, 'TRATAMENTUL']],
    items: [
      ...HB.items,
      { k: 'stk', ico: 'fuel_pump', t0: .06, t1: HE - .12, x: 905, y: 330, size: 150, rot: 10 },   // subiectul din primul cadru, fără sunet (12.12.2026)
      { k: 'kin', t: A.naspa - .02, dur: CUT2 - A.naspa - .02, txt: 'NAȘPA!', col: '#FFD21F', y: 1395, size: 230, rot: -5 },
      // greșeala: lista cu ce a făcut, bifată pe vorbele lui; „Nu!” pune X pe „și gata”
      { k: 'list', t0: CUT2 + .08, t1: A.nu + .36, top: 1005, ico: 'wrench', title: 'CE AI FĂCUT', w: 640,
        rows: [[A.schimbat - .04, 'AI SCHIMBAT POMPA'], [A.carpa - .04, 'O CÂRPĂ PE LA FILTRU'], [A.nu, '…ȘI GATA?', 'bad']] },
      ...NB.items,
      { k: 'stk', t0: A.banii + .05, t1: CUT4 - .2, ico: 'money_with_wings', x: 905, y: 1165, size: 150, rot: 8 },
      // cauza: circuitul de motorină, cu pilitura care pleacă din pompă
      FS({ t0: CUT4 + .04, t1: A.tot - .42, title: 'SCHEMĂ · CIRCUITUL DE MOTORINĂ', sub: 'PILITURĂ ÎN SISTEM', stepNames: ['DEFECT', 'EFECT', 'RISC', 'SOLUȚIA', '1', '2', '3'],
        P: { hpTxt: 'ÎNALTĂ PRESIUNE · DE CURĂȚAT', lpTxt: 'JOASĂ PRESIUNE · DE CURĂȚAT',
          focus: [[A.rezervor - .03, 'tank', A.conducte - A.rezervor], [A.conducte - .03, 'pipes', A.injectoare - A.conducte], [A.injectoare - .03, 'inj', A.tot - .42 - A.injectoare]] },
        steps: [[CUT4 + .04, 'Pompa de înaltă produce pilitură', 'r', 'pump'], [A.contaminat - .05, 'Pilitura contaminează instalația', 'r', 'rail'],
          [A.problema - .05, 'Problema poate depăși pompa', 'r', 'inj'], [A.trebuie - .05, 'Trebuie curățat întreg sistemul', 'y', 'lp'],
          [A.rezervor - .03, 'Rezervor', 'y', 'lp'], [A.conducte - .03, 'Conducte', 'y', 'lp'], [A.injectoare - .03, 'Injectoare', 'y', 'lp']] }),
      { k: 'stamp', t: A.pompa4 + .02, t1: A.trebuie - .12, txt: 'CONTAMINAT', col: 'red', x: 822, y: 1150, s: .5, rot: -7 },
      { k: 'kin', t: A.tot - .02, dur: CUT8 - .03 - (A.tot - .02), txt: 'TOT!', col: '#FFD21F', y: 1300, size: 300, rot: -4 },   // dispare înaintea tăieturii lui
      // ce se întâmplă dacă pilitura rămâne
      FS({ t0: A.particulele - .1, t1: CUT9 - .26, title: 'SCHEMĂ · DACĂ PILITURA RĂMÂNE', sub: 'PIESE NOI, PILITURĂ VECHE', stepNames: ['REPARAT', 'RISCUL'],
        P: { hpOkTxt: 'PIESE REPARATE SAU NOI', lpTxt: 'PILITURĂ RĂMASĂ', againTxt: 'AFECTATE DIN NOU' },
        steps: [[A.particulele - .1, 'Particulele metalice rămase...', 'r', 'hpnew'], [A.ramase - .02, '...pot afecta piesele reparate sau noi', 'r', 'again']] }),
      // planul: fișa pacientului
      { k: 'file', t0: CUT9 + .14, t1: CUT10 - .26, top: 800, ecg: 'crit', rows: [[CUT9 + .26, 'PACIENT', 'INJECȚIE DIESEL', '', 'fuel_pump'], [A.pilitura8 - .04, 'DIAGNOSTIC', 'PILITURĂ GĂSITĂ', 'r', 'warning'],
        [A.planifica - .04, 'INTERVENȚIE', 'PLANIFICATĂ DUPĂ CONTAMINARE', 'y', 'stethoscope']], stamp: [A.intregului - .02, 'TOT SISTEMUL', 'red'] },
      // tratamentul: același circuit, curățat
      FS({ t0: CUT10 + .1, t1: CUT11 - .26, title: 'TRATAMENT · LABORATORUL TURBO DOCTOR', sub: 'CURĂȚARE COMPLETĂ', stepNames: ['ÎNAINTE', 'DUPĂ'],
        P: { hpTxt: 'ÎNALTĂ PRESIUNE · PILITURĂ', lpTxt: 'JOASĂ PRESIUNE · PILITURĂ', hpOkTxt: 'ÎNALTĂ PRESIUNE · CURĂȚAT', lpOkTxt: 'JOASĂ PRESIUNE · CURĂȚAT' },
        steps: [[CUT10 + .1, 'Sistem contaminat cu pilitură', 'r', 'lp'], [A.curatam - .03, 'Curățăm întreg sistemul de alimentare', 'g', 'clean']], sfx: [[A.curatam - .03, 'ding', .45]] }),
      { k: 'stamp', t: A.carburant + .02, t1: CUT11 - .3, txt: 'CURĂȚAT COMPLET', col: 'green', x: 822, y: 1140, s: .46, rot: -7 },
    ],
    fx: [...HB.fx, ...NB.fx,
      { k: 'punch', t: A.naspa, a: .05, sh: 8 }, { k: 'punch', t: A.nu, a: .06, sh: 10 },
      { k: 'punch', t: A.tot, a: .09, sh: 12 }, { k: 'punch', t: A.curatam, a: .04 }],   // fără glitch pe tăieturi: benzile lui trec peste față
    sfx: [],
    bursts: HB.bursts,
  };
};
