// v2 – Reel „Răspuns pentru Axa Automobile: garanția și corpul străin” (24.12.2026, aprobat și programat pe 24.12 pe cele patru rețele ale
// brandului Turbo Doctor). Cerut de Sabin: filmarea lui (selfie de aproape, 27,1 s, neatinsă) cu comentariul de pe TikTok în partea stângă; după ce
// termină el de vorbit, explicația cu vocea lui din ElevenLabs („Sabin”) pe pozele piesei (prima recondiționare, noiembrie 2025; revenirea în
// garanție, februarie 2026) și pe grafica 3D din Blender (motorul cu 4 cilindri, turbina în secțiune și un cadru nou: bobița care intră în roata
// compresorului). Partea a doua (poze cu mișcare lentă + cadre 3D) e randată de tools/raspuns_poze/build_partb.py și lipită după filmare într-un
// singur video; vocea se pune cu tools/vo_clip/build_vo_clip.py (17 rânduri, orig = cuvintele lui din filmare). out/v2.json:
// {"cuts": false, "speed": 1.0, "music_gain": 0.5, "narrator": true, "orig_gain": 1.0, "orig_duck": 0.0}. Inelele și etichetele urmăresc punctele
// din poze prin out/track_*.json. Pașii: tools/raspuns_poze/README.md.
// Hook: cardul cu textul exact al comentariului, mare, peste filmarea estompată (cardurile mari stau doar pe cadre fără față), apoi autocolant
// compact în stânga (`compact`, `w`). Fără date personale: nu apar AWB-ul, fișa de recepție, telefonul.
// Toate notele se sting cu 0,3 s înainte de tăietură (stingerea durează 0,2–0,25 s): altfel rămân 3–4 cadre peste cadrul următor.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const NAME = 'Axa Automobile', AV = { initial: 'A', col: '#475569' };
  const M = s => `<mark>${s}</mark>`;
  const TXT = 'Garanția e o poveste frumoasă. Nu se întâmplă niciodată. Vor invoca " corp străin aspirat în admisie" ( la o mașină 2020 ! , ce putea să tragă ? Piulițe ? Radiatorul ? ) Montaj în service autorizat cu facturi, garanții și tot ce trebuie. Granița lor este praf în ochi, miez China de proatsa calitate, se dezintegrează în mers. Nu recomand. Voi alegeți.';
  const TXT_HL = `${M('Garanția e o poveste frumoasă. Nu se întâmplă niciodată.')} Vor invoca " ${M('corp străin aspirat în admisie')}" ( la o mașină 2020 ! , ce putea să tragă ? Piulițe ? Radiatorul ? ) Montaj în service autorizat cu facturi, garanții și tot ce trebuie. Granița lor este praf în ochi, miez China de proatsa calitate, ${M('se dezintegrează în mers.')} Nu recomand. Voi alegeți.`;
  const BIG_END = 3.42, MINI = 3.05, SX = 24, SY = 150, B = 27.1;
  const RED = '#FF4B4B', YEL = '#FFD21F', GRN = '#4ADE80', CY = '#62D8FF';
  const W = n => (x, k) => aw(n, x, k);                 // cuvântul x din rândul n de voice-over (fereastra n)
  const w1 = W(1), w2 = W(2), w3 = W(3), w4 = W(4), w5 = W(5), w6 = W(6), w7 = W(7), w8 = W(8), w9 = W(9), w10 = W(10), w11 = W(11), w12 = W(12), w13 = W(13), w14 = W(14), w15 = W(15), w16 = W(16), w17 = W(17);
  const S = {   // tăieturile părții a doua (tools/raspuns_poze/shots.py)
    s1: 27.10, s2: 32.30, s3: 35.25, s4: 39.45, s5: 44.00, s6a: 50.80, s6b: 55.05, s7: 58.15, s8: 63.25, s9: 70.15, s10: 72.95, s11a: 78.85, s11b: 82.55,
    s12: 86.85, s13a: 93.00, s13b: 96.05, s14: 99.95, s15: 107.00, s16: 114.42, s17a: 117.85, s17b: 122.50 };
  const HITS = [0, 1, 2, 3, 4, 5].map(k => S.s10 + (60 + 20 * k) / 30);       // lovitura fiecărei palete, în animația încetinită
  const HITB = [0, 1].map(k => S.s13a + (56 + 20 * k) / 30);
  const ring6 = (sid, t, dt, t1, r, col) => [1, 2, 3, 4, 5, 6].map((q, i) => ({ k: 'ring', t0: t + i * dt, t1, track: `track_${sid}_e${q}`, r, col }));
  return {
    hook: { tag: 'RĂSPUNS LA COMENTARIU', l1: '', l2: '', car: '', end: MINI - .05 },   // eticheta dispare înainte să se micșoreze cardul
    tags: {
      0: { comentarii: 'y', istoricul: 'c', corect: 'g', craciunului: 'y', larg: 'y', garantie: 'y', corp: 'r', strain: 'r', admisie: 'c', noiembrie: 'y', februarie: 'y' },
      1: { noiembrie: 'y', roase: 'r', ulei: 'r', complet: 'g', miez: 'g', nou: 'g' }, 2: { februarie: 'y', revenit: 'y' }, 3: { toate: 'r', lovite: 'r', muchie: 'r', aerul: 'c' },
      4: { intreaga: 'g', dezintegrat: 'g', piulita: 'c', intacte: 'g' }, 5: { microscop: 'c', strivita: 'r', deformat: 'r', lovitura: 'r', uzura: 'y' },
      6: { curata: 'g', frecat: 'r' }, 7: { '2020': 'y' }, 8: { tot: 'y', aerul: 'c' }, 9: { orice: 'y', aerul: 'c', loveste: 'r', muchia: 'r', toate: 'r' },
      10: { 'foarte': 'y', putin: 'y', atinse: 'y', surub: 'r', piulita: 'r' }, 11: { mic: 'y', bobita: 'y', copaci: 'g', parbriz: 'c' }, 12: { defectul: 'r', '100000': 'y', rotatii: 'y' },
      13: { masina: 'y', reconditionare: 'c', obiectul: 'r', garantiei: 'r' }, 14: { distribuitor: 'c', nimeni: 'r', lovita: 'r' }, 15: { inginer: 'y', mecanic: 'y' },
      16: { alaturi: 'g', clientii: 'g' }, 17: { realitatea: 'y', tehnica: 'y', solutie: 'g', plata: 'g', convenabila: 'g' },
    },
    items: [
      // ================= PARTEA A: clipul lui Sabin =================
      { k: 'comment', t0: .08, t1: BIG_END, name: NAME, ...AV, y: 292, s: 1.0, text: TXT_HL, mini: MINI, miniX: SX, miniY: SY, miniS: .495 },
      { k: 'comment', compact: true, w: 640, t0: BIG_END - .02, t1: B - .3, mini: BIG_END - .6, miniX: SX, miniY: SY, miniS: .65, name: NAME, ...AV, text: TXT },
      { k: 'chip', t0: 8.12, t1: 12.0, x: 765, y: 205, ph: [[8.12, 'magnifying_glass_tilted_left', 'VERIFIC ISTORICUL', 'blue']] },
      { k: 'chip', t0: 19.80, t1: B - .3, x: 765, y: 205, ph: [[19.80, 'calendar', 'NOIEMBRIE 2025', 'blue'], [21.50, 'shield', 'REVINE ÎN GARANȚIE', 'yellow'], [24.22, 'warning', 'CORP STRĂIN PE ADMISIE', 'red']] },

      // ================= PARTEA B: pozele piesei =================
      // s1 · noiembrie 2025, roata veche: palete roase, ulei
      { k: 'chip', t0: S.s1 + .2, t1: S.s2 - .3, y: 250, ph: [[S.s1 + .2, 'calendar', 'NOIEMBRIE 2025 · PRIMA RECONDIȚIONARE', ''], [w1('roase') - .5, 'warning', 'PALETE ROASE', 'red'], [w1('ulei') - .05, 'oil_drum', 'ULEI PE COMPRESOR', 'red']] },
      { k: 'ring', t0: w1('roase') - .48, t1: S.s2 - .3, track: 'track_s1_edge', r: 105, col: RED },
      { k: 'ring', t0: w1('ulei') - .03, t1: S.s2 - .3, track: 'track_s1_oil', r: 150, col: RED },
      // s2 · turbina recondiționată
      { k: 'chip', t0: S.s2 + .12, t1: S.s3 - .3, y: 250, ph: [[S.s2 + .12, 'check_mark_button', 'RECONDIȚIONATĂ COMPLET', 'green'], [w1('miez') - .08, 'gear', 'MIEZ NOU', 'green']] },
      // s3 · februarie 2026, revine; ne uităm la roată
      { k: 'chip', t0: S.s3 + .12, t1: S.s4 - .3, y: 250, ph: [[S.s3 + .12, 'calendar', 'FEBRUARIE 2026 · REVINE ÎN GARANȚIE', ''], [w2('Uitați-vă') - .05, 'magnifying_glass_tilted_left', 'ROATA COMPRESORULUI', 'blue']] },
      { k: 'ring', t0: w2('roata') - .05, t1: S.s4 - .3, track: 'track_s3_wheel', r: 400, col: CY },
      // s4 · toate cele 6 palete, lovite pe muchie
      { k: 'chip', t0: S.s4 + .12, t1: S.s5 - .3, y: 250, ph: [[S.s4 + .12, 'warning', 'TOATE PALETELE: LOVITE PE MUCHIE', 'red'], [w3('exact') - .05, 'dashing_away', 'MUCHIA PE UNDE INTRĂ AERUL', 'blue']] },
      ...ring6('s4', w3('paletele'), .2, S.s5 - .3, 92, RED),
      // s5 · miezul scos: roata întreagă
      { k: 'chip', t0: S.s5 + .12, t1: S.s6a - .3, y: 250, ph: [[S.s5 + .12, 'hammer_and_wrench', 'AM SCOS MIEZUL', ''], [w4('Roata') - .05, 'check_mark_button', 'ROATA ESTE ÎNTREAGĂ', 'green'], [w4('nu') - .05, 'check_mark_button', 'NU S-A DEZINTEGRAT', 'green']] },
      { k: 'call', t0: w4('piulița') - .1, t1: S.s6a - .3, track: 'track_s5_nut', lab: [470, 480], h: 'PIULIȚA', v: 'INTACTĂ', col: 'green' },
      { k: 'call', t0: w4('restul') - .1, t1: S.s6a - .3, track: 'track_s5_blade', lab: [585, 1245], h: 'RESTUL PALETELOR', v: 'INTACTE', col: 'green' },
      // s6 · la microscop
      { k: 'chip', t0: S.s6a + .12, t1: S.s6b - .3, y: 250, ph: [[S.s6a + .12, 'microscope', 'LA MICROSCOP', ''], [w5('muchia') - .05, 'microscope', 'MUCHIA: STRIVITĂ', 'red'], [w5('cu') - .05, 'microscope', 'METAL DEFORMAT', 'red']] },
      { k: 'chip', t0: S.s6b + .12, t1: S.s7 - .3, y: 250, ph: [[S.s6b + .12, 'microscope', 'MUCHIA PALETEI, MĂRITĂ', '']] },
      { k: 'stamp', t: w5('lovitură') - .02, t1: S.s7 - .3, txt: 'LOVITURĂ,<br>NU UZURĂ', col: 'red', x: 330, y: 1085, s: .74, rot: -8 },
      // s7 · carcasa compresorului: curată
      { k: 'chip', t0: S.s7 + .12, t1: S.s8 - .3, y: 250, ph: [[S.s7 + .12, 'check_mark_button', 'CARCASA ESTE CURATĂ', 'green'], [w6('Dacă') - .05, 'thinking_face', 'DACĂ CEDA MIEZUL…', ''], [w6('roata') - .05, 'warning', 'ROATA AR FI FRECAT AICI', 'yellow']] },
      { k: 'call', t0: S.s7 + .3, t1: w6('roata') - .2, track: 'track_s7_wall1', lab: [560, 640], h: 'PERETELE CARCASEI', v: 'FĂRĂ URME DE FRECARE', col: 'green' },
      { k: 'ring', t0: w6('roata') - .03, t1: S.s8 - .3, track: 'track_s7_wall1', r: 120, col: YEL },
      { k: 'ring', t0: w6('roata') + .15, t1: S.s8 - .3, track: 'track_s7_wall2', r: 120, col: YEL },

      // ================= grafica 3D =================
      // s8 · motorul: „ce putea să tragă o mașină din 2020?”
      { k: 'comment', t0: S.s8 + .12, t1: w8('Tot') - .35, name: NAME, ...AV, y: 150, s: .86, head: `Din comentariul de la <b>${NAME}</b>`, text: '( la o mașină 2020 ! , ce putea să tragă ? Piulițe ? Radiatorul ? )' },
      { k: 'chip', t0: w8('Tot') - .02, t1: S.s9 - .3, y: 250, ph: [[w8('Tot') - .02, 'dashing_away', 'MOTORUL TRAGE AER', 'blue']] },
      // s9 · turbina în secțiune: aerul trece prin roata compresorului
      { k: 'chip', t0: S.s9 + .1, t1: S.s10 - .3, y: 330, ph: [[S.s9 + .1, 'dashing_away', 'TOT AERUL TRECE PRIN COMPRESOR', 'blue']] },
      { k: 'call', t0: S.s9 + .3, t1: S.s10 - .3, p: [311, 975], lab: [400, 520], h: 'PE AICI TRECE TOT AERUL', v: 'ROATA COMPRESORULUI' },
      // s10 · încetinit: obiectul intră cu aerul și fiecare paletă îl lovește
      { k: 'chip', t0: S.s10 + .12, t1: S.s11a - .3, y: 300, ph: [[S.s10 + .12, 'dashing_away', 'ORICE INTRĂ ODATĂ CU AERUL…', 'blue'], [HITS[0], 'collision', 'LOVEȘTE MUCHIA PALETELOR', 'red'], [w9('Pe') - .05, 'collision', 'PE TOATE, UNA DUPĂ ALTA', 'red']] },
      { k: 'call', t0: S.s10 + .2, t1: HITS[1] - .17, track: 'track_s10_obj', lab: [640, 1215], h: 'CORP STRĂIN', v: 'INTRĂ CU AERUL', col: 'yellow' },
      { k: 'call', t0: HITS[1] + .08, t1: S.s11a - .3, track: 'track_s10_hit', lab: [650, 1215], h: 'AICI LOVEȘTE', v: 'MUCHIA PALETEI', col: 'red' },
      // s11a · înapoi la poze: foarte puțin atinse
      { k: 'chip', t0: S.s11a + .12, t1: S.s11b - .3, y: 250, ph: [[S.s11a + .12, 'magnifying_glass_tilted_left', 'PALETELE DUMNEAVOASTRĂ', ''], [w10('foarte,') - .05, 'magnifying_glass_tilted_left', 'FOARTE, FOARTE PUȚIN ATINSE', 'yellow']] },
      { k: 'ring', t0: w10('foarte,') - .03, t1: S.s11b - .3, track: 'track_s11a_a', r: 100, col: YEL },
      { k: 'ring', t0: w10('foarte,') + .12, t1: S.s11b - .3, track: 'track_s11a_b', r: 100, col: YEL },
      { k: 'ring', t0: w10('foarte,') + .27, t1: S.s11b - .3, track: 'track_s11a_f', r: 100, col: YEL },
      // s11b · nu un șurub, nu o piuliță
      { k: 'chip', t0: S.s11b + .12, t1: S.s12 - .3, y: 250, ph: [[S.s11b + .12, 'thinking_face', 'MAI MULT CA SIGUR…', ''], [w10('nu') - .05, 'nutbolt', 'NU UN ȘURUB, NU O PIULIȚĂ', 'red']] },
      // s12 · bobița
      { k: 'chip', t0: S.s12 + .12, t1: S.s13a - .3, y: 300, ph: [[S.s12 + .12, 'magnifying_glass_tilted_left', 'CEVA FOARTE MIC', 'yellow'], [w11('bobiță') - .08, 'leaf', 'DE EXEMPLU, O BOBIȚĂ DIN COPAC', 'green'], [w11('rămân') - .1, 'automobile', 'DIN CELE CARE RĂMÂN LA PARBRIZ', 'green']] },
      { k: 'call', t0: w11('bobiță') - .05, t1: S.s13a - .3, track: 'track_s12_berry', lab: [600, 1230], h: 'CORP STRĂIN FOARTE MIC', v: 'O BOBIȚĂ', col: 'yellow' },
      // s13a · bobița lovită de palete
      { k: 'chip', t0: S.s13a + .12, t1: S.s13b - .3, y: 300, ph: [[S.s13a + .12, 'leaf', 'INCLUSIV AȘA CEVA…', ''], [HITB[0], 'collision', 'POATE CAUZA DEFECTUL', 'red']] },
      // s13b · viteza reală
      { k: 'stat', t0: S.s13b + .15, t1: S.s14 - .3, top: 236, w: 720, title: 'TURBINA SE ÎNVÂRTE LA PESTE', ico: 'stopwatch', from: 0, to: 100000, step: 1000, at: w12('peste') - .15, dur: .8, unit: 'ROT/MIN' },

      // ================= concluzia, pe poze =================
      // s14 · ține de mașină, nu face obiectul garanției
      { k: 'chip', t0: S.s14 + .15, t1: w13('așa') - .1, y: 250, ph: [[S.s14 + .15, 'warning', 'ASTFEL DE PROBLEME POT APĂREA', ''], [w13('Dar') - .05, 'automobile', 'ȚIN DE MAȘINĂ, NU DE RECONDIȚIONARE', 'yellow']] },
      { k: 'stamp', t: w13('nu', 1) - .02, t1: S.s15 - .3, txt: 'NU FACE OBIECTUL<br>GARANȚIEI', col: 'red', x: 540, y: 560, s: .86, rot: -6 },
      // s15 · drumul garanției: distribuitorul
      { k: 'pipe', t0: S.s15 + .12, t1: w14('Și', 1) - .2, top: 236, title: 'DRUMUL UNEI GARANȚII', ico: 'shield', steps: [[S.s15 + .25, 'person_raising_hand', 'CLIENT'], [w14('noi,') - .05, 'svc_turbo', 'TURBO DOCTOR'], [w14('distribuitor.') - .05, 'package', 'DISTRIBUITOR']] },
      { k: 'chip', t0: w14('Și', 1) + .05, t1: S.s16 - .3, y: 250, ph: [[w14('Și', 1) + .05, 'cross_mark', 'NIMENI NU ACCEPTĂ O ROATĂ LOVITĂ', 'red']] },
      ...['a', 'b', 'e', 'f'].map((q, i) => ({ k: 'ring', t0: w14('nimeni') + .1 * i, t1: S.s16 - .3, track: `track_s15_${q}`, r: 84, col: RED })),
      // s16 · se vede cu ochiul liber
      { k: 'chip', t0: S.s16 + .15, t1: S.s17a - .3, y: 250, ph: [[S.s16 + .15, 'eyes', 'SE VEDE CU OCHIUL LIBER', '']] },
      ...ring6('s16', S.s16 + .45, .08, S.s17a - .3, 96, RED),
      // s17 · alături de client + soluția de plată
      { k: 'chip', t0: S.s17a + .2, t1: S.s17b - .3, y: 250, ph: [[S.s17a + .2, 'handshake', 'ALĂTURI DE CLIENȚII NOȘTRI', 'green']] },
      { k: 'list', t0: S.s17b + .12, t1: SEND - .3, top: 250, w: 760, title: 'CE FACEM ÎNTR-UN ASTFEL DE CAZ', ico: 'handshake',
        rows: [[w17('ignora') - .05, 'Nu ignorăm realitatea tehnică'], [w17('soluție') - .05, 'Soluție de plată mult mai convenabilă'], [w17('decât') - .05, 'Sub prețul întreg al reparației']] },
    ],
    fx: [
      { k: 'veil', t0: 0, t1: MINI, a: .9, out: .4 },
      { k: 'flash', t: B, a: .3 }, { k: 'punch', t: w3('lovite'), a: .04 }, { k: 'punch', t: w5('lovitură'), a: .05 },
      ...HITS.map(t => ({ k: 'punch', t, a: .022 })), ...HITB.map(t => ({ k: 'punch', t, a: .03 })),
      { k: 'punch', t: w13('nu', 1), a: .05 },
    ],
    sfx: [[B - .06, 'whoosh', .55], [S.s8 - .05, 'whoosh', .4], [S.s10 - .05, 'whoosh', .35], [S.s11a - .05, 'whoosh', .35], [S.s12 - .05, 'whoosh', .35], [S.s13b - .08, 'whoosh', .6], [S.s14 - .05, 'whoosh', .4],
      ...HITS.map(t => [t, 'tick', .55]), ...HITS.map(t => [t + .005, 'impact', .22]), ...HITB.map(t => [t, 'tick', .6]), ...HITB.map(t => [t + .005, 'impact', .3])],
    bursts: [],
    hideCap: [[B, B + .35]],   // ultimul lui cuvânt („în februarie”) nu rămâne scris peste prima poză, cea din noiembrie
  };
};
