// v2 – Reel r0092 – „Motoare în lucru la Turbo Doctor Piatra Neamț” (IMG_0092, un singur clip filmat ca tur, fără tăieturi, 153 s)
// clip: 0–13.9 curtea (Audi-ul cu capota ridicată, mașinile parcate) · 13.9 Audi Q5 2.0 · 31.9 BMW E61 N47 · 56 motorul 1.5 pe stand · 87 chiulasa Mazda 2.2
//       · 111.7 Dacia Dokker 1.5 · 143.9 hala cu mașinile în lucru · fără fețe în cadru (el filmează)
// Plăcuțele de înmatriculare (Audi „NT…”, mașinile din curte, taxiul „BC…”, Nissan, SUV-ul galben, VW, mașina neagră) estompate local pe src/cfr.mp4,
// urmărite cadru cu cadru (track_plate.py + blur_tracks.py, 05.12.2026).
// Temă (ca turul aprobat din Iași, 01.11): „vizita de gardă”: fiecare motor = un pacient (capitol + fișă), bara „ÎN LUCRU · PIATRA NEAMȚ” sus,
// raportul de gardă la final, pe ultimul cadru încetinit. Hook boom în trei trepte peste prima frază.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const A = {
    turbo0: aw(0, 'Turbo'), piatra0: aw(0, 'Piatra'), pe0: aw(0, 'Pe'), zeci0: aw(0, 'zeci'),
    vrem1: aw(1, 'vrem'), prezentare1: aw(1, 'prezentare'),
    audi2: aw(2, 'Audi'), n2: aw(2, '2'), urmeaza2: aw(2, 'urmează'),
    pentru3: aw(3, 'pentru'), demontarea3: aw(3, 'demontarea'), segmentare3: aw(3, 'segmentare'), bloc3: aw(3, 'bloc'),
    bmw4: aw(4, 'BMW'), n47: aw(4, 'N47'),
    consum5: aw(5, 'consum'), unde5: aw(5, 'unde'),
    constatare6: aw(6, 'constatare'), segmentare6: aw(6, 'segmentare'),
    motor7: aw(7, 'Motor'), opel7: aw(7, 'Opel'), dupa7: aw(7, 'după'),
    recond8: aw(8, 'recondiționare'), chiulasa8: aw(8, 'chiulasă'),
    deja9: aw(9, 'deja'), sau9: aw(9, 'S-au'), set9: aw(9, 'set'), cuzineti9: aw(9, 'cuzineți'), ax9: aw(9, 'ax'), pompa9: aw(9, 'pompă'),
    kit10: aw(10, 'kit'), motorizarea10: aw(10, 'Motorizarea'),
    consum11: aw(11, 'consum'), consum11b: aw(11, 'consum', 1), sa11: aw(11, 'S-a'),
    segmentare12: aw(12, 'segmentare'), rectificata12: aw(12, 'rectificată'), urmand12: aw(12, 'urmând'),
    remontata13: aw(13, 'remontată'), ulterior13: aw(13, 'ulterior'), gata13: aw(13, 'gata'),
    dacia14: aw(14, 'Dacia'), n15b: aw(14, '1.5'), parcul14: aw(14, 'parcul'),
    masina15: aw(15, 'Mașină'), supra15: aw(15, 'supraîncălzire'), termostat15: aw(15, 'termostat'), blocat15: aw(15, 'blocat'),
    sa16: aw(16, 'S-a'), decizia16: aw(16, 'decizia'), bineinteles16: aw(16, 'Bineînțeles'), recond16: aw(16, 'recondiționare'),
    recond17: aw(17, 'recondiționare'), curatare17: aw(17, 'curățare'), remontare17: aw(17, 'remontare'),
    acestea18: aw(18, 'Acestea'), lucru18: aw(18, 'lucru'),
  };
  // HOOK: „5 MOTOARE ÎN LUCRU” (impactul mare) → „LA TURBO DOCTOR” (pe „Turbo Doctor”) → „PIATRA NEAMȚ” (pe „Piatra Neamț”)
  const B1 = .12, B2 = A.turbo0 - .03, B3 = A.piatra0 - .03, HB = A.pe0 - .12;
  // capitolele: [t, nr, titlu, sub, mașina pe bară]
  const CH = [[A.audi2 - .05, 'PACIENTUL 1 / 5', 'AUDI Q5', '2 LITRI · DIESEL', 'AUDI Q5 · 2.0 DIESEL'],
              [A.bmw4 - .05, 'PACIENTUL 2 / 5', 'BMW E61', 'N47 · 2 LITRI', 'BMW E61 · N47'],
              [A.motor7 - .05, 'PACIENTUL 3 / 5', 'MOTOR 1.5', 'OPEL SAU FORD · DUPĂ 2020', 'MOTOR 1.5 · OPEL / FORD'],
              [A.motorizarea10 - .05, 'PACIENTUL 4 / 5', 'MAZDA 2.2', 'CONSUM DE ULEI ȘI ANTIGEL', 'MAZDA 2.2'],
              [A.dacia14 - .05, 'PACIENTUL 5 / 5', 'DACIA DOKKER 1.5', 'DIN PARCUL PROPRIU', 'DACIA DOKKER 1.5']];
  const CHD = 1.65, CE = CH.map(c => c[0] + CHD);  // CE[i] = când se termină cardul de capitol
  const items = [], fx = [];
  CH.forEach(([t, k, title, sub]) => {
    fx.push({ k: 'veil', t0: t, t1: t + CHD - .05, out: .16 }, { k: 'flash', t, a: .45 }, { k: 'glitch', t, d: .12 });
    items.push({ k: 'chap', t0: t, t1: t + CHD, kicker: k, title, sub, y: 880 });
  });
  items.push({ k: 'band', t0: HB, t1: SEND, y: 222, w: 980, h: 76, kicker: 'ÎN LUCRU',  // ~50 caractere încap pe bară (kicker + text + sub)
    ph: [[HB, 'TURBO DOCTOR PIATRA NEAMȚ', 'VIZITA DE GARDĂ'], ...CH.map(([t, k, , , car]) => [t, car, 'PACIENT ' + k.replace('PACIENTUL ', '').replace(/ /g, '')]),
      [A.acestea18 - .05, 'O PARTE DIN MAȘINILE ÎN LUCRU', 'PIATRA NEAMȚ']] });

  // ---- HOOK: boom în trei trepte, peste cer (cadru curat pentru copertă)
  items.push({ k: 'boom', t: B1, dur: HB - B1, txt: '<span style="color:#FFD21F">5</span> MOTOARE ÎN LUCRU', y: 500, size: 112, col: '#FFFFFF', from: 3.8, sh: 24, ca: 30, bg: 1, glow: 'rgba(255,210,31,.55)' },
    { k: 'boom', t: B2, dur: HB - B2, txt: 'LA TURBO DOCTOR', y: 690, size: 100, col: '#FFFFFF', from: 2.6, sh: 14, ca: 18, riser: false, bg: .6, glow: 'rgba(98,216,255,.55)' },
    { k: 'boom', t: B3, dur: HB - B3, txt: 'PIATRA NEAMȚ', y: 880, size: 150, col: '#FFD21F', from: 2.8, sh: 16, ca: 20, riser: false, bg: .8, glow: 'rgba(255,210,31,.6)' });

  // ---- intro: „zeci de lucrări” + cuprinsul turului pe „o scurtă prezentare pe partea de motoare”
  items.push({ k: 'kin', t: A.zeci0 - .02, dur: 1.5, txt: 'ZECI DE LUCRĂRI', col: '#FFD21F', y: 1100, size: 120, rot: -4 });
  items.push({ k: 'list', t0: A.vrem1 - .05, t1: CH[0][0] - .15, ico: 'gear', title: 'PREZENTARE · MOTOARE ÎN LUCRU',
    rows: [[A.prezentare1, 'AUDI Q5 · 2.0 DIESEL'], [A.prezentare1 + .4, 'BMW E61 · N47'], [A.prezentare1 + .8, 'MOTOR 1.5 · OPEL / FORD'],
      [A.prezentare1 + 1.2, 'MAZDA 2.2'], [A.prezentare1 + 1.6, 'DACIA DOKKER 1.5']] });

  // ---- 1 · AUDI Q5 2.0 diesel: urmează să intre în lucru (demontare + segmentare completă)
  items.push({ k: 'file', t0: CE[0] + .05, t1: A.pentru3 - .1, no: '', ecg: 'ok', rows: [[CE[0] + .1, 'PACIENT', 'AUDI Q5', 'c', 'automobile'],
    [A.n2, 'MOTOR', '2 LITRI · DIESEL', 'y', 'svc_motor'], [A.urmeaza2, 'STATUS', 'URMEAZĂ SĂ INTRE ÎN LUCRU', 'y', 'stopwatch']] });
  items.push({ k: 'pipe', t0: A.pentru3 - .05, t1: CH[1][0] - .25, ico: 'hammer_and_wrench', title: 'PLANUL DE LUCRU · AUDI Q5',
    steps: [[A.demontarea3, 'wrench', 'DEMONTAREA<br>MOTORULUI'], [A.segmentare3, 'nutbolt', 'SEGMENTARE<br>COMPLETĂ'], [A.bloc3, 'gear', 'BLOC MOTOR<br>ȘI CHIULASĂ']] });

  // ---- 2 · BMW E61 N47: consum de ulei → demontare, constatare chiulasă + bloc, segmentare
  items.push({ k: 'file', t0: CE[1] + .05, t1: A.unde5 - .1, no: '', ecg: 'crit', rows: [[CE[1] + .1, 'PACIENT', 'BMW E61', 'c', 'automobile'],
    [A.n47 - .02, 'MOTOR', 'N47 · 2 LITRI', 'y', 'svc_motor'], [A.consum5, 'PROBLEMĂ', 'CONSUM DE ULEI', 'r', 'oil_drum']] });
  items.push({ k: 'schem', t0: A.unde5 - .05, t1: A.segmentare6 - .3, top: 268, h: 430, type: 'oilPaths', title: 'SCHEMĂ · CONSUM DE ULEI', sub: 'CHIULASĂ + BLOC MOTOR',
    P: { noSmoke: true }, stepNames: ['DEMONTARE', 'CONSTATARE'],
    steps: [[A.unde5 - .05, 'Mașina intră în demontare completă', '', 0], [A.constatare6 - .05, 'Constatare: chiulasa și blocul motor', 'y', 3]],
    sfx: [[A.constatare6, 'impact', .45]] });
  items.push({ k: 'def', t0: A.segmentare6 - .05, t1: CH[2][0] - .25, term: 'SEGMENTARE',
    text: 'Înlocuirea segmenților: inelele de pe piston care țin compresia și nu lasă uleiul să urce în cameră.' });

  // ---- 3 · MOTOR 1.5 (Opel sau Ford, după 2020): recondiționare completă, deja în remontare, piesele înlocuite
  items.push({ k: 'file', t0: CE[2] + .05, t1: A.deja9 - .1, no: '', ecg: 'ok', rows: [[CE[2] + .1, 'PACIENT', 'MOTOR 1.5 LITRI', 'c', 'svc_motor'],
    [A.opel7, 'MARCA', 'OPEL SAU FORD', 'y', 'automobile'], [A.dupa7, 'FABRICAȚIE', 'DUPĂ 2020', 'y', 'calendar'],
    [A.recond8, 'SOSIT PENTRU', 'RECONDIȚIONARE COMPLETĂ', 'g', 'hammer_and_wrench'], [A.chiulasa8, 'ZONE', 'CHIULASĂ + BLOC MOTOR', 'c', 'nutbolt']] });
  items.push({ k: 'chip', t0: A.deja9 - .05, t1: A.sau9 - .3, y: 330, ph: [[A.deja9 - .05, 'wrench', 'DEJA ÎN REMONTARE', 'green']] });
  items.push({ k: 'list', t0: A.sau9 - .05, t1: CH[3][0] - .25, ico: 'nutbolt', title: 'PIESE ÎNLOCUITE · MOTOR 1.5',
    rows: [[A.set9, 'SET SEGMENȚI'], [A.cuzineti9, 'CUZINEȚI'], [A.ax9, 'AX CAME · TACHEȚI · CULBUTORI'], [A.pompa9, 'POMPĂ DE ULEI'], [A.kit10, 'KIT DISTRIBUȚIE']] });

  // ---- 4 · MAZDA 2.2: consum de ulei + antigel → segmentare făcută, chiulasă rectificată, urmează remontarea și predarea
  items.push({ k: 'file', t0: CE[3] + .05, t1: A.sa11 - .1, no: '', ecg: 'crit', rows: [[CE[3] + .1, 'PACIENT', 'MAZDA 2.2', 'c', 'automobile'],
    [A.consum11, 'PROBLEMĂ', 'CONSUM DE ULEI', 'r', 'oil_drum'], [A.consum11b, 'PROBLEMĂ', 'CONSUM DE ANTIGEL', 'r', 'droplet']] });
  items.push({ k: 'pipe', t0: A.sa11 - .05, t1: CH[4][0] - .25, ico: 'hammer_and_wrench', title: 'LUCRĂRI · MAZDA 2.2',
    steps: [[A.segmentare12, 'nutbolt', 'SEGMENTARE<br>FĂCUTĂ'], [A.rectificata12, 'gear', 'CHIULASĂ<br>RECTIFICATĂ'], [A.remontata13, 'wrench', 'URMEAZĂ<br>REMONTAREA'],
      [A.gata13, 'check_mark_button', 'APOI<br>PREDAREA']] });
  items.push({ k: 'kin', t: A.rectificata12 - .02, dur: 1.2, txt: 'RECTIFICATĂ', col: '#4ADE80', y: 1100, size: 130, rot: -4 });

  // ---- 5 · DACIA DOKKER 1.5 (parcul propriu): supraîncălzire, termostat blocat → motor înlocuit + anexele recondiționate
  items.push({ k: 'file', t0: CE[4] + .05, t1: A.masina15 - .1, no: '', ecg: 'crit', rows: [[CE[4] + .1, 'PACIENT', 'DACIA DOKKER', 'c', 'automobile'],
    [A.n15b, 'MOTOR', '1.5', 'y', 'svc_motor'], [A.parcul14, 'DIN', 'PARCUL PROPRIU AL FIRMEI', 'g', 'key']] });
  items.push({ k: 'schem', t0: A.masina15 - .05, t1: A.bineinteles16 - .3, top: 268, h: 430, type: 'engineSwap', title: 'SCHEMĂ · ÎNLOCUIREA MOTORULUI', sub: 'DACIA DOKKER 1.5',
    stepNames: ['PROBLEMA', 'DECIZIA'],
    steps: [[A.masina15 - .05, 'Supraîncălzirea motorului: un termostat blocat', 'r', 0], [A.sa16 - .05, 'S-a luat decizia de înlocuire a motorului', 'y', 1]],
    sfx: [[A.decizia16, 'impact', .45]] });
  items.push({ k: 'kin', t: A.blocat15 - .02, dur: 1.2, txt: 'TERMOSTAT BLOCAT!', col: '#FF3B30', y: 1100, size: 112, rot: -4 });
  items.push({ k: 'list', t0: A.bineinteles16 - .05, t1: A.acestea18 - .35, ico: 'hammer_and_wrench', title: 'S-A EFECTUAT ȘI · DOKKER 1.5',
    rows: [[A.recond16, 'INJECTOARE RECONDIȚIONATE'], [A.recond17, 'TURBO RECONDIȚIONAT'], [A.curatare17, 'ADMISIE ȘI EVACUARE CURĂȚATE COMPLET'],
      [A.remontare17, 'MAȘINA: ÎN REMONTARE COMPLETĂ']] });

  // ---- finalul turului: hala cu mașinile în lucru
  items.push({ k: 'kin', t: A.lucru18 - .02, dur: 1.4, txt: 'ÎN LUCRU', col: '#FFD21F', y: 1100, size: 130, rot: -4 });

  // ---- raportul de gardă (pe ultimul cadru, încetinit, fără fețe)
  items.push({ k: 'tip', t0: SEND + .1, t1: TEND - .15, top: 300, title: 'RAPORTUL DE GARDĂ', sub: 'ÎN LUCRU LA TURBO DOCTOR PIATRA NEAMȚ', ico: 'stethoscope',
    rows: [[SEND + .35, 'wrench', 'Audi Q5 2.0 diesel: urmează demontarea și segmentarea'], [SEND + 1.05, 'oil_drum', 'BMW E61 N47: consum de ulei, constatare chiulasă și bloc'],
      [SEND + 1.75, 'nutbolt', 'Motor 1.5 Opel/Ford: piese înlocuite, deja în remontare'], [SEND + 2.45, 'gear', 'Mazda 2.2: segmentare făcută, chiulasa rectificată'],
      [SEND + 3.15, 'hammer_and_wrench', 'Dacia Dokker 1.5: motor înlocuit, anexele recondiționate']] });

  fx.push({ k: 'flash', t: B1 - .08, a: .75 }, { k: 'punch', t: B1, a: .16, sh: 34 }, { k: 'glitch', t: B1, d: .2 }, { k: 'shock', t: B1 + .01, x: 540, y: 500, r: 760, n: 2, col: '#FFD21F' },
    { k: 'flash', t: B2 - .11, a: .45 }, { k: 'punch', t: B2, a: .08, sh: 16 },
    { k: 'flash', t: B3 - .11, a: .5 }, { k: 'punch', t: B3, a: .1, sh: 20 }, { k: 'shock', t: B3 + .01, x: 540, y: 880, r: 560, n: 1, col: '#FFD21F' },
    { k: 'glitch', t: HB - .05, d: .14 },
    { k: 'punch', t: A.consum5, a: .05 }, { k: 'punch', t: A.consum11, a: .05 }, { k: 'punch', t: A.supra15, a: .05 }, { k: 'punch', t: A.blocat15, a: .07, sh: 12 },
    { k: 'punch', t: A.decizia16, a: .05 });

  return {
    hook: { tag: 'VIZITA DE GARDĂ · 5 PACIENȚI', end: HB },
    hideCap: [[0, HB - .05]],
    stages: null,
    tags: {
      0: { turbo: 'g', doctor: 'g', piatra: 'y', neamt: 'y', zeci: 'y', lucrari: 'y' },
      1: { prezentare: 'c', motoare: 'c' },
      2: { audi: 'c', q5: 'c', 2: 'y', litri: 'y', diesel: 'y', lucru: 'y', turbo: 'g', doctor: 'g', piatra: 'y', neamt: 'y' },
      3: { demontarea: 'y', motorului: 'c', segmentare: 'g', completa: 'g', bloc: 'c', motor: 'c', chiulasa: 'c' },
      4: { bmw: 'c', e61: 'c', n47: 'c', 2: 'y', litri: 'y' },
      5: { problema: 'r', consum: 'r', ulei: 'r', demontare: 'y', completa: 'y' },
      6: { constatare: 'g', chiulasei: 'c', blocului: 'c', motor: 'c', segmentare: 'g', completa: 'g' },
      7: { motor: 'c', 15: 'y', litri: 'y', opel: 'c', ford: 'c', 2020: 'y' },
      8: { reconditionare: 'g', completa: 'g', chiulasa: 'c' },
      9: { bloc: 'c', motor: 'c', remontare: 'g', inlocuit: 'g', segmenti: 'c', cuzineti: 'c', ax: 'c', came: 'c', tacheti: 'c', culbutori: 'c', pompa: 'c', ulei: 'c' },
      10: { kit: 'c', distributie: 'c', mazda: 'c', 22: 'y' },
      11: { probleme: 'r', consum: 'r', ulei: 'r', antigel: 'r' },
      12: { segmentare: 'g', chiulasa: 'c', rectificata: 'g' },
      13: { remontata: 'g', gata: 'g', predare: 'g', client: 'y' },
      14: { dacia: 'c', dokker: 'c', 15: 'y', parcul: 'y', propriu: 'y' },
      15: { probleme: 'r', supraincalzire: 'r', termostat: 'r', blocat: 'r' },
      16: { decizia: 'y', inlocuire: 'y', motorului: 'c', reconditionare: 'g', injectoare: 'c' },
      17: { reconditionare: 'g', turbo: 'c', curatare: 'g', admisie: 'c', evacuare: 'c', remontare: 'g', completa: 'g' },
      18: { turbo: 'g', doctor: 'g', piatra: 'y', neamt: 'y', lucru: 'y' },
    },
    items, fx, sfx: [[HB - .1, 'whoosh', .6]],
    bursts: [[B1 + .04, 540, 500, 8, 560, 1.7], [B3 + .04, 540, 880, 6, 380, 1.0], [A.blocat15 + .02, 540, 1100, 6, 300, .9]],
  };
};
