// v2 – Reel r0118 – „Revizii la 20–30.000 km: Opel Astra H 1.7 diesel, 450.000 km → pierderi de ulei, ungerea turbinei obturată, joc axial și radial” (IMG_0118, un singur clip, fără tăieturi)
// clip: 0–4 furtunul de admisie și bateria · 5–25 compartimentul motor (capacul ECOTEC) · 26–46 zona turbinei, de aproape (intrarea compresorului, țeava răcitorului) · 47–71 compartimentul motor · fără fețe
// Hook: titlu boom în trei trepte pe prima frază („REVIZII LA 20–30.000 KM”), impactul mare pe cifră. Fără CTA pe imagine (25.10).
// Schemă nouă: `turboLube` (ungerea turbinei: alimentarea de la motor, pierderi de ulei, alimentare obturată → lagăre fără ulei); apoi `turboPlay` (joc axial și radial).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    intampinam: aw(0, 'Întâmpinăm'), des0: aw(0, 'des'), revizii: aw(0, 'revizii'), n2030: aw(0, '20-30.000'),
    opel: aw(1, 'Opel'), motorizare1: aw(1, 'motorizare'), n17: aw(1, '1.7'), masina1: aw(1, 'mașină'), aprox: aw(1, 'aproximativ'), n450: aw(1, '450.000'),
    masina2: aw(2, 'Mașină'), piatra: aw(2, 'Piatra'), unde2: aw(2, 'unde'), lipsa2: aw(2, 'lipsă'),
    si3: aw(3, 'și'), sunet3: aw(3, 'sunet'), turbo3: aw(3, 'turbo.'), in3: aw(3, 'În'),
    am4: aw(4, 'am'), pierderi4: aw(4, 'pierderi'), ulei4: aw(4, 'ulei'), ungere4: aw(4, 'ungere'), obturata4: aw(4, 'obturată'),
    bine5: aw(5, 'Bineînțeles,'), in5: aw(5, 'în'), detaliate5: aw(5, 'detaliate'),
    am6: aw(6, 'am'), joc6: aw(6, 'joc'), axial6: aw(6, 'axial'), radial6: aw(6, 'radial'), miezului6: aw(6, 'miezului'),
    turbina7: aw(7, 'Turbina'), demontata7: aw(7, 'demontată'), laboratorul7: aw(7, 'laboratorul'), verificari7: aw(7, 'verificări,'), recond7: aw(7, 'recondiționare,'),
    garantie7: aw(7, 'garanție'), n24: aw(7, '24'), fara7: aw(7, 'fără'),
    sistemul8: aw(8, 'Sistemul'), admisie8: aw(8, 'admisie'), curatat8: aw(8, 'curățat'), motorul8: aw(8, 'Motorul'), revizie8: aw(8, 'revizie'),
    chiar9: aw(9, 'Chiar'), probe9: aw(9, 'probe'), adaptarile9: aw(9, 'adaptările'), gata9: aw(9, 'gata'),
  };
  // HOOK: „DIN CE ÎN CE MAI DES” → „REVIZII LA” → „20–30.000 KM” (impactul mare, pe cifră)
  const B1 = .15, B2 = A.revizii - .03, B3 = A.n2030 - .03, HB = A.opel - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0118', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in3 - .1, 'CONSTATARE'], [A.in5 - .1, 'MIEZUL'], [A.turbina7 - .1, 'TRATAMENT'], [A.chiar9 - .1, 'EXTERNARE']],
    tags: {
      0: { des: 'y', revizii: 'r', 2030000: 'y', km: 'y' },
      1: { opel: 'c', astra: 'c', h: 'c', 17: 'y', diesel: 'c', 450000: 'y', km: 'y' },
      2: { turbo: 'g', doctor: 'g', lipsa: 'r', putere: 'r' },
      3: { sunet: 'r', neconform: 'r', turbo: 'c' },
      4: { pierderi: 'r', ulei: 'r', turbinei: 'c', ungere: 'r', obturata: 'r' },
      5: { turbinei: 'c', detaliate: 'y' },
      6: { joc: 'r', axial: 'r', radial: 'r', miezului: 'c', central: 'c', turbinei: 'c' },
      7: { laboratorul: 'g', verificari: 'g', reconditionare: 'g', garantie: 'g', 24: 'y', luni: 'y', fara: 'g', limita: 'g', kilometri: 'g' },
      8: { admisie: 'c', curatat: 'g', complet: 'g', revizie: 'g', completa: 'g' },
      9: { probe: 'g', drum: 'g', adaptarile: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'DIN CE ÎN CE MAI DES', y: 600, size: 104, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'REVIZII LA', y: 820, size: 150, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .7, glow: 'rgba(98,216,255,.55)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: '20–30.000 KM', y: 1050, size: 156, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      // ---- mașina: kilometrajul, apoi fișa pacientului
      { k: 'stat', t0: HB + .02, t1: A.masina2 - .3, ico: 'counter', title: 'OPEL ASTRA H · 1.7 DIESEL', unit: 'KM', from: 0, to: 450000, step: 1000, at: HB + .35, dur: A.n450 + .1 - (HB + .35), sub: 'APROXIMATIV' },
      { k: 'file', t0: A.masina2 - .1, t1: A.in3 - .3, no: '0118', ecg: 'crit', rows: [[A.masina2, 'PACIENT', 'OPEL ASTRA H', 'c', 'automobile'], [A.masina2 + .15, 'MOTOR', '1.7 DIESEL · ~450.000 KM', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.lipsa2, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'warning'], [A.sunet3, 'SIMPTOM', 'SUNET NECONFORM LA TURBO', 'r', 'bell']] },
      // ---- constatarea: ungerea turbinei (schemă sus)
      { k: 'schem', t0: A.in3 - .05, t1: A.in5 - .25, top: 268, h: 420, type: 'turboLube', title: 'SCHEMĂ · UNGEREA TURBINEI', sub: 'CONSTATARE', P: { h: 420 },
        stepNames: ['UNGEREA', 'DEFECT 1', 'DEFECT 2'],
        steps: [[A.in3 - .05, 'Turbina se unge cu ulei de la motor', '', 'ok'], [A.pierderi4 - .05, 'Pierderi de ulei asupra turbinei', 'r', 'leak'], [A.ungere4 - .05, 'O ungere obturată a turbinei', 'r', 'clog']],
        sfx: [[A.obturata4, 'impact', .55]] },
      { k: 'kin', t: A.obturata4 - .03, dur: 1.4, txt: 'UNGERE OBTURATĂ!', col: '#FF3B30', y: 1100, size: 120, rot: -4 },
      // ---- constatarea mai detaliată: jocul miezului central
      { k: 'schem', t0: A.in5 - .05, t1: A.turbina7 - .3, top: 268, h: 420, type: 'turboPlay', title: 'SCHEMĂ · MIEZUL CENTRAL AL TURBINEI', sub: 'CONSTATARE DETALIATĂ',
        stepNames: ['MIEZUL', 'JOC AXIAL', 'JOC RADIAL'],
        steps: [[A.in5 - .05, 'Constatare mai detaliată: miezul central', '', 0], [A.axial6 - .05, 'Joc axial...', 'r', 1], [A.radial6 - .05, '...și radial', 'r', 2]] },
      { k: 'kin', t: A.axial6 - .03, dur: .7, txt: 'JOC AXIAL', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      { k: 'kin', t: A.radial6 - .03, dur: 1.3, txt: 'ȘI RADIAL!', col: '#FF3B30', y: 1100, size: 150, rot: -4 },
      // ---- tratamentul: turbina în laborator
      { k: 'pipe', t0: A.turbina7 - .1, t1: A.sistemul8 - .3, ico: 'test_tube', title: 'TURBINA · ÎN LABORATORUL TURBO DOCTOR',
        steps: [[A.demontata7, 'wrench', 'DEMONTATĂ'], [A.laboratorul7, 'microscope', 'LABORATOR<br>VERIFICĂRI'], [A.recond7, 'svc_turbo', 'RECONDIȚIO-<br>NARE'], [A.garantie7, 'shield', 'GARANȚIE<br>24 LUNI']] },
      { k: 'kin', t: A.n24 - .02, dur: 1.0, txt: '24 LUNI GARANȚIE', col: '#FFD21F', y: 1100, size: 120, rot: -3 },
      { k: 'kin', t: A.fara7 - .02, dur: 1.3, txt: 'FĂRĂ LIMITĂ DE KM', col: '#4ADE80', y: 1100, size: 110, rot: -3 },
      // ---- admisia + revizia
      { k: 'chip', t0: A.sistemul8 - .05, t1: A.chiar9 - .3, y: 330, ph: [[A.sistemul8 - .05, 'broom', 'ADMISIA: CURĂȚATĂ COMPLET', 'green'], [A.motorul8 - .05, 'oil_drum', 'MOTORUL: REVIZIE COMPLETĂ', 'green']] },
      // ---- externarea
      { k: 'list', t0: A.chiar9 - .1, t1: A.gata9 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE', rows: [[A.probe9, 'PROBE DE DRUM'], [A.adaptarile9, 'ADAPTĂRI NECESARE']] },
      { k: 'stamp', t: A.gata9 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · TURBINĂ', ico: 'stethoscope',
        rows: [[SEND + .35, 'oil_drum', 'Revizii la timp: ungerea turbinei depinde de ulei'], [SEND + 1.15, 'bell', 'Sunet neconform la turbo + lipsă de putere? Diagnoză din timp'],
          [SEND + 1.95, 'broom', 'Turbina recondiționată merge cu admisie curată și revizie']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .45 }, { k: 'punch', t: B2, a: .09, sh: 18 },
      { k: 'flash', t: B3 - .11, a: .75 }, { k: 'punch', t: B3, a: .16, sh: 34 }, { k: 'glitch', t: B3, d: .2 }, { k: 'shock', t: B3 + .01, x: 540, y: 1050, r: 760, n: 2, col: '#FFD21F' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.n450, a: .07, sh: 12 }, { k: 'glitch', t: A.masina2 - .15, d: .12 }, { k: 'punch', t: A.lipsa2, a: .05 }, { k: 'punch', t: A.sunet3, a: .05 },
      { k: 'glitch', t: A.in3 - .15, d: .12 }, { k: 'punch', t: A.pierderi4, a: .05 }, { k: 'flash', t: A.obturata4 - .12, a: .3 }, { k: 'punch', t: A.obturata4 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.in5 - .15, d: .12 }, { k: 'punch', t: A.axial6, a: .07, sh: 12 }, { k: 'punch', t: A.radial6, a: .09, sh: 16 },
      { k: 'glitch', t: A.turbina7 - .15, d: .12 }, { k: 'punch', t: A.n24, a: .04 }, { k: 'glitch', t: A.sistemul8 - .15, d: .12 }, { k: 'glitch', t: A.chiar9 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata9, 'shimmer', .55]],
    bursts: [[B3 + .04, 540, 1050, 8, 560, 1.7], [A.obturata4 + .02, 540, 1100, 6, 300, .9], [A.radial6 + .02, 540, 1100, 6, 300, .9], [A.n24 + .1, 540, 1100, 6, 360, .9], [A.gata9, 540, 520, 6, 330, .8]],
  };
};
