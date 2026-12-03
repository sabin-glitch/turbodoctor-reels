// v2 – „Ne-ați blocat call center-ul!” + ofertarea rapidă din poza talonului (03.12.2026, aprobat cu „postează-l pe toate rețelele acum” și publicat la 10:50 pe cele patru rețele ale brandului Turbo Doctor)
// 4 clipuri lipite în ordinea filmării, fără tăieturi, ritm natural:
//   0 IMG_2939 (selfie: 744 de contactări, mulțumim) · 9.433 IMG_2940 (monitorul cu contactările, vocea lui) ·
//   19.067 IMG_2941 (selfie: scuzele, softul) · 60.40 IMG_2942 (selfie: „Lucrurile vor funcționa foarte simplu…”)
// Cerut de Sabin: reel de promovare captivant – avem foarte multe apeluri și putem întârzia răspunsurile, de aceea am făcut aplicația care dă
// prețul doar din poza talonului; când o prezintă, „pe ecranul pe care vorbesc” urcă un telefon care arată cum funcționează aplicația,
// cât vorbește în partea finală. Toate datele personale din înregistrarea de ecran sunt estompate (galeria, talonul, seria de șasiu):
// tools/phone/blur_screen.py blur_spec_ofertare_talon.json full -> screen_clean60.mp4 -> tools/phone/build_phone_frames.py (phone_spec_call_center_ofertare_talon.json).
// Selfie de aproape: chip-urile deasupra capului (y 236), subtitrările sub bărbie (capTop 1400). Pe monitor: fișa pacientului sus, inel pe „744”.
// Fără CTA pe imagine (25.10); se termină pe selfie (sub telefon) -> fără Rețetă.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND, TOTAL }) => {
  const A = {
    ne0: aw(0, 'Ne-ați'), blocat0: aw(0, 'blocat'), call0: aw(0, 'call'), n744a: aw(0, '744'), contactari0: aw(0, 'contactări'), din0: aw(0, 'din'),
    va0: aw(0, 'Vă'), multumim0: aw(0, 'mulțumim'), inclinam0: aw(0, 'înclinăm!'),
    totusi1: aw(1, 'Totuși,'), mii1: aw(1, 'mii'), deoarece1: aw(1, 'deoarece'), cele1: aw(1, 'cele'), n744b: aw(1, '744'), mai1: aw(1, 'mai'), n1000: aw(1, '1.000'),
    zilele2: aw(2, 'zilele'), libere2: aw(2, 'libere.'), asta2: aw(2, 'Asta'), aproximativ2: aw(2, 'aproximativ'), ramas2: aw(2, 'rămas'), iar2: aw(2, 'Iar'),
    asiguram2: aw(2, 'asigurăm'), astazi2: aw(2, 'astăzi'), totusi2: aw(2, 'Totuși,'),
    lucrez3: aw(3, 'lucrez'), soft3: aw(3, 'soft'), raspunsul3: aw(3, 'răspunsul'),
    la4: aw(4, 'la'), cand4: aw(4, 'când'), cat4: aw(4, 'cât'), in4: aw(4, 'în'), whatsapp4: aw(4, 'WhatsApp'), pretul4: aw(4, 'prețul,'),
    si5: aw(5, 'și'), instant5: aw(5, 'instant,'),
    lucrurile6: aw(6, 'Lucrurile'), voi6: aw(6, 'voi'), noi6: aw(6, 'noi'), adica6: aw(6, 'adică'), si6: aw(6, 'și'), pret6: aw(6, 'preț,'), disp6: aw(6, 'disponibilitate'),
  };
  const CLIP = [0, 9.433, 19.067, 60.40];
  // HOOK – patru trepte; momentele din anvelopa vocii: „Ne-ați” .48 · „blocat” .88 · „call” 1.20 · „744” 2.70 · „contactări” 4.56
  const B1 = .12, B2 = 1.20, B3 = 2.72, B4 = 4.56, HB = A.din0 - .06;
  const Y1 = 250, Y2 = 424, Y3 = 1562, Y4 = 1742;
  // telefonul: urcă pe „și câteva detalii minime”, aplicația rulează pe ce spune; momentele din înregistrare vin din build_phone_frames.py
  const P0 = 54.25, P1 = 73.05;
  return {
    hook: { tag: 'TURBO DOCTOR · MESAJ PENTRU CLIENȚI', y: -84, end: HB },
    stages: null,
    capTop: 1400,
    hideCap: [[0, HB]],
    tags: {
      0: { blocat: 'r', call: 'c', centerul: 'c', 744: 'y', contactari: 'y', multumim: 'g', inclinam: 'g' },
      1: { scuze: 'r', 744: 'y', contactari: 'y', 1000: 'y' },
      2: { zilele: 'y', libere: 'y', 200: 'y', persoane: 'y', necontactate: 'r', astazi: 'g', maine: 'g', revenim: 'g' },
      3: { soft: 'c', raspunsul: 'g', instant: 'g' },
      4: { loc: 'c', disponibil: 'c', costa: 'y', pret: 'y', baza: 'c', date: 'c', whatsapp: 'g', pretul: 'y', disponibilitatea: 'c' },
      5: { detalii: 'c', instant: 'g', raspuns: 'g' },
      6: { simplu: 'g', whatsapp: 'g', poza: 'c', talonul: 'c', baza: 'c', date: 'c', robotul: 'c', instant: 'g', pret: 'y', disponibilitate: 'c', timp: 'y', dura: 'y' },
    },
    items: [
      // ---- HOOK (IMG_2939): sus „NE-AȚI BLOCAT / CALL CENTER-UL!”, jos (sub bărbie) „744 / DE CONTACTĂRI”
      { k: 'boom', t: B1, dur: HB - B1, txt: 'NE-AȚI BLOCAT', y: Y1, size: 112, col: '#FFFFFF', from: 2.4, sh: 10, ca: 12, riser: false, bg: .5, glow: 'rgba(98,216,255,.5)' },
      { k: 'boom', t: B2, dur: HB - B2, txt: 'CALL CENTER-UL!', y: Y2, size: 132, col: '#FF3B30', from: 3.8, sh: 26, ca: 30, riser: false, bg: .85, glow: 'rgba(255,75,75,.6)' },
      { k: 'boom', t: B3, dur: HB - B3, txt: '744', y: Y3, size: 250, col: '#FFD21F', from: 3.8, sh: 28, ca: 32, bg: .95 },
      { k: 'boom', t: B4, dur: HB - B4, txt: 'DE CONTACTĂRI', y: Y4, size: 104, col: '#FFFFFF', from: 2.6, sh: 12, ca: 14, riser: false, bg: .45, cg: .3, glow: 'rgba(98,216,255,.5)' },
      { k: 'stk', ico: 'police_light', t0: B2 + .02, t1: HB - .12, x: 942, y: 700, size: 120, rot: 10 },

      // ---- IMG_2939 după hook: „din partea voastră, a clienților noștri. Vă mulțumim și ne înclinăm!”
      { k: 'chip', t0: A.din0 - .04, t1: A.va0 - .3, y: 236, ph: [[A.din0 - .04, 'speech_balloon', 'DIN PARTEA VOASTRĂ, A CLIENȚILOR NOȘTRI', 'blue']] },
      { k: 'chip', t0: A.va0 - .05, t1: CLIP[1] - .12, y: 236, ph: [[A.va0 - .05, 'folded_hands', 'VĂ MULȚUMIM ȘI NE ÎNCLINĂM!', 'green']] },
      { k: 'stk', ico: 'folded_hands', t0: A.inclinam0 - .05, t1: CLIP[1] - .12, x: 935, y: 650, size: 128, rot: -8 },

      // ---- IMG_2940 (monitorul cu contactările, fără față): scuzele, apoi fișa pacientului sus și inelul pe „744”
      { k: 'chip', t0: A.totusi1 - .05, t1: A.cele1 - .4, y: 300, ph: [[A.totusi1 - .05, 'folded_hands', 'TOTUȘI, NE CEREM MII DE SCUZE', 'blue'], [A.deoarece1 - .05, 'warning', 'DEOARECE...', 'yellow']] },
      { k: 'file', t0: A.cele1 - .12, t1: CLIP[2] - .15, top: 262, ecg: 'crit', ico: 'stethoscope', title: 'FIȘA PACIENTULUI', rows: [
        [A.cele1 - .06, 'PACIENT', 'CALL CENTER-UL', 'c', 'phone'],
        [A.n744b - .02, 'CONTACTĂRI', '744', 'y', 'bell'],
        [A.n1000 - .04, 'DIN ZILELE LIBERE', 'ÎNCĂ ~1.000', 'r', 'calendar']],
        stamp: [A.libere2 + .05, 'BLOCAT', 'red'] },
      { k: 'ring', t0: A.n744b - .06, t1: A.mai1 + .55, track: 'track_744', p: [652, 1198], r: 88, col: '#FF4B4B' },

      // ---- IMG_2941 (selfie): ~200 de persoane necontactate, scuzele, softul
      { k: 'chip', t0: A.asta2 - .05, t1: A.iar2 - .3, y: 236, ph: [[A.asta2 - .05, 'warning', 'ASTA ÎNSEAMNĂ CĂ...', 'yellow'], [A.aproximativ2 - .05, 'person_raising_hand', '~200 DE PERSOANE...', 'yellow'],
        [A.ramas2 - .05, 'cross_mark', 'AU RĂMAS IERI NECONTACTATE', 'red']] },
      { k: 'chip', t0: A.iar2 - .05, t1: A.totusi2 - .3, y: 236, ph: [[A.iar2 - .05, 'folded_hands', 'ÎMI CER MII DE SCUZE', 'blue'], [A.asiguram2 - .05, 'handshake', 'VĂ ASIGURĂM...', 'green'],
        [A.astazi2 - .05, 'calendar', 'REVENIM CĂTRE VOI AZI ȘI MÂINE', 'green']] },
      { k: 'chip', t0: A.totusi2 - .05, t1: A.la4 - .3, y: 236, ph: [[A.totusi2 - .05, 'shield', 'CA SĂ NU SE MAI ÎNTÂMPLE...', 'blue'], [A.lucrez3 - .05, 'hammer_and_wrench', 'LUCREZ INTENS LA UN SOFT', 'blue'],
        [A.raspunsul3 - .05, 'stopwatch', 'RĂSPUNS APROAPE INSTANT', 'green']] },
      { k: 'chip', t0: A.la4 - .05, t1: A.in4 - .3, y: 236, ph: [[A.la4 - .05, 'speech_balloon', 'LA ÎNTREBĂRILE SIMPLE:', 'blue'], [A.cand4 - .05, 'calendar', 'CÂND AVEȚI UN LOC DISPONIBIL?', 'yellow'],
        [A.cat4 - .05, 'money_bag', 'CÂT COSTĂ PENTRU MAȘINA MEA?', 'yellow']] },
      { k: 'chip', t0: A.in4 - .05, t1: P0 - .3, y: 236, ph: [[A.in4 - .05, 'gear', 'O BAZĂ DE DATE VĂ RĂSPUNDE', 'green'], [A.whatsapp4 - .05, 'speech_balloon', 'DIRECT PE WHATSAPP', 'green'],
        [A.pretul4 - .05, 'money_bag', 'CU PREȚUL ȘI DISPONIBILITATEA', 'yellow']] },

      // ---- telefonul: aplicația ai.turbodoctor.ro rulează pe ce spune (coordonatele din taps/hl sunt în pixelii înregistrării, 1320×2868)
      { k: 'phone', t0: P0, t1: P1, labY: 232,
        cam: [[P0, 600, 120], [55.60, 880, 140, .8], [57.80, 880, -800, .9], [60.15, 880, 140, .6], [62.05, 640, 110, .4], [63.95, 760, 30, .45],
          [67.35, 700, 80, .35], [69.20, 760, 20, .35], [70.20, 860, -119, .35], [70.95, 760, 0, .3], [72.55, 760, 20, .3]],
        taps: [[60.87, 660, 1300], [61.62, 760, 1400], [62.93, 220, 1136], [68.63, 660, 2508], [71.72, 660, 1353]],
        hl: [
          { t0: 70.30, t1: 70.80, box: [40, 1200, 1250, 310], r: 34, col: '#FFD21F', sw: 12, dim: .55 },    // prețul: recondiționare turbină + manopera
          { t0: 71.00, t1: 71.62, box: [52, 1232, 1216, 952], r: 30, col: '#62D8FF', sw: 10, silent: true },  // cele patru service-uri
        ],
        lab: [[P0 + .05, 'NOUL SOFT TURBO DOCTOR', 'OFERTĂ RAPIDĂ', 'c'], [A.instant5 - .02, 'RĂSPUNS', 'INSTANT', 'y'],
          [A.lucrurile6 - .02, 'CUM FUNCȚIONEAZĂ?', 'FOARTE SIMPLU', 'g'], [A.voi6 - .02, 'PASUL 1', 'TRIMIȚI POZA TALONULUI', 'c', 64],
          [A.noi6 - .02, 'PASUL 2', 'CĂUTĂM ÎN BAZA DE DATE', 'c', 64], [A.si6 - .02, 'PASUL 3', 'PREȚUL, APROAPE INSTANT', 'y', 64],
          [A.disp6 - .06, 'DISPONIBILITATE', 'ALEGI SERVICE-UL', 'c']],
        note: [[57.85, '✓ CITIM DOAR DATELE MAȘINII', 60.1], [67.35, '✓ DATELE MAȘINII, DE PE TALON', A.si6 - .05], [70.32, '✓ MANOPERA INCLUSĂ', 70.86], [72.55, '✓ OFERTA PENTRU SERVICE-UL ALES']] },
    ],
    fx: [
      // hook: patru impacturi (al doilea și al treilea = cele mari)
      { k: 'flash', t: B1 - .08, a: .3 }, { k: 'punch', t: B1, a: .06, sh: 12 },
      { k: 'punch', t: A.blocat0, a: .05, sh: 10 },
      { k: 'flash', t: B2 - .11, a: .7 }, { k: 'punch', t: B2, a: .15, sh: 30 }, { k: 'glitch', t: B2, d: .18 }, { k: 'shock', t: B2 + .01, x: 540, y: Y2, r: 720, n: 2, col: '#FF4B4B' },
      { k: 'flash', t: B3 - .11, a: .75 }, { k: 'punch', t: B3, a: .16, sh: 34 }, { k: 'glitch', t: B3, d: .2 }, { k: 'shock', t: B3 + .01, x: 540, y: Y3, r: 760, n: 2, col: '#FFD21F', col2: '#FFFFFF' },
      { k: 'flash', t: B4 - .1, a: .35 }, { k: 'punch', t: B4, a: .07, sh: 14 },
      { k: 'glitch', t: HB - .05, d: .14 },
      { k: 'punch', t: A.multumim0, a: .05, sh: 8 },
      // trecerile dintre clipuri
      { k: 'glitch', t: CLIP[1] - .04, d: .12 }, { k: 'glitch', t: CLIP[2] - .04, d: .12 },
      // monitorul
      { k: 'punch', t: A.n744b, a: .07, sh: 12 }, { k: 'flash', t: A.n1000 - .1, a: .25 }, { k: 'punch', t: A.n1000, a: .07, sh: 12 }, { k: 'punch', t: A.libere2 + .05, a: .06, sh: 12 },
      // selfie
      { k: 'punch', t: A.ramas2, a: .05, sh: 8 }, { k: 'punch', t: A.astazi2, a: .04 }, { k: 'punch', t: A.soft3, a: .05, sh: 8 },
      // telefonul: fundalul se estompează cât stă pe ecran
      { k: 'veil', t0: P0 + .35, t1: P1 + .08, in: .4, out: .34, a: .8 },
      { k: 'punch', t: 69.13, a: .05, sh: 10 },
    ],
    sfx: [[HB - .1, 'whoosh', .6], [CLIP[1] - .1, 'whoosh', .5], [CLIP[2] - .1, 'whoosh', .5], [A.astazi2 + .05, 'shimmer', .35], [69.13, 'ding', .45]],
    bursts: [[B2 + .04, 540, Y2 + 20, 5, 380, 1.2]],   // scântei doar pe primul impact mare: cadrul de copertă (~4,9 s) rămâne curat
  };
};
