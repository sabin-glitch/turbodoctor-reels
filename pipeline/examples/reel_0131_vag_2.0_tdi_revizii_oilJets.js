// v2 – Reel r0131 – „Rezultatul reviziilor la 20–30.000 km: VAG 2.0 TDI cu probleme pe bloc motor, compresie și șprițuitoarele de ungere → chiulasă nouă, bloc recondiționat” (IMG_0131, un singur clip, fără tăieturi)
// clip: 0–25 chiulasa (de aproape, apoi pe banc) · 26–31 cuzineții și pistolul pneumatic · 32–41 blocul motor cu arborele cotit · 42–47 pistoanele · 48–67 anexele pe banc · 68–75 mașina fără motor · fără fețe
// Hook: titlu boom în trei trepte pe prima frază („REZULTATUL / REVIZIILOR LA / 20–30.000 KM”), impactul mare pe cifră. Fără CTA pe imagine (25.10).
// Schemă nouă: `oilJets` (șprițuitoarele de ungere: ulei pulverizat sub piston; problema pe ele). Apoi `valvetrain` (din reelul 0086) în modul „piese noi” pentru chiulasa nouă.
// „Șprițuitoarele” = cuvântul auzit în clip (Whisper/Parakeet: „șpițuitoarele”); de confirmat cu Sabin.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    rezultatul: aw(0, 'Rezultatul'), reviziilor: aw(0, 'reviziilor'), n2030: aw(0, '20-30.000'), motorizare0: aw(0, 'Motorizare'),
    masina1: aw(1, 'Mașină'), piatra: aw(1, 'Piatra'), probleme1: aw(1, 'probleme'), bloc1: aw(1, 'bloc'), chiulasa1: aw(1, 'chiulasă.'),
    in2: aw(2, 'În'), problema2: aw(2, 'problemă'), bloc2: aw(2, 'bloc'),
    compresie3: aw(3, 'compresie'), de3: aw(3, 'De'), problema3: aw(3, 'problemă'), sprit3: aw(3, 'șprițuitoarele'),
    ungere4: aw(4, 'ungere.'), chiulasa4: aw(4, 'Chiulasa'), inlocuita4: aw(4, 'înlocuită.'), se4: aw(4, 'Se'), axe4: aw(4, 'axe'), noi4: aw(4, 'noi,'),
    iar5: aw(5, 'iar'), blocul5: aw(5, 'blocul'), recond5: aw(5, 'recondiționat'), motorul5: aw(5, 'Motorul'), lucru5: aw(5, 'lucru.'),
    se6: aw(6, 'Se'), admisie6: aw(6, 'admisie'), evacuare6: aw(6, 'evacuare,'), verificarea6: aw(6, 'verificarea'),
    inclusiv7: aw(7, 'inclusiv'), turbina7: aw(7, 'turbina.'), urmand7: aw(7, 'Urmând'), remontare7: aw(7, 'remontare'), motorul7: aw(7, 'motorul'),
    echipat8: aw(8, 'echipat'), ulterior8: aw(8, 'Ulterior'), probe8: aw(8, 'probe'), adaptarile8: aw(8, 'adaptările'), gata8: aw(8, 'gata'),
  };
  // HOOK: „REZULTATUL” → „REVIZIILOR LA” → „20–30.000 KM” (impactul mare)
  const B1 = .15, B2 = A.reviziilor - .03, B3 = A.n2030 - .03, HB = A.motorizare0 - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0131', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in2 - .1, 'CONSTATARE'], [A.chiulasa4 - .1, 'REPARAȚIA'], [A.se6 - .1, 'ANEXELE'], [A.urmand7 - .1, 'EXTERNARE']],
    tags: {
      0: { reviziilor: 'r', 2030000: 'y', km: 'y', 20: 'y', tdi: 'c', vag: 'c' },
      1: { turbo: 'g', doctor: 'g', probleme: 'r', bloc: 'c', motor: 'c', chiulasa: 'c' },
      2: { problema: 'r', bloc: 'c' },
      3: { motor: 'c', compresie: 'r', problema: 'r', sprituitoarele: 'c' },
      4: { ungere: 'c', chiulasa: 'c', inlocuita: 'y', axe: 'c', came: 'c', noi: 'g', tacheti: 'c', culbutori: 'c' },
      5: { blocul: 'c', motor: 'c', reconditionat: 'g', complet: 'g', lucru: 'y' },
      6: { curatare: 'g', admisie: 'c', complet: 'g', evacuare: 'c', verificarea: 'g', injectie: 'c' },
      7: { turbina: 'c', remontare: 'g', completa: 'g' },
      8: { echipat: 'g', complet: 'g', probe: 'g', drum: 'g', adaptarile: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'REZULTATUL', y: 600, size: 126, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'REVIZIILOR LA', y: 820, size: 134, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .7, glow: 'rgba(255,75,75,.5)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: '20–30.000 KM', y: 1050, size: 156, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in2 - .3, no: '0131', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'MOTOR 2.0 TDI', 'c', 'gear'], [HB + .5, 'FAMILIE', 'GRUPUL VAG', 'c', 'automobile'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.probleme1, 'PROBLEME', 'BLOC MOTOR ȘI CHIULASĂ', 'r', 'warning']] },
      // ---- constatarea
      { k: 'list', t0: A.in2 - .05, t1: A.de3 - .3, ico: 'magnifying_glass_tilted_left', title: 'ÎN URMA CONSTATĂRII', rows: [[A.bloc2, 'PROBLEMĂ PE BLOCUL MOTOR', 'bad'], [A.compresie3, 'PROBLEMĂ DE COMPRESIE', 'bad']] },
      { k: 'kin', t: A.compresie3 - .03, dur: 1.2, txt: 'COMPRESIE!', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- de precizat: șprițuitoarele de ungere (schemă sus)
      { k: 'schem', t0: A.de3 - .05, t1: A.chiulasa4 - .3, top: 268, h: 400, type: 'oilJets', title: 'SCHEMĂ · ȘPRIȚUITOARELE DE UNGERE', sub: 'DE PRECIZAT', P: { h: 400 },
        stepNames: ['ROLUL LOR', 'PROBLEMA'], steps: [[A.de3 - .05, 'Ulei pulverizat sub piston', '', 'ok'], [A.sprit3 - .05, 'O problemă pe partea de șprițuitoarele de ungere', 'r', 'bad']],
        sfx: [[A.sprit3, 'impact', .5]] },
      // ---- chiulasa înlocuită: ax came, tacheți, culbutori noi
      { k: 'schem', t0: A.chiulasa4 - .05, t1: A.iar5 - .3, top: 268, h: 380, type: 'valvetrain', title: 'SCHEMĂ · CHIULASA NOUĂ', sub: 'AX CAME › CULBUTOR › SUPAPĂ',
        P: { labels: { new: ['PIESE NOI', '#4ADE80'] }, newSub: '' },
        stepNames: ['CHIULASA', 'PIESELE'], steps: [[A.chiulasa4 - .05, 'Chiulasa va fi înlocuită', 'y', 'ok'], [A.axe4 - .05, 'Axe cu came noi, tacheți, culbutori', 'g', 'new']],
        sfx: [[A.axe4, 'shimmer', .45]] },
      { k: 'kin', t: A.inlocuita4 - .03, dur: 1.0, txt: 'ÎNLOCUITĂ', col: '#FFD21F', y: 1100, size: 150, rot: -4 },
      // ---- blocul motor recondiționat
      { k: 'pipe', t0: A.iar5 - .1, t1: A.se6 - .3, ico: 'hammer_and_wrench', title: 'BLOC MOTOR · ÎN UNITATEA TURBO DOCTOR',
        steps: [[A.blocul5, 'nutbolt', 'BLOCUL<br>MOTOR'], [A.recond5, 'hammer_and_wrench', 'RECONDIȚIONAT<br>COMPLET'], [A.motorul5, 'wrench', 'DEJA<br>ÎN LUCRU']] },
      // ---- anexele
      { k: 'list', t0: A.se6 - .1, t1: A.urmand7 - .3, ico: 'test_tube', title: 'ȘI ANEXELE MOTORULUI',
        rows: [[A.admisie6, 'ADMISIE: CURĂȚARE COMPLETĂ'], [A.evacuare6, 'EVACUARE: CURĂȚARE'], [A.verificarea6, 'INJECȚIE: VERIFICARE'], [A.inclusiv7, 'INCLUSIV TURBINA']] },
      // ---- externarea
      { k: 'list', t0: A.urmand7 - .1, t1: A.gata8 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare7, 'REMONTARE COMPLETĂ'], [A.echipat8, 'MOTOR ECHIPAT COMPLET'], [A.probe8, 'PROBE DE DRUM'], [A.adaptarile8, 'ADAPTĂRI NECESARE']] },
      { k: 'stamp', t: A.gata8 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'oil_drum', 'Revizii la timp: ungerea protejează blocul și chiulasa'], [SEND + 1.15, 'magnifying_glass_tilted_left', 'Probleme de compresie? Se verifică și ungerea pistoanelor'],
          [SEND + 1.95, 'hammer_and_wrench', 'La chiulasă nouă: ax came, tacheți și culbutori noi']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .45 }, { k: 'punch', t: B2, a: .09, sh: 18 },
      { k: 'flash', t: B3 - .11, a: .75 }, { k: 'punch', t: B3, a: .16, sh: 34 }, { k: 'glitch', t: B3, d: .2 }, { k: 'shock', t: B3 + .01, x: 540, y: 1050, r: 760, n: 2, col: '#FFD21F' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.probleme1, a: .05 }, { k: 'glitch', t: A.in2 - .15, d: .12 }, { k: 'punch', t: A.bloc2, a: .05 }, { k: 'punch', t: A.compresie3, a: .08, sh: 14 },
      { k: 'glitch', t: A.de3 - .15, d: .12 }, { k: 'punch', t: A.sprit3, a: .06 }, { k: 'glitch', t: A.chiulasa4 - .15, d: .12 }, { k: 'punch', t: A.inlocuita4, a: .06 },
      { k: 'glitch', t: A.iar5 - .15, d: .12 }, { k: 'punch', t: A.recond5, a: .05 }, { k: 'glitch', t: A.se6 - .15, d: .12 }, { k: 'glitch', t: A.urmand7 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata8, 'shimmer', .55]],
    bursts: [[B3 + .04, 540, 1050, 8, 560, 1.7], [A.compresie3 + .02, 540, 1100, 6, 300, .9], [A.gata8, 540, 520, 6, 330, .8]],
  };
};
