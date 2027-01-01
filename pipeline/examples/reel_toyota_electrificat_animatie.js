// „Toată lumea spune că viitorul este electric. Noi spunem că este electrificat.” — videoclip explicativ schematic (Toyota: hibrid vs. electric),
// cu vocea lui Sabin din ElevenLabs, 01.01.2027. Cerut de Sabin cu hook-ul dictat de el: ce crede Toyota, motoarele noi 1.5 și 2.0 gândite
// pentru hibrid, comparația de cost inițial și de cost de exploatare, de ce merge Toyota pe hibrid.
// Cadrele (frames_base) vin din tools/anim_toyota: fiecare scenă e desenată direct pe cuvintele vocii (toy_scenes.py), cu titlurile, cifrele și
// sursele în cadru; cifrele și calculele sunt în toy_facts.py. Aici sunt doar titlurile din hook, culorile din subtitrări și cardul de final.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const B1 = .12, V = aw(0, 'viitorul') - .03, E = aw(0, 'electric') - .03;          // faza 1: „toată lumea spune…”
  const N = aw(0, 'Noi') - .03, EF = aw(0, 'electrificat') - .03;                      // faza 2: „noi spunem…”
  const P1 = N - .04;                                                                   // faza 1 iese chiar înainte de „Noi”
  const HE = ew(0, 'electrificat') + .18;                                               // titlurile ies; mașina hibridă rămâne până la „ce crede”
  const HK = aw(1, 'Hai') - .12;                                                        // de aici încep subtitrările
  const CY = '#62D8FF', YEL = '#FFD21F', WH = '#FFFFFF';
  const b = (t, t1, txt, y, size, col, o = {}) => ({ k: 'boom', t, dur: t1 - t, txt, y, size, col, riser: false, from: 3.0, sh: 14, ca: 18, ...o });
  return {
    hideCap: [[0, HK - .05]],
    items: [
      b(B1, P1, 'TOATĂ LUMEA SPUNE:', 300, 84, WH, { from: 2.2, sh: 8, ca: 10 }),
      b(V, P1, 'VIITORUL E', 436, 150, WH, { from: 3.0, sh: 14, ca: 16 }),
      b(E, P1, 'ELECTRIC', 654, 236, CY, { from: 3.6, sh: 24, ca: 26, glow: 'rgba(98,216,255,.55)' }),
      b(N, HE, 'NOI SPUNEM:', 340, 124, WH, { from: 3.0, sh: 14, ca: 16 }),
      b(EF, HE, 'ELECTRIFICAT', 536, 178, YEL, { from: 3.8, sh: 26, ca: 28, glow: 'rgba(255,210,31,.5)' }),
    ],
    fx: [
      { k: 'flash', t: E - .11, a: .6 }, { k: 'shock', t: E + .01, x: 540, y: 654, r: 720, n: 2, col: CY, col2: WH },
      { k: 'flash', t: N - .1, a: .35 },
      { k: 'flash', t: EF - .11, a: .75 }, { k: 'shock', t: EF + .01, x: 540, y: 536, r: 780, n: 2, col: YEL, col2: WH },
    ],
    bgFix: [[0, SEND]],
    tags: {
      1: { toyota: 'y', gigantul: 'y', pariaza: 'r', totul: 'r', full: 'c', electrica: 'c' },
      2: { akio: 'y', toyoda: 'y', electricele: 'c', 30: 'y', piata: 'y', dusmanul: 'r', carbonul: 'r', motorul: 'g' },
      3: { regula: 'y', 1690: 'y' },
      4: { materiile: 'y', prime: 'y', bateria: 'c', electrice: 'c', 6: 'y', plugin: 'g', 90: 'y', hibride: 'g' },
      5: { toyota: 'y', motoare: 'c', benzina: 'y', 15: 'y', 20: 'y', hibrid: 'g' },
      6: { patru: 'y', cilindri: 'c', turbo: 'c', mici: 'g', joase: 'g', sistem: 'c', hibrid: 'g', consum: 'y', 15: 'g' },
      7: { banii: 'y', hibridul: 'g', 33000: 'y', euro: 'y', electrica: 'c', 38500: 'y' },
      8: { hibridul: 'g', 42: 'y', lei: 'y', electrica: 'c', 21: 'g', acasa: 'g', 35: 'y', statia: 'c', rapida: 'c' },
      9: { diferenta: 'y', pret: 'y', 10: 'y', ani: 'y', doar: 'r', acasa: 'g' },
      10: { toyota: 'y', hibrid: 'g', putin: 'g', priza: 'c', baterie: 'c', 70: 'y', mica: 'g' },
      11: { electrica: 'c', locul: 'g', viitorul: 'y', doar: 'r', electric: 'c', electrificat: 'y' },
    },
  };
};
