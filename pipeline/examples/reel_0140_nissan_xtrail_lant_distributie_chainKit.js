// v2 – Reel r0140 – „Sunet metalic la pornire? Nissan X-Trail 1.7 diesel (2021): joc mărit la lanțul de distribuție → kit complet, piese originale” (IMG_0140, un singur clip, fără tăieturi)
// clip: 0–24 compartimentul motor (8–10 fața mașinii, fără plăcuță vizibilă) · 26–37 piesele noi pe banc, în cutii originale · 38–41 uleiul pentru revizie · 42–53 calele (scula de distribuție) · 54–66 compartimentul motor · fără fețe
// Hook: titlu boom în trei trepte pe întrebarea din prima frază („IDENTIFICI UN / SUNET METALIC / LA PORNIRE?”). Fără CTA pe imagine (25.10).
// Schemă nouă: `chainKit` (lanțul de distribuție: joc mărit, sunet metalic → kit complet, piese originale), folosită de două ori: defectul, apoi reparația.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    identifici: aw(0, 'Identifici'), sunet0: aw(0, 'sunet'), metalic0: aw(0, 'metalic'), pornire0: aw(0, 'pornire?'), noi0: aw(0, 'Noi'), constatare0: aw(0, 'constatare'), rezolvarea0: aw(0, 'rezolvarea'),
    nissan: aw(1, 'Nissan'), n17: aw(1, '1.7'), an1: aw(1, 'an'), n2021: aw(1, '2021.'),
    masina2: aw(2, 'Mașină'), piatra: aw(2, 'Piatra'), probleme2: aw(2, 'probleme'), distributie2: aw(2, 'distribuție.'),
    sa3: aw(3, 'S-a'), joc3: aw(3, 'joc'), marit3: aw(3, 'mărit'), lantului3: aw(3, 'lanțului.'), bine3: aw(3, 'Bineînțeles,'),
    sau4: aw(4, 's-au'), piesele4: aw(4, 'piesele'), inlocuirea4: aw(4, 'înlocuirea'), lant4: aw(4, 'lanț,'), fiind4: aw(4, 'fiind'), originale4: aw(4, 'originale.'),
    se5: aw(5, 'Se'), revizie5: aw(5, 'revizie'), pentru5: aw(5, 'Pentru'), kitului5: aw(5, 'kitului'),
    este6: aw(6, 'este'), cale6: aw(6, 'cale'), motorizarea6: aw(6, 'motorizarea'),
    aceasta7: aw(7, 'aceasta.'), urmand7: aw(7, 'Urmând'), demontare7: aw(7, 'demontare'), inlocui7: aw(7, 'înlocui'), kitul7: aw(7, 'kitul'),
    revizia8: aw(8, 'revizia'), masina8: aw(8, 'mașina'), gata8: aw(8, 'gata'),
  };
  // HOOK: „IDENTIFICI UN” → „SUNET METALIC” (impactul mare) → „LA PORNIRE?”
  const B1 = .15, B2 = A.sunet0 - .03, B3 = A.pornire0 - .03, HB = A.noi0 - .1;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0140', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[A.nissan - .1, 'PACIENTUL'], [A.sa3 - .1, 'CAUZA'], [A.sau4 - .1, 'PIESELE'], [A.urmand7 - .1, 'REPARAȚIA'], [A.revizia8 - .1, 'EXTERNARE']],
    tags: {
      0: { sunet: 'r', metalic: 'r', pornire: 'r', turbo: 'g', constatare: 'g', rezolvarea: 'g' },
      1: { nissan: 'c', xtrail: 'c', 17: 'y', diesel: 'c', 2021: 'y' },
      2: { turbo: 'g', doctor: 'g', probleme: 'r', distributie: 'c' },
      3: { joc: 'r', marit: 'r', lantului: 'c' },
      4: { piesele: 'c', kitului: 'c', distributie: 'c', lant: 'c', originale: 'g' },
      5: { revizie: 'g', completa: 'g', kitului: 'c', complet: 'g', distributie: 'c' },
      6: { necesar: 'y', cale: 'c' },
      7: { demontare: 'y', completa: 'y', inlocui: 'g', kitul: 'c', complet: 'g', distributie: 'c' },
      8: { revizia: 'g', completa: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'IDENTIFICI UN', y: 600, size: 112, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'SUNET METALIC', y: 820, size: 132, col: '#FF3B30', from: 3.8, sh: 24, ca: 30, bg: 1, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'LA PORNIRE?', y: 1030, size: 130, col: '#FFD21F', from: 2.8, sh: 16, ca: 20, riser: false, bg: .8 },
      // ---- ce face Turbo Doctor (ca la Ford #0046)
      { k: 'list', t0: A.noi0 - .05, t1: A.nissan - .3, ico: 'stethoscope', title: 'TURBO DOCTOR TE POATE AJUTA', rows: [[A.constatare0, 'CONSTATARE'], [A.rezolvarea0, 'REZOLVAREA PROBLEMEI']] },
      // ---- fișa pacientului
      { k: 'file', t0: A.nissan - .1, t1: A.sa3 - .3, no: '0140', ecg: 'crit', rows: [[A.nissan, 'PACIENT', 'NISSAN X-TRAIL', 'c', 'automobile'], [A.n17, 'MOTOR', '1.7 DIESEL', 'y', 'gear'],
        [A.an1, 'AN FABRICAȚIE', '2021', 'y', 'calendar'], [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.probleme2, 'PROBLEME', 'DISTRIBUȚIE', 'r', 'warning'],
        [A.distributie2 + .5, 'SIMPTOM', 'SUNET METALIC LA PORNIRE', 'r', 'bell']] },
      // ---- cauza: joc mărit al lanțului (schemă sus)
      { k: 'schem', t0: A.sa3 - .05, t1: A.bine3 - .25, top: 268, h: 440, type: 'chainKit', title: 'SCHEMĂ · DISTRIBUȚIA PE LANȚ', sub: 'CAUZA',
        stepNames: ['CONSTATARE', 'DEFECT'], steps: [[A.sa3 - .05, 'S-a identificat...', '', 'ok'], [A.joc3 - .05, 'Un joc mărit al lanțului', 'r', 'slack']],
        sfx: [[A.marit3, 'impact', .5]] },
      { k: 'kin', t: A.marit3 - .03, dur: 1.4, txt: 'JOC MĂRIT!', col: '#FF3B30', y: 1100, size: 160, rot: -4 },
      // ---- piesele: kit de distribuție pe lanț, originale (pe banc)
      { k: 'chip', t0: A.sau4 - .05, t1: A.se5 - .3, y: 330, ph: [[A.sau4 - .05, 'package', 'PIESELE NECESARE: COMANDATE', 'blue'], [A.inlocuirea4 - .05, 'hammer_and_wrench', 'KIT DE DISTRIBUȚIE PE LANȚ', 'yellow']] },
      { k: 'scan', t0: A.piesele4 - .05, t1: A.se5 - .35, box: [300, 700, 720, 900], lab: 'VERIFICARE PIESE...', lab2: 'PIESE ORIGINALE', at2: A.originale4 - .03, col2: '#4ADE80', labBelow: false },
      // ---- revizia
      { k: 'chip', t0: A.se5 - .05, t1: A.pentru5 - .3, y: 330, ph: [[A.se5 - .05, 'oil_drum', 'ȘI REVIZIE COMPLETĂ LA MOTOR', 'green']] },
      // ---- calele pentru distribuție
      { k: 'def', t0: A.pentru5 - .05, t1: A.urmand7 - .3, term: 'CALE DE DISTRIBUȚIE', text: 'Scule speciale care țin arborii în poziția corectă la montajul distribuției.' },
      { k: 'scan', t0: A.cale6 - .1, t1: A.aceasta7 + .6, box: [140, 860, 760, 620], lab: 'SCULĂ SPECIALĂ...', lab2: 'NECESARĂ PENTRU ACEST MOTOR', at2: A.motorizarea6 - .03, col2: '#62D8FF', labBelow: false },
      // ---- reparația: aceeași schemă, kitul complet
      { k: 'schem', t0: A.urmand7 - .05, t1: A.revizia8 - .3, top: 268, h: 440, type: 'chainKit', title: 'SCHEMĂ · DISTRIBUȚIA PE LANȚ', sub: 'REPARAȚIA',
        stepNames: ['DEMONTARE', 'SOLUȚIA'], steps: [[A.urmand7 - .05, 'Demontare completă', 'y', 'slack'], [A.inlocui7 - .05, 'Se înlocuiește kitul complet de distribuție', 'g', 'kit']],
        sfx: [[A.inlocui7, 'shimmer', .45]] },
      // ---- externarea
      { k: 'list', t0: A.revizia8 - .1, t1: A.gata8 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE', rows: [[A.revizia8, 'REVIZIE COMPLETĂ LA MOTOR']] },
      { k: 'stamp', t: A.gata8 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · DISTRIBUȚIE', ico: 'stethoscope',
        rows: [[SEND + .35, 'bell', 'Sunet metalic la pornire? Verifică lanțul de distribuție'], [SEND + 1.15, 'hammer_and_wrench', 'La joc mărit se schimbă tot kitul, cu piese originale'],
          [SEND + 1.95, 'wrench', 'Montajul se face cu calele potrivite motorizării']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 820, r: 760, n: 2, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .5 }, { k: 'punch', t: B3, a: .1, sh: 20 }, { k: 'shock', t: B3 + .01, x: 540, y: 1030, r: 560, n: 1, col: '#FFD21F' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'glitch', t: A.nissan - .15, d: .12 }, { k: 'punch', t: A.probleme2, a: .05 }, { k: 'glitch', t: A.sa3 - .15, d: .12 }, { k: 'flash', t: A.marit3 - .12, a: .3 }, { k: 'punch', t: A.marit3 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.sau4 - .15, d: .12 }, { k: 'punch', t: A.originale4, a: .05 }, { k: 'glitch', t: A.se5 - .15, d: .12 }, { k: 'glitch', t: A.pentru5 - .15, d: .12 },
      { k: 'glitch', t: A.urmand7 - .15, d: .12 }, { k: 'punch', t: A.inlocui7, a: .06 }, { k: 'glitch', t: A.revizia8 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata8, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 820, 8, 560, 1.7], [A.marit3 + .02, 540, 1100, 6, 300, .9], [A.gata8, 540, 520, 6, 330, .8]],
  };
};
