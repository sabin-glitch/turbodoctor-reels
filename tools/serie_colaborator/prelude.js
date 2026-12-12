window.REEL_CFG = ({ aw, ew, S0, SEND, TEND }) => {
  const CUTS = __CUTS__, LEAKS = __LEAKS__;   // tăieturile montajului primit (s) și stop-cadrele puse în locul tranzițiilor colorate
  const nextCut = t => CUTS.find(c => c > t + .05) ?? SEND, prevCut = t => [...CUTS].reverse().find(c => c <= t) ?? 0;
  const stop = (t, pad = .26) => nextCut(t) - pad;          // un element care nu continuă pe cadrul următor se stinge înaintea tăieturii
  const BOOMS = (B) => { const items = [], fx = [], bursts = [], hide = [];
    B.forEach((b, i) => { const big = !!b.big, first = i === 0 && b.t < .3;
      items.push({ k: 'boom', t: b.t, dur: b.end - b.t, txt: b.txt, y: b.y, size: b.size, col: b.col || '#FFFFFF', from: big ? 3.8 : 2.6, sh: big ? 24 : 14, ca: big ? 30 : 18, riser: false,
        bg: b.bg ?? (big ? .6 : (first ? .5 : .3)), cg: first ? .25 : 0, gg: first ? undefined : 0, glow: b.glow || (b.col === '#FF4B4B' ? 'rgba(255,75,75,.6)' : (big ? undefined : 'rgba(98,216,255,.55)')) });
      if (big) fx.push({ k: 'flash', t: b.t - .11, a: .45 });
      fx.push({ k: 'punch', t: b.t, a: big ? .14 : .07, sh: big ? 30 : 14 });
      if (b.ring !== false && b.end - b.t > .5 && nextCut(b.t) - b.t > .55) fx.push({ k: 'shock', t: b.t + .01, x: 540, y: b.y, r: big ? 430 : 480, n: 1, w: big ? 30 : undefined, col: b.col === '#FF4B4B' ? '#FF4B4B' : '#FFFFFF' });
      if (b.sparks) bursts.push([b.t + .04, 540, b.y, 6, 420, 1.3]); hide.push([b.t - .1, b.end + .06]); });
    return { items, fx, bursts, hide }; };
  const upto = (t, mx = 1.6) => Math.min(nextCut(t) - .02, t + mx);
  const KIN = (t, txt, o = {}) => ({ k: 'kin', t: t - .02, dur: Math.min(o.dur ?? 1.1, stop(t, .05) - t), txt, ig: .3, gg: 0, col: o.col || '#FFD21F', y: o.y ?? 1330, size: o.size ?? 230, rot: o.rot ?? -4 });
  const RED = '#FF4B4B', YEL = '#FFD21F', GRN = '#4ADE80';
  const FILE = (t, rows, o = {}) => ({ k: 'file', t0: Math.max(prevCut(t) + .12, t - .1), t1: o.t1 ?? stop(t), top: 800, ecg: o.ecg || 'crit',
    rows: [[Math.max(prevCut(t) + .25, t), 'PACIENT', rows[0], '', o.ico || 'automobile'], ...rows.slice(1)] });
  const LIST = (t, title, rows, t1, o = {}) => ({ k: 'list', t0: Math.max(prevCut(t) + .1, t - .1), t1, top: 1005 - Math.max(0, rows.length - 3) * 64, ico: 'wrench', title, w: o.w || 640, rows });
  const STAMP = (t, txt, col = 'red', t1) => ({ k: 'stamp', t, t1: t1 ?? stop(t), txt, col, x: 540, y: 1130, s: .5, rot: -7 });
  const r = (w, x, txt, flag, k) => [aw(w, x, k) - .04, txt, flag], f = (w, x, lab, val, col = 'r', ico = 'warning', k) => [aw(w, x, k) - .04, lab, val, col, ico];
  const S = (() => {
__BODY__
  })();
  const PT = S.PT ?? 775;
  const HB = BOOMS(S.hook || []), XB = BOOMS(S.booms || []);
  const kins = (S.items || []).filter(o => o.k === 'kin');
  const merged = [];
  [...HB.hide, ...XB.hide, ...kins.map(o => [o.t - .08, o.t + o.dur + .06]), ...__HIDE__, ...(S.hide || [])].sort((a, b) => a[0] - b[0]).forEach(h => {
    const c = CUTS.find(c => Math.abs(c - h[1]) < .1); if (c != null) h = [h[0], c + .08];     // ascuns până după tăietură, altfel subtitrarea clipește un cadru
    if (merged.length && h[0] <= merged[merged.length - 1][1] + .25) merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], h[1]); else merged.push(h.slice()); });
  const items = (S.items || []).map(o => (o.k === 'schem' && o.top == null) ? Object.assign({ top: PT }, o) : o);
  // hook sticker (12.12.2026): the topic as an emoji, top right, from the first frame of the hook (visible without sound, clear of the face)
  const HEND = (S.hookEnd ?? (S.hook && S.hook.length ? S.hook[0].end : 2));
  const STK = S.stk ? [{ k: 'stk', ico: S.stk, t0: .06, t1: Math.min(HEND, nextCut(.1)) - .12, x: S.stkX ?? 905, y: S.stkY ?? 330, size: S.stkSize ?? 150, rot: 10 }] : [];
  return {
    capTop: S.capTop ?? 1312, hideCap: merged, tags: S.tags || {},
    hook: { tag: S.tag, end: (S.hookEnd ?? (S.hook && S.hook.length ? S.hook[0].end : 2)) - .04 },
    stages: S.stages || [],
    items: [...HB.items, ...XB.items, ...STK, ...items],
    fx: [...HB.fx, ...XB.fx, ...kins.map(o => ({ k: 'punch', t: o.t + .02, a: .07, sh: 10 })), ...(S.fx || [])],
    sfx: S.sfx || [], bursts: [...HB.bursts, ...XB.bursts],
  };
};
