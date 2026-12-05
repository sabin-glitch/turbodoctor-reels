// v2 – Reel r0113 – „Nu te poți deplasa cu mașina? Primim și motoare din extern: motor 1.5 diesel (Opel sau Ford, după 2020), recondiționat complet” (IMG_0113, un singur clip, fără tăieturi)
// clip: 0–7 motorul pe palet (partea cu turbina) · 8–41 motorul pe palet, de sus (injecția) · 42–61 motorul recondiționat, cu turbina, pe palet · fără fețe
// Hook: titlu boom în patru trepte pe prima frază („NU TE POȚI DEPLASA / CU MAȘINA? / PRIMIM ȘI MOTOARE / DIN EXTERN!”). Fără CTA pe imagine (25.10).
// Schemă: `systemMap` ca protocol de recondiționare (nodurile se aprind pe ce enumeră: chiulasă, bloc, admisie, injecție, turbină), ca la Mazda #0062.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    daca: aw(0, 'Dacă'), masina0: aw(0, 'mașina'), primim0: aw(0, 'primim'), extern0: aw(0, 'extern'), recond0: aw(0, 'recondiționare'),
    motorizarea1: aw(1, 'Motorizarea'), n15: aw(1, '1.5,'), opel: aw(1, 'Opel'), dupa1: aw(1, 'după'), motor1: aw(1, 'motor'), piatra: aw(1, 'Piatra'),
    pentru2: aw(2, 'pentru'), motorul2: aw(2, 'Motorul'), dezechipat2: aw(2, 'dezechipat'),
    chiulasa3: aw(3, 'Chiulasa'), recond3: aw(3, 'recondiționată'), partenerii3: aw(3, 'partenerii'), blocul3: aw(3, 'blocul'), recond3b: aw(3, 'recondiționat'), noastra3: aw(3, 'noastră.'),
    sistemul4: aw(4, 'Sistemul'), admisie4: aw(4, 'admisie'), curatare4: aw(4, 'curățare'), sistemul4b: aw(4, 'Sistemul', 1), injectie4: aw(4, 'injecție'),
    verificat5: aw(5, 'verificat'), recond5: aw(5, 'recondiționat,'), garantie5: aw(5, 'garanție'), n12: aw(5, '12'),
    turbina6: aw(6, 'Turbina'), recond6: aw(6, 'recondiționată'), garantie6: aw(6, 'garanție'), n24: aw(6, '24'), fara6: aw(6, 'fără'),
    motorul7: aw(7, 'Motorul'), echipat7: aw(7, 'echipat'), anexele7: aw(7, 'anexele'), gata7: aw(7, 'gata'),
  };
  // HOOK: „NU TE POȚI DEPLASA” → „CU MAȘINA?” (roșu) → „PRIMIM ȘI MOTOARE” → „DIN EXTERN!” (impactul mare)
  const B1 = .15, B2 = A.masina0 - .03, B3 = A.primim0 - .03, B4 = A.extern0 - .03, HB = A.motorizarea1 - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0113', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.motorul2 - .1, 'DEZECHIPARE'], [A.chiulasa3 - .1, 'RECONDIȚIONARE'], [A.motorul7 - .1, 'PREDARE']],
    tags: {
      0: { deplasa: 'r', masina: 'r', primim: 'g', motoare: 'c', extern: 'y', reconditionare: 'g', completa: 'g' },
      1: { 15: 'y', opel: 'c', ford: 'c', 2020: 'y', turbo: 'g', doctor: 'g' },
      2: { constatare: 'g', reconditionare: 'g', completa: 'g', dezechipat: 'y', complet: 'y' },
      3: { chiulasa: 'c', reconditionata: 'g', partenerii: 'y', blocul: 'c', motor: 'c', reconditionat: 'g' },
      4: { admisie: 'c', curatare: 'g', completa: 'g', injectie: 'c' },
      5: { verificat: 'g', reconditionat: 'g', garantie: 'g', 12: 'y', luni: 'y' },
      6: { turbina: 'c', reconditionata: 'g', complet: 'g', garantie: 'g', 24: 'y', luni: 'y', fara: 'g', limita: 'g', kilometri: 'g' },
      7: { echipat: 'g', complet: 'g', anexele: 'c', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în patru trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'NU TE POȚI DEPLASA', y: 560, size: 104, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'CU MAȘINA?', y: 760, size: 150, col: '#FF3B30', from: 3.4, sh: 20, ca: 24, bg: .85, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'PRIMIM ȘI MOTOARE', y: 965, size: 110, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'boom', t: B4, dur: HB - B4, txt: 'DIN EXTERN!', y: 1160, size: 160, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      // ---- fișa pacientului (motorul a venit singur)
      { k: 'file', t0: HB + .02, t1: A.motorul2 - .3, no: '0113', ecg: 'ok', rows: [[A.motorizarea1, 'PACIENT', 'MOTOR 1.5 DIESEL', 'c', 'gear'], [A.opel, 'MARCA', 'OPEL SAU FORD', 'c', 'automobile'],
        [A.dupa1, 'AN FABRICAȚIE', 'DUPĂ 2020', 'y', 'calendar'], [A.motor1, 'SOSIT', 'DOAR MOTORUL', 'y', 'package'], [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'],
        [A.pentru2, 'PENTRU', 'CONSTATARE + RECONDIȚIONARE', 'g', 'hammer_and_wrench']] },
      { k: 'chip', t0: A.motorul2 - .05, t1: A.chiulasa3 - .3, y: 330, ph: [[A.motorul2 - .05, 'wrench', 'MOTORUL: DEZECHIPAT COMPLET', 'yellow']] },
      // ---- protocolul de recondiționare (schemă sus): nodurile se aprind pe ce enumeră
      { k: 'schem', t0: A.chiulasa3 - .05, t1: A.motorul7 - .3, top: 268, h: 300, type: 'systemMap', title: 'PROTOCOL TURBO DOCTOR · MOTOR 1.5', sub: 'RECONDIȚIONARE COMPLETĂ',
        P: {
          nodes: [[150, 70, 'CHIULASĂ', 'gear'], [457, 70, 'BLOC MOTOR', 'nutbolt'], [764, 70, 'ADMISIE', 'broom'], [300, 210, 'INJECȚIE', 'fuel_pump'], [614, 210, 'TURBINĂ', 'svc_turbo']],
          links: [[0, 1], [1, 2], [3, 4], [0, 3, true], [2, 4, true]],
          events: [[A.chiulasa3, 0, 'lab'], [A.recond3, 0, 'ok'], [A.blocul3, 1, 'lab'], [A.recond3b, 1, 'ok'], [A.admisie4, 2, 'lab'], [A.curatare4, 2, 'ok'],
            [A.injectie4, 3, 'lab'], [A.recond5, 3, 'ok'], [A.turbina6, 4, 'lab'], [A.recond6, 4, 'ok']],
        },
        stepNames: ['CHIULASA', 'BLOCUL', 'ADMISIA', 'INJECȚIA', 'TURBINA'],
        steps: [[A.chiulasa3 - .05, 'Chiulasa: recondiționată la partenerii noștri', 'g'], [A.blocul3 - .05, 'Blocul motor: recondiționat în unitatea noastră', 'g'],
          [A.sistemul4 - .05, 'Admisia: curățare completă', 'g'], [A.sistemul4b - .05, 'Injecția: verificată și recondiționată', 'g'], [A.turbina6 - .05, 'Turbina: recondiționată complet', 'g']],
        sfx: [[A.recond3, 'ding', .4], [A.recond3b, 'ding', .4], [A.curatare4, 'ding', .4], [A.recond5, 'ding', .4], [A.recond6, 'ding', .4]] },
      { k: 'kin', t: A.n12 - .02, dur: 1.1, txt: '12 LUNI GARANȚIE', col: '#FFD21F', y: 1080, size: 120, rot: -3 },
      { k: 'kin', t: A.n24 - .02, dur: 1.0, txt: '24 LUNI GARANȚIE', col: '#FFD21F', y: 1080, size: 120, rot: -3 },
      { k: 'kin', t: A.fara6 - .02, dur: 1.3, txt: 'FĂRĂ LIMITĂ DE KM', col: '#4ADE80', y: 1080, size: 110, rot: -3 },
      // ---- predarea
      { k: 'list', t0: A.motorul7 - .1, t1: A.gata7 - .25, ico: 'test_tube', title: 'ÎNAINTE DE PREDARE', rows: [[A.echipat7, 'MOTOR ECHIPAT COMPLET'], [A.anexele7, 'TOATE ANEXELE NECESARE']] },
      { k: 'stamp', t: A.gata7 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'package', 'Nu poți veni cu mașina? Motorul poate veni singur'], [SEND + 1.15, 'hammer_and_wrench', 'Recondiționare completă: chiulasă, bloc, admisie, injecție, turbină'],
          [SEND + 1.95, 'shield', 'Garanție: 12 luni la injecție, 24 luni la turbină']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .55 }, { k: 'punch', t: B2, a: .12, sh: 24 }, { k: 'shock', t: B2 + .01, x: 540, y: 760, r: 600, n: 1, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .35 }, { k: 'punch', t: B3, a: .07, sh: 14 },
      { k: 'flash', t: B4 - .11, a: .75 }, { k: 'punch', t: B4, a: .16, sh: 34 }, { k: 'glitch', t: B4, d: .2 }, { k: 'shock', t: B4 + .01, x: 540, y: 1160, r: 760, n: 2, col: '#FFD21F' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.motor1, a: .05 }, { k: 'glitch', t: A.motorul2 - .15, d: .12 }, { k: 'glitch', t: A.chiulasa3 - .15, d: .12 },
      { k: 'punch', t: A.n12, a: .04 }, { k: 'punch', t: A.n24, a: .04 }, { k: 'glitch', t: A.motorul7 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata7, 'shimmer', .55]],
    bursts: [[B4 + .04, 540, 1160, 8, 560, 1.7], [A.n24 + .1, 540, 1080, 6, 360, .9], [A.gata7, 540, 520, 6, 330, .8]],
  };
};
