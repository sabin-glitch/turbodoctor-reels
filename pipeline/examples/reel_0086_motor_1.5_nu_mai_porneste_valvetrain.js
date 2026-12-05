// v2 – Reel r0086 – „Motor 1.5 diesel (Opel sau Ford, după 2020): nu mai pornea → ax came, tacheți și culbutori deteriorați complet → recondiționare completă” (IMG_0086, un singur clip, fără tăieturi)
// clip: 0–17 fața motorului (distribuția) · 18–52 motorul din mai multe unghiuri (chiulasa) · 53–61 turbina recondiționată, în pungă · 62–69 injecția, în cutiile Turbo Doctor · 70–77 anexele pe banc · 78–80 motorul · fără fețe
// Hook: titlu boom în patru trepte peste prima frază (mașina): simptomul și ce s-a găsit, fidel cu ce spune la 14–25 s. Fără CTA pe imagine (25.10).
// Schemă nouă: `valvetrain` (ax came › culbutor cu rolă › supapă, pe tachetul hidraulic), folosită de două ori: defectul, apoi „totul a fost înlocuit”.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    motorizare: aw(0, 'Motorizare'), n15: aw(0, '1.5'), diesel0: aw(0, 'diesel,'), opel: aw(0, 'Opel'), an0: aw(0, 'an'), dupa0: aw(0, 'după'),
    motor1: aw(1, 'Motor'), piatra: aw(1, 'Piatra'), unde1: aw(1, 'unde'), nu1: aw(1, 'nu'), porni: aw(1, 'porni.'),
    in2: aw(2, 'În'), problema2: aw(2, 'problemă'), ax2: aw(2, 'ax'), tacheti2: aw(2, 'tacheți'), culbutori2: aw(2, 'culbutori,'), deteriorati2: aw(2, 'deteriorați'),
    motorul3: aw(3, 'Motorul'), dezechipat3: aw(3, 'dezechipat'), chiulasa3: aw(3, 'chiulasa'), rectificata3: aw(3, 'rectificată'), bine3: aw(3, 'bineînțeles'),
    o4: aw(4, 'o'), segmenti4: aw(4, 'segmenți,'), cuzineti4: aw(4, 'cuzineți'), biela4: aw(4, 'bielă,'), ax4: aw(4, 'ax'), totul4: aw(4, 'totul'), inlocuit4: aw(4, 'înlocuit.'),
    totodata5: aw(5, 'Totodată,'), pompa5: aw(5, 'pompa'), turbina5: aw(5, 'Turbina'), recond5: aw(5, 'recondiționată,'),
    unde6: aw(6, 'unde'), garantie6: aw(6, 'garanție'), n24: aw(6, '24'), fara6: aw(6, 'fără'), sistemul6: aw(6, 'Sistemul'), recond6: aw(6, 'recondiționat'),
    unde7: aw(7, 'unde'), garantie7: aw(7, 'garanție'), n12: aw(7, '12'), urmand7: aw(7, 'Urmând'),
    toate8: aw(8, 'toate'), anexe8: aw(8, 'anexe'), remontate8: aw(8, 'remontate'), motorul8: aw(8, 'motorul'), gata8: aw(8, 'gata'),
  };
  // HOOK: „MOTORUL” → „NU MAI PORNEȘTE?” (impactul mare) → „AX CAME, TACHEȚI, CULBUTORI” → „DETERIORAȚI COMPLET!”
  const B1 = .15, B2 = .80, B3 = A.diesel0 - .02, B4 = A.opel - .03, HB = A.an0 - .12;
  return {
    hook: { tag: 'ANALIZĂ TEHNICĂ · CAZ #0086', car: '1.5 DIESEL · OPEL / FORD', carAt: A.n15 - .02, end: HB },
    hideCap: [[0, HB - .05]],
    stages: [[HB + .45, 'PACIENTUL'], [A.in2 - .1, 'CAUZA'], [A.motorul3 - .1, 'REPARAȚIA'], [A.turbina5 - .1, 'ANEXELE'], [A.urmand7 - .1, 'EXTERNARE']],
    tags: {
      0: { 15: 'y', diesel: 'c', opel: 'c', ford: 'c', 2020: 'y' },
      1: { turbo: 'g', doctor: 'g', nu: 'r', mai: 'r', porni: 'r' },
      2: { problema: 'r', ax: 'c', came: 'c', tacheti: 'c', culbutori: 'c', deteriorati: 'r', complet: 'r' },
      3: { dezechipat: 'y', complet: 'y', chiulasa: 'c', rectificata: 'g' },
      4: { inlocuire: 'g', segmenti: 'c', cuzineti: 'c', biela: 'c', ax: 'c', came: 'c', tacheti: 'c', culbutori: 'c', totul: 'g', inlocuit: 'g' },
      5: { pompa: 'c', ulei: 'c', inlocuita: 'g', turbina: 'c', reconditionata: 'g' },
      6: { garantie: 'g', 24: 'y', luni: 'y', fara: 'g', limita: 'g', kilometri: 'g', injectie: 'c', reconditionat: 'g', complet: 'g' },
      7: { garantie: 'g', 12: 'y', luni: 'y' },
      8: { anexe: 'c', remontate: 'g', motor: 'c', gata: 'g', predare: 'g' },
    },
    items: [
      // ---- hook: boom în patru trepte
      { k: 'boom', t: B1, dur: HB - B1, txt: 'MOTORUL', y: 520, size: 120, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'NU MAI PORNEȘTE?', y: 830, size: 124, col: '#FF3B30', from: 3.8, sh: 24, ca: 30, bg: 1, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: 'AX CAME, TACHEȚI, CULBUTORI', y: 1012, size: 78, col: '#FFFFFF', from: 2.4, sh: 12, ca: 14, riser: false, bg: .55, glow: 'rgba(98,216,255,.55)' },
      { k: 'boom', t: B4, dur: HB - B4, txt: 'DETERIORAȚI COMPLET!', y: 1172, size: 110, col: '#FFD21F', from: 2.8, sh: 16, ca: 20, riser: false, bg: .8 },
      // ---- fișa pacientului
      { k: 'file', t0: HB + .02, t1: A.in2 - .3, no: '0086', ecg: 'crit', rows: [[HB + .05, 'PACIENT', 'MOTOR 1.5 DIESEL', 'c', 'gear'], [HB + .2, 'MARCA', 'OPEL SAU FORD', 'c', 'automobile'],
        [A.dupa0, 'AN FABRICAȚIE', 'DUPĂ 2020', 'y', 'calendar'], [A.piatra, 'UNITATE', 'PIATRA NEAMȚ', 'y', 'round_pushpin'], [A.nu1, 'SIMPTOM', 'NU MAI PORNEȘTE', 'r', 'warning']] },
      // ---- cauza: ax came, tacheți și culbutori deteriorați complet (schemă sus)
      { k: 'schem', t0: A.in2 - .05, t1: A.motorul3 - .3, top: 268, h: 380, type: 'valvetrain', title: 'SCHEMĂ · AX CAME › CULBUTOR › SUPAPĂ', sub: 'CAUZA',
        stepNames: ['CONSTATARE', 'PIESA 1', 'PIESA 2', 'PIESA 3', 'DEFECT'],
        steps: [[A.in2 - .05, 'În urma constatării: problema e aici', '', 'ok'], [A.ax2 - .05, 'Ax came', 'y', 'cam'], [A.tacheti2 - .05, 'Ax came, tacheți', 'y', 'tap'],
          [A.culbutori2 - .05, 'Ax came, tacheți și culbutori', 'y', 'rock'], [A.deteriorati2 - .05, 'Deteriorați complet', 'r', 'worn']],
        sfx: [[A.deteriorati2, 'impact', .55]] },
      { k: 'kin', t: A.deteriorati2 - .04, dur: 1.5, txt: 'DETERIORAȚI COMPLET!', col: '#FF3B30', y: 1090, size: 110, rot: -4 },
      // ---- reparația: protocolul
      { k: 'pipe', t0: A.motorul3 - .1, t1: A.ax4 - .3, ico: 'hammer_and_wrench', title: 'PROTOCOL DE REPARAȚIE · MOTOR 1.5',
        steps: [[A.dezechipat3, 'wrench', 'DEZECHIPAT<br>COMPLET'], [A.chiulasa3, 'gear', 'CHIULASĂ<br>RECTIFICATĂ'], [A.segmenti4, 'nutbolt', 'SEGMENȚI<br>NOI'], [A.cuzineti4, 'nutbolt', 'CUZINEȚI<br>BIELĂ']] },
      { k: 'kin', t: A.rectificata3 - .02, dur: 1.2, txt: 'RECTIFICATĂ', col: '#4ADE80', y: 1090, size: 130, rot: -4 },
      // ---- aceeași schemă: totul a fost înlocuit
      { k: 'schem', t0: A.ax4 - .1, t1: A.totodata5 - .3, top: 268, h: 380, type: 'valvetrain', title: 'SCHEMĂ · AX CAME › CULBUTOR › SUPAPĂ', sub: 'SOLUȚIA',
        stepNames: ['PIESELE', 'SOLUȚIA'],
        steps: [[A.ax4 - .1, 'Ax came, tacheți, culbutori...', 'y', 'rock'], [A.totul4 - .05, 'Totul a fost înlocuit', 'g', 'new']],
        sfx: [[A.totul4, 'shimmer', .5]] },
      { k: 'kin', t: A.totul4 - .02, dur: 1.4, txt: 'TOTUL ÎNLOCUIT!', col: '#4ADE80', y: 1090, size: 140, rot: -4 },
      // ---- pompa de ulei
      { k: 'chip', t0: A.totodata5 - .05, t1: A.turbina5 - .3, y: 330, ph: [[A.totodata5 - .05, 'exclamation', 'DE PRECIZAT', 'yellow'], [A.pompa5 - .05, 'oil_drum', 'ȘI POMPA DE ULEI: ÎNLOCUITĂ', 'green']] },
      // ---- turbina recondiționată (în pungă, la mijloc)
      { k: 'scan', t0: A.turbina5 - .05, t1: A.garantie6 - .35, box: [60, 600, 760, 700], lab: 'SCANARE TURBINĂ...', lab2: 'TURBINĂ RECONDIȚIONATĂ', at2: A.recond5 + .05, col2: '#4ADE80', labBelow: false },
      { k: 'pipe', t0: A.garantie6 - .25, t1: A.sistemul6 - .3, ico: 'svc_turbo', title: 'TURBINA RECONDIȚIONATĂ · GARANȚIE',
        steps: [[A.garantie6, 'shield', 'GARANȚIE<br>24 LUNI'], [A.fara6, 'check_mark_button', 'FĂRĂ LIMITĂ<br>DE KM']] },
      { k: 'kin', t: A.n24 - .02, dur: 1.0, txt: '24 LUNI GARANȚIE', col: '#FFD21F', y: 1060, size: 120, rot: -3 },
      { k: 'kin', t: A.fara6 - .02, dur: 1.3, txt: 'FĂRĂ LIMITĂ DE KM', col: '#4ADE80', y: 1060, size: 110, rot: -3 },
      // ---- sistemul de injecție recondiționat (cutiile Turbo Doctor)
      { k: 'pipe', t0: A.sistemul6 - .1, t1: A.urmand7 - .3, ico: 'svc_injector', title: 'SISTEMUL DE INJECȚIE · RECONDIȚIONAT',
        steps: [[A.recond6, 'svc_injector', 'RECONDIȚIONAT<br>COMPLET'], [A.garantie7, 'shield', 'GARANȚIE<br>12 LUNI']] },
      { k: 'kin', t: A.n12 - .02, dur: 1.1, txt: '12 LUNI GARANȚIE', col: '#FFD21F', y: 1060, size: 120, rot: -3 },
      // ---- externarea
      { k: 'list', t0: A.urmand7 - .1, t1: A.gata8 - .25, ico: 'test_tube', title: 'ÎNAINTE DE EXTERNARE', rows: [[A.anexe8, 'TOATE ANEXELE'], [A.remontate8, 'REMONTATE PE MOTOR']] },
      { k: 'stamp', t: A.gata8 - .05, t1: SEND - .1, y: 520, txt: 'GATA DE PREDARE', col: 'green', s: .85 },
      { k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 520, title: 'REȚETA TURBO DOCTOR', sub: 'SFAT DE INGINER · MOTOR', ico: 'stethoscope',
        rows: [[SEND + .35, 'warning', 'Nu mai pornește? Cauza poate fi la ax came, tacheți și culbutori'], [SEND + 1.15, 'hammer_and_wrench', 'Ax came, tacheți și culbutori se schimbă împreună, ca set'],
          [SEND + 1.95, 'shield', 'La recondiționare, turbina și injecția se verifică și ele']] },
    ],
    fx: [
      { k: 'flash', t: B1 - .08, a: .35 }, { k: 'punch', t: B1, a: .07, sh: 14 },
      { k: 'flash', t: B2 - .11, a: .75 }, { k: 'punch', t: B2, a: .16, sh: 34 }, { k: 'glitch', t: B2, d: .2 }, { k: 'shock', t: B2 + .01, x: 540, y: 830, r: 760, n: 2, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .35 }, { k: 'punch', t: B3, a: .07, sh: 14 },
      { k: 'flash', t: B4 - .11, a: .5 }, { k: 'punch', t: B4, a: .1, sh: 20 }, { k: 'shock', t: B4 + .01, x: 540, y: 1172, r: 560, n: 1, col: '#FFD21F' },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.nu1, a: .05 }, { k: 'glitch', t: A.in2 - .15, d: .12 }, { k: 'flash', t: A.deteriorati2 - .12, a: .3 }, { k: 'punch', t: A.deteriorati2 - .02, a: .1, sh: 18 },
      { k: 'glitch', t: A.motorul3 - .15, d: .12 }, { k: 'punch', t: A.rectificata3, a: .05 }, { k: 'glitch', t: A.ax4 - .15, d: .12 }, { k: 'punch', t: A.totul4, a: .07, sh: 12 },
      { k: 'glitch', t: A.totodata5 - .15, d: .12 }, { k: 'glitch', t: A.turbina5 - .15, d: .12 }, { k: 'punch', t: A.n24, a: .04 },
      { k: 'glitch', t: A.sistemul6 - .15, d: .12 }, { k: 'punch', t: A.n12, a: .04 }, { k: 'glitch', t: A.urmand7 - .15, d: .12 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [A.gata8, 'shimmer', .55]],
    bursts: [[B2 + .04, 540, 830, 8, 560, 1.7], [A.deteriorati2 + .02, 540, 1090, 6, 300, .9], [A.totul4 + .02, 540, 1090, 6, 320, .9], [A.n24 + .1, 540, 1060, 6, 360, .9], [A.gata8, 540, 520, 6, 330, .8]],
  };
};
