// v2 – Reel r0190 – „Sunet neconform la injecție? Și lipsă de putere!” · Citroën C5 2.0 HDi: lipsă de putere și sunet neconform pe sistemul de injecție → injecția și turbina la laborator,
// admisia curățată; injectoare recondiționate (garanție 12 luni), turbină recondiționată complet (24 de luni, fără limită de kilometri) (IMG_0190, un singur clip, fără tăieturi, 63 s)
// clip: compartimentul motor · fără fețe (vorbește colegul din Piatra Neamț)
// Hook (01.01.2027): boom în trei trepte cu simptomele spuse mai târziu („SUNET NECONFORM / LA INJECȚIE? / ȘI LIPSĂ DE PUTERE!”), peste prima frază; mașina pe un chip sus.
// Scheme: `systemMap` ca protocol, de două ori: ce pleacă la laborator, apoi ce s-a întors recondiționat (cu garanțiile pe `kin`).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    n20: aw(0, '2.0'), motorizarea0: aw(0, 'motorizarea'), citroen: aw(0, 'Citroën'), c5: aw(0, 'C5,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'),
    unde1: aw(1, 'unde'), lipsa1: aw(1, 'lipsă'), sunet1: aw(1, 'sunet'), neconform1: aw(1, 'neconform'), injectie1: aw(1, 'injecție.'),
    sistemul2: aw(2, 'Sistemul'), demontat2: aw(2, 'demontat'), trimis2: aw(2, 'trimis'), turbina2: aw(2, 'Turbina'),
    demontata3: aw(3, 'demontată'), trimisa3: aw(3, 'trimisă'), recond3: aw(3, 'recondiționare.'),
    urmand4: aw(4, 'Urmând'), sistemul4: aw(4, 'sistemul'), curatat4: aw(4, 'curățat'),
    injectoarele5: aw(5, 'Injectoarele'), recond5: aw(5, 'recondiționate,'), remontate5: aw(5, 'remontate'),
    unde6: aw(6, 'unde'), garantie6: aw(6, 'garanție'), n12: aw(6, '12'), turbina6: aw(6, 'Turbina'), recond6: aw(6, 'recondiționare'),
    unde7: aw(7, 'unde'), garantie7: aw(7, 'garanție'), n24: aw(7, '24'), fara7: aw(7, 'fără'), urmand7: aw(7, 'Urmând'), remontare7: aw(7, 'remontare'), adaptarile7: aw(7, 'adaptările'), probe7: aw(7, 'probe'), gata7: aw(7, 'gata'),
  };
  // HOOK: „SUNET NECONFORM” (din primele cadre) → „LA INJECȚIE?” (impactul mare, pe „motorizarea”) → „ȘI LIPSĂ DE PUTERE!” (pe „Citroën”)
  const B1 = .12, B2 = A.motorizarea0 - .03, B3 = A.citroen - .03, HB = A.unitatea0 - .08;
  const NODES = [[160, 100, 'INJECȚIE', 'fuel_pump'], [457, 100, 'TURBINĂ', 'dashing_away'], [754, 100, 'ADMISIE', 'broom']];
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0190', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.sistemul2 - .1, 'LABORATOR'], [A.injectoarele5 - .1, 'RECONDIȚIONARE'], [A.urmand7 - .1, 'EXTERNARE']],
    tags: {
      0: { 20: 'y', hdi: 'c', citroen: 'c', c5: 'c', turbo: 'g', doctor: 'g' },
      1: { lipsa: 'r', putere: 'r', sunet: 'r', neconform: 'r', injectie: 'c' },
      2: { injectie: 'c', demontat: 'y', laboratorul: 'g', verificari: 'g', turbina: 'c' },
      3: { demontata: 'y', laborator: 'g', constatare: 'g', reconditionare: 'g' },
      4: { admisie: 'c', curatat: 'g', profesional: 'g', laboratorul: 'g' },
      5: { injectoarele: 'c', reconditionate: 'g', remontate: 'g' },
      6: { garantie: 'g', 12: 'y', luni: 'y', turbina: 'c', reconditionare: 'g', completa: 'g' },
      7: { garantie: 'g', 24: 'y', luni: 'y', fara: 'g', limita: 'g', kilometri: 'g', remontare: 'g', completa: 'g', adaptarile: 'g', probe: 'g', drum: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'SUNET NECONFORM', y: 590, size: 124, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'LA INJECȚIE?', y: 800, size: 164, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'ȘI LIPSĂ DE PUTERE!', y: 1020, size: 106, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.n20 - .05, t1: HB - .1, y: 330, ph: [[A.n20 - .05, 'gear', '2.0 HDi', 'blue'], [A.citroen - .05, 'automobile', 'CITROËN C5 · 2.0 HDi', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.sistemul2 - .3, no: '0190', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'CITROËN C5', 'c', 'automobile'], [HB + .45, 'MOTOR', '2.0 HDi', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.lipsa1, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'chart_down'], [A.sunet1, 'SIMPTOM', 'SUNET NECONFORM LA INJECȚIE', 'r', 'bell']] },
      { k: 'kin', t: A.neconform1 - .03, dur: 1.5, txt: 'SUNET NECONFORM', col: '#FF3B30', y: 1100, size: 108, rot: -4 },
      // ---- protocolul: ce pleacă la laborator (schemă sus)
      { k: 'schem', t0: A.sistemul2 - .05, t1: A.injectoarele5 - .3, top: 268, h: 230, type: 'systemMap', title: 'PROTOCOL TURBO DOCTOR · CITROËN C5', sub: 'LA LABORATOR',
        P: { nodes: NODES, links: [[0, 1], [1, 2]],
          events: [[A.sistemul2 - .05, 0, 'bad'], [A.trimis2, 0, 'lab'], [A.trimisa3, 1, 'lab'], [A.sistemul4, 2, 'lab'], [A.curatat4, 2, 'ok']] },
        stepNames: ['INJECȚIA', 'TURBINA', 'ADMISIA'],
        steps: [[A.sistemul2 - .05, 'Sistemul de injecție: demontat și trimis în laboratorul nostru', 'y'], [A.turbina2 - .05, 'Turbina: demontată, în laborator pentru constatare, apoi recondiționare', 'y'],
          [A.urmand4 - .05, 'Sistemul de admisie: curățat profesional în laboratorul nostru', 'g']],
        sfx: [[A.curatat4, 'shimmer', .45]] },
      // ---- ce s-a întors recondiționat, cu garanțiile
      { k: 'schem', t0: A.injectoarele5 - .05, t1: A.urmand7 - .3, top: 268, h: 230, type: 'systemMap', title: 'PROTOCOL TURBO DOCTOR · CITROËN C5', sub: 'RECONDIȚIONARE',
        P: { nodes: NODES, links: [[0, 1], [1, 2]], events: [[0, 0, 'lab'], [0, 1, 'lab'], [0, 2, 'ok'], [A.recond5, 0, 'ok'], [A.recond6, 1, 'ok']] },
        stepNames: ['INJECTOARE', 'TURBINA'],
        steps: [[A.injectoarele5 - .05, 'Injectoarele: deja recondiționate, cu garanție de 12 luni', 'g'], [A.turbina6 - .05, 'Turbina: recondiționare completă, garanție 24 de luni', 'g']],
        sfx: [[A.recond5, 'shimmer', .4], [A.recond6, 'shimmer', .4]] },
      { k: 'kin', t: A.n12 - .03, dur: 1.6, txt: '12 LUNI GARANȚIE', col: '#4ADE80', y: 1100, size: 104, rot: -3 },
      { k: 'kin', t: A.n24 - .03, dur: .9, txt: '24 LUNI GARANȚIE', col: '#4ADE80', y: 1100, size: 104, rot: -3 },
      { k: 'kin', t: A.fara7 - .02, dur: 1.5, txt: 'FĂRĂ LIMITĂ DE KM', col: '#4ADE80', y: 1100, size: 100, rot: -3 },
      // ---- externarea
      { k: 'list', t0: A.urmand7 - .1, t1: A.gata7 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE',
        rows: [[A.remontare7, 'REMONTARE COMPLETĂ'], [A.adaptarile7, 'ADAPTĂRILE NECESARE'], [A.probe7, 'PROBE DE DRUM']] },
      { k: 'stamp', t: A.gata7 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · INJECȚIE ȘI TURBINĂ', ico: 'stethoscope',
        rows: [[SEND + .35, 'bell', 'Sunet neconform la injecție? Sistemul se verifică în laborator'], [SEND + 1.15, 'shield', 'Injectoare recondiționate: garanție 12 luni'],
          [SEND + 1.95, 'shield', 'Turbină recondiționată complet: 24 de luni, fără limită de kilometri']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 800, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1020, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.lipsa1, a: .05 }, { k: 'punch', t: A.neconform1, a: .07, sh: 12 }, { k: 'glitch', t: A.sistemul2 - .15, d: .12 }, { k: 'punch', t: A.trimis2, a: .05 }, { k: 'punch', t: A.trimisa3, a: .05 },
      { k: 'punch', t: A.curatat4, a: .05 }, { k: 'glitch', t: A.injectoarele5 - .15, d: .12 }, { k: 'punch', t: A.n12, a: .07, sh: 12 }, { k: 'punch', t: A.n24, a: .07, sh: 12 }, { k: 'punch', t: A.fara7, a: .06 },
      { k: 'glitch', t: A.urmand7 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata7, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 800, 8, 560, 1.7], [A.n24 + .02, 540, 1100, 6, 300, .9], [A.gata7, 540, 520, 6, 330, .8]],
  };
};
