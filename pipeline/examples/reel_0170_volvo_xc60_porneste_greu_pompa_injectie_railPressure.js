// v2 – Reel r0170 – „Pornește greu dimineața? Pompa de injecție!” · Volvo XC60 2.4 biturbo (partea 1): lipsă de putere și pornire foarte grea dimineața → problemă pe injecție,
// pompa de injecție fără presiune → injecția și ansamblul biturbo la laborator, admisia și evacuarea curățate (IMG_0170, un singur clip, fără tăieturi, 51 s)
// clip: 0–2 grila mașinii · 3–51 motorul cu capacul demontat (axele cu came), 21 pompa · fără fețe (vorbește colegul din Piatra Neamț). Același Volvo apare și în r0182 (partea 2: reparația).
// Hook (01.01.2027): boom în trei trepte cu simptomul și cauza spuse mai târziu în clip („PORNEȘTE GREU / DIMINEAȚA? / POMPA DE INJECȚIE!”), peste prima frază; mașina pe un chip sus.
// Scheme: `railPressure` (cât de repede crește presiunea la pornire; `P.badLab` = textul curbei roșii, după ce spune el) și `systemMap` ca protocol (ce pleacă la laborator).
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    volvo: aw(0, 'Volvo'), motorizare0: aw(0, 'motorizare'), n24: aw(0, '2.4'), biturbo0: aw(0, 'biturbo,'), masina0: aw(0, 'mașină'), unitatea0: aw(0, 'unitatea'), piatra: aw(0, 'Piatra'),
    unde0: aw(0, 'unde'), lipsa0: aw(0, 'lipsă'), pornire0: aw(0, 'pornire'), grea0: aw(0, 'grea'), dimineata0: aw(0, 'dimineața.'),
    in1: aw(1, 'În'), am1: aw(1, 'am'), problema1: aw(1, 'problemă'), injectie1: aw(1, 'injecție,'),
    pompa2: aw(2, 'pompa'), lipsa2: aw(2, 'lipsă'), presiune2: aw(2, 'presiune'), acesteia2: aw(2, 'acesteia.'), sistemul2: aw(2, 'Sistemul'), demontat2: aw(2, 'demontat'), trimis2: aw(2, 'trimis'),
    totodata3: aw(3, 'Totodată,'), ansamblul3: aw(3, 'ansamblul'), trimis3: aw(3, 'trimis'),
    sistemul4: aw(4, 'Sistemul'), evacuare4: aw(4, 'evacuare'), curatat4: aw(4, 'curățat'),
    iar5: aw(5, 'iar'), remontare5: aw(5, 'remontare'), adaptari5: aw(5, 'adaptări'), gata5: aw(5, 'gata'),
  };
  // HOOK: „PORNEȘTE GREU” (din primele cadre) → „DIMINEAȚA?” (impactul mare, pe „motorizare”) → „POMPA DE INJECȚIE!” (pe „biturbo”)
  const B1 = .12, B2 = A.motorizare0 - .03, B3 = A.biturbo0 - .03, HB = A.unitatea0 - .08;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0170', end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in1 - .1, 'DIAGNOZĂ'], [A.sistemul2 - .1, 'LABORATOR'], [A.iar5 - .1, 'EXTERNARE']],
    tags: {
      0: { volvo: 'c', xc60: 'c', 24: 'y', biturbo: 'c', turbo: 'g', doctor: 'g', lipsa: 'r', putere: 'r', pornire: 'r', foarte: 'r', grea: 'r', dimineata: 'y' },
      1: { diagnozei: 'g', constatarii: 'g', problema: 'r', injectie: 'c' },
      2: { pompa: 'c', injectie: 'c', lipsa: 'r', presiune: 'r', demontat: 'y', complet: 'y', laboratorul: 'g', verificari: 'g' },
      3: { ansamblul: 'c', biturbo: 'c', demontat: 'y', laborator: 'g', verificari: 'g' },
      4: { admisie: 'c', evacuare: 'c', curatat: 'g', profesional: 'g', laboratorul: 'g' },
      5: { remontare: 'g', completa: 'g', adaptari: 'g', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în trei trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'PORNEȘTE GREU', y: 590, size: 138, col: '#FF3B30', from: 2.6, sh: 14, ca: 16, riser: false, bg: .7, glow: 'rgba(255,75,75,.55)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'DIMINEAȚA?', y: 805, size: 186, col: '#FFD21F', from: 3.8, sh: 24, ca: 30, bg: 1 },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'POMPA DE INJECȚIE!', y: 1040, size: 110, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
      { k: 'chip', t0: A.volvo - .05, t1: HB - .1, y: 330, ph: [[A.volvo - .05, 'automobile', 'VOLVO XC60', 'blue'], [A.n24 - .05, 'automobile', 'VOLVO XC60 · 2.4 BITURBO', 'blue']] },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in1 - .3, no: '0170', ecg: 'crit', rows: [[HB + .1, 'PACIENT', 'VOLVO XC60', 'c', 'automobile'], [HB + .45, 'MOTOR', '2.4 BITURBO', 'y', 'gear'],
        [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.lipsa0, 'SIMPTOM', 'LIPSĂ DE PUTERE', 'r', 'chart_down'], [A.pornire0, 'SIMPTOM', 'PORNIRE FOARTE GREA DIMINEAȚA', 'r', 'alarm_clock']] },
      { k: 'kin', t: A.grea0 - .03, dur: 1.4, txt: 'PORNEȘTE GREU!', col: '#FF3B30', y: 1100, size: 116, rot: -4 },
      // ---- diagnoza: presiunea de injecție la pornire (schemă sus)
      { k: 'schem', t0: A.in1 - .05, t1: A.sistemul2 - .3, top: 268, h: 420, type: 'railPressure', title: 'SCHEMĂ · PRESIUNEA DE INJECȚIE LA PORNIRE', sub: 'DIAGNOZA',
        P: { badLab: 'POMPA FĂRĂ PRESIUNE: PORNEȘTE GREU' },
        stepNames: ['DIAGNOZĂ', 'INJECȚIA', 'POMPA', 'EFECTUL'],
        steps: [[A.in1 - .05, 'În urma diagnozei și a constatării...', ''], [A.am1 - .05, 'O problemă pe partea de injecție', 'y'],
          [A.pompa2 - .05, 'Pompa de injecție: o lipsă de presiune a acesteia', 'r'], [A.acesteia2 + .55, 'De aici, pornirea foarte grea dimineața', 'r']],
        sfx: [[A.presiune2, 'impact', .5]] },
      { k: 'kin', t: A.lipsa2 - .03, dur: 1.5, txt: 'LIPSĂ DE PRESIUNE', col: '#FF3B30', y: 1100, size: 96, rot: -4 },
      // ---- protocolul: ce pleacă la laborator
      { k: 'schem', t0: A.sistemul2 - .05, t1: A.iar5 - .3, top: 268, h: 300, type: 'systemMap', title: 'PROTOCOL TURBO DOCTOR · VOLVO XC60', sub: 'LABORATOR',
        P: {
          nodes: [[230, 70, 'INJECȚIE', 'fuel_pump'], [684, 70, 'BITURBO', 'dashing_away'], [230, 210, 'ADMISIE', 'broom'], [684, 210, 'EVACUARE', 'fire']],
          links: [[0, 1], [2, 3], [0, 2, true], [1, 3, true]],
          events: [[A.sistemul2 - .05, 0, 'bad'], [A.trimis2, 0, 'lab'], [A.trimis3, 1, 'lab'], [A.sistemul4, 2, 'lab'], [A.evacuare4, 3, 'lab'], [A.curatat4, 2, 'ok'], [A.curatat4 + .15, 3, 'ok']],
        },
        stepNames: ['INJECȚIA', 'BITURBO', 'ADMISIE'],
        steps: [[A.sistemul2 - .05, 'Sistemul de injecție: demontat complet, trimis în laboratorul nostru', 'y'], [A.totodata3 - .05, 'Ansamblul biturbo: demontat și trimis în laborator', 'y'],
          [A.sistemul4 - .05, 'Admisia și evacuarea: curățate profesional în laboratorul nostru', 'g']],
        sfx: [[A.curatat4, 'shimmer', .45]] },
      // ---- externarea
      { k: 'list', t0: A.iar5 - .1, t1: A.gata5 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE', rows: [[A.remontare5, 'REMONTARE COMPLETĂ'], [A.adaptari5, 'ADAPTĂRI NECESARE']] },
      { k: 'stamp', t: A.gata5 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · INJECȚIE', ico: 'stethoscope',
        rows: [[SEND + .35, 'alarm_clock', 'Pornește greu dimineața? Se verifică presiunea de injecție'], [SEND + 1.15, 'fuel_pump', 'Pompă de injecție fără presiune: pornire grea și lipsă de putere'],
          [SEND + 1.95, 'test_tube', 'Injecția și ansamblul biturbo se verifică în laborator']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .45 }, { k: 'punch', t: B1, a: .09, sh: 18 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 805, r: 760, n: 2, col: '#FFD21F' },
      { k: 'flash', t: B3 - .11, a: .45 }, { k: 'punch', t: B3, a: .09, sh: 18 }, { k: 'shock', t: B3 + .01, x: 540, y: 1040, r: 560, n: 1, col: '#62D8FF' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.lipsa0, a: .05 }, { k: 'punch', t: A.grea0, a: .07, sh: 12 }, { k: 'glitch', t: A.in1 - .15, d: .12 }, { k: 'punch', t: A.injectie1, a: .05 },
      { k: 'flash', t: A.lipsa2 - .12, a: .3 }, { k: 'punch', t: A.lipsa2 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.sistemul2 - .15, d: .12 }, { k: 'punch', t: A.trimis2, a: .05 }, { k: 'punch', t: A.trimis3, a: .05 }, { k: 'punch', t: A.curatat4, a: .05 }, { k: 'glitch', t: A.iar5 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata5, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 805, 8, 560, 1.7], [A.lipsa2 + .02, 540, 1100, 6, 300, .9], [A.gata5, 540, 520, 6, 330, .8]],
  };
};
