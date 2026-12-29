// v2 – Reel „De ce cedează turbinele hibride?” – răspuns la comentariul lui Onofrei Narcis (29.12.2026)
// Cerut de Sabin: primele ~15 s rămân filmarea lui (comentariul + ce înseamnă hibridizarea, pe piesa reală), apoi totul devine
// videoclip explicativ schematic pe vocea lui: cadrele de la T0 încolo sunt randate de tools/anim_hibride (secțiunea 3D a turbinei din
// tools/blender_turbo_lagare + roata supradimensionată, contoare, comparația roților), fiecare mișcare legată de un cuvânt din voce.
// Titlurile, etichetele și panourile părții schematice sunt în animație; aici sunt doar comentariul, chip-urile de pe filmare, subtitrările și sunetele.
window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const T0 = 15.55;                                   // aici se termină filmarea și începe schema (între „…în acea turbină.” și „Trebuie avut în vedere…”)
  const A = {
    atunci: aw(0, 'Atunci'), hib: aw(0, 'hibridizează'), marirea: aw(1, 'mărirea'), rotii: aw(1, 'roții'), alezarea: aw(1, 'alezarea'), pentru: aw(1, 'pentru'),
    internelor: aw(2, 'internelor'), turbinei: aw(2, 'turbinei'), raman: aw(2, 'rămân'), ax: aw(2, 'ax'), preia: aw(2, 'preia'), forta: aw(2, 'forță'), comprime: aw(2, 'comprime'), aer: aw(2, 'aer'),
    supra: aw(3, 'supradimensionată'), limitele: aw(3, 'limitele'), maxime: aw(3, 'maxime'), cam: aw(3, 'Cam'), stock: aw(3, 'stock'), hibrid: aw(3, 'hibrid'), mare: aw(3, 'mare'), multe: aw(3, 'multe'),
    acest: aw(4, 'Acest'), boost: aw(4, 'boost'), mare2: aw(4, 'mare'), dar: aw(4, 'dar'), maxime2: aw(4, 'maxime'), strica: aw(4, 'strica'), normal: aw(4, 'normal'),
  };
  return {
    hook: { tag: 'RĂSPUNS LA COMENTARIU · TURBINE HIBRIDE', l1: '', l2: '', car: '', y: -46, end: A.atunci - .15 },
    items: [
      // comentariul: mare în hook, apoi stă exact peste stickerul TikTok ars în filmare (44–520 × 228–519), fără poza omului
      { k: 'comment', t0: -.5, t1: T0 - .012, outD: .001, name: 'Onofrei Narcis', initial: 'O', col: '#7C8BA1', w: 520, compact: true, y: 222, s: 1.93,
        mini: 1.15, miniX: 38, miniY: 222, miniS: .97,
        text: '<div style="font-size:40px;line-height:1.2;padding-bottom:36px">de ce cedeaza<br>turbinele hibride ?<br>chiar sunt curios</div>' },
      { k: 'chip', t0: A.hib - .05, t1: T0 - .3, y: 606, ph: [[A.hib - .05, 'gear', 'TURBINĂ HIBRIDIZATĂ =', 'blue'], [A.marirea - .05, 'wrench', 'ROATĂ COMPRESOR MAI MARE', 'yellow'],
        [A.alezarea - .05, 'hammer_and_wrench', '+ CARCASĂ ALEZATĂ', 'yellow'], [A.pentru + .35, 'gear', 'CA ROATA SĂ ÎNCAPĂ ÎN TURBINĂ', 'blue']] },
      { k: 'ring', t0: A.rotii - .12, t1: A.alezarea - .2, track: 'track_wheel', p: [400, 1145], r: 250, col: '#62D8FF' },
      { k: 'ring', t0: A.alezarea - .05, t1: A.pentru + .25, track: 'track_wheel', p: [400, 1145], r: 372, col: '#FF4B4B' },
    ],
    fx: [
      { k: 'xray', t0: T0 - .34, t1: T0 - .02 }, { k: 'flash', t: T0 - .1, a: .8 },
      { k: 'flash', t: A.supra - .06, a: .32 }, { k: 'flash', t: A.strica - .06, a: .28 },
    ],
    sfx: [
      [T0 - .34, 'scan', .5], [T0 - .04, 'whoosh', .7],
      [A.internelor + .02, 'pop', .4], [A.internelor + .38, 'pop', .4], [A.internelor + .74, 'pop', .4], [A.turbinei + .02, 'pop', .4], [A.raman + .05, 'lock', .5],
      [A.ax - .06, 'shimmer', .35], [A.forta - .05, 'tick2', .45], [A.aer - .05, 'tick2', .45],
      [A.supra - .6, 'rise', .5], [A.supra, 'boom', .6], [A.limitele, 'riser', .3], [A.maxime + .1, 'alarm', .3],
      [A.cam - .3, 'whoosh', .5], [A.stock - .05, 'pop', .5], [A.hibrid - .05, 'pop', .6], [A.mare - .05, 'tick2', .5], [A.multe - .2, 'data', .35],
      [A.acest - .35, 'whoosh', .5], [A.boost, 'riser', .32], [A.mare2, 'ding', .4],
      [A.dar, 'impact', .4], [A.maxime2 + .1, 'alarm', .3], [A.strica - .04, 'crack', .55], [A.strica, 'hit', .4], [A.normal - .1, 'pop', .4],
    ],
    bursts: [],
    bgFix: [[T0, SEND]],
    hideCap: [[A.supra - .06, aw(3, 'care') - .06]],     // cuvântul e prea lat pentru un rând de subtitrare; apare în titlul animației exact atunci
    tags: {
      0: { turbina: 'c', hibridizeaza: 'y' },
      1: { marirea: 'y', rotii: 'c', compresor: 'c', alezarea: 'y', carcasei: 'c', roata: 'c' },
      2: { restul: 'y', internelor: 'c', turbinei: 'c', aceleasi: 'y', ax: 'c', forta: 'y', comprime: 'y', aer: 'c' },
      3: { roata: 'c', supradimensionata: 'r', limitele: 'r', maxime: 'r', compresor: 'c', stock: 'c', hibrid: 'y', mare: 'y', multe: 'y', palete: 'c' },
      4: { moment: 'y', boost: 'g', mare: 'g', admisie: 'c', turbina: 'c', limitele: 'r', maxime: 'r', strica: 'r', repede: 'r', normal: 'y', tuning: 'y' },
    },
  };
};
