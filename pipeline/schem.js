// Turbo Doctor – engineering schematics (blueprint style), drawn per frame as SVG strings.
// Every function: (tl, ph, pt, P, t, o) -> inner SVG for a 914 x H canvas.
//   tl = seconds since panel start, ph = current step index, pt = seconds since that step started, P = params.
// Original drawings for Turbo Doctor; simplified, generic mechanisms (no brand artwork).
window.SCHEM = (() => {
  const C = { cy: '#62D8FF', cyD: 'rgba(98,216,255,.38)', w: '#EAF6FF', dim: 'rgba(234,246,255,.6)', red: '#FF4B4B', yel: '#FFD21F', grn: '#4ADE80', org: '#FF8A3D',
    oil: '#E9A928', oilD: '#7A5208', steel: '#A9BCD0', steelD: '#5B6F86', body: '#0E2742', body2: '#13355A', bg: '#071425', smoke: '#9FB3C8' };
  const f = x => (+x).toFixed(1);
  const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const eo = p => 1 - Math.pow(1 - cl(p), 3);
  const eio = p => { p = cl(p); return p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2; };
  const P2 = (cx, cy, r, a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  const rad = d => d * Math.PI / 180;
  const T = (x, y, s, o = {}) => `<text x="${f(x)}" y="${f(y)}" font-family="${o.fam || 'JB'}" font-weight="${o.w || 800}" font-size="${o.s || 19}" fill="${o.c || C.w}" text-anchor="${o.a || 'start'}" letter-spacing="${o.ls ?? 1.5}"${o.op != null ? ` opacity="${o.op}"` : ''}>${s}</text>`;
  const tag = (x, y, s, col = C.cy, anchor = 'middle', size = 19, op = 1) => {
    const w = s.length * (size * 0.6 + 1.5) + 26, h = size * 1.55; const x0 = anchor === 'middle' ? x - w / 2 : anchor === 'end' ? x - w : x;
    return `<g opacity="${op}"><rect x="${f(x0)}" y="${f(y - h / 2)}" width="${f(w)}" height="${f(h)}" rx="8" fill="rgba(7,20,37,.94)" stroke="${col}" stroke-width="2.5"/>` + T(x0 + w / 2, y + size * 0.36, s, { c: col, a: 'middle', s: size }) + '</g>';
  };
  const ARW = (x1, y1, x2, y2, col = C.cy, w = 4, h = 14) => {
    const a = Math.atan2(y2 - y1, x2 - x1); const p1 = [x2 - h * Math.cos(a - .45), y2 - h * Math.sin(a - .45)], p2 = [x2 - h * Math.cos(a + .45), y2 - h * Math.sin(a + .45)];
    const xe = x2 - h * .6 * Math.cos(a), ye = y2 - h * .6 * Math.sin(a);
    return `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(xe)}" y2="${f(ye)}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/><path d="M ${f(x2)} ${f(y2)} L ${f(p1[0])} ${f(p1[1])} L ${f(p2[0])} ${f(p2[1])} Z" fill="${col}"/>`;
  };
  const DBL = (x1, y1, x2, y2, col = C.red, w = 4) => { const mx = (x1 + x2) / 2, my = (y1 + y2) / 2; return ARW(mx, my, x2, y2, col, w) + ARW(mx, my, x1, y1, col, w); };
  const drop = (x, y, r, col = C.oil, op = 1) => `<path d="M ${f(x)} ${f(y - r * 1.9)} C ${f(x + r * .9)} ${f(y - r * .6)} ${f(x + r)} ${f(y + r * .2)} ${f(x)} ${f(y + r)} C ${f(x - r)} ${f(y + r * .2)} ${f(x - r * .9)} ${f(y - r * .6)} ${f(x)} ${f(y - r * 1.9)} Z" fill="${col}" opacity="${op}"/>`;
  const glowC = (x, y, r, col, op) => `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}" fill="${col}" opacity="${f(op)}"/>`;
  const rnd = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const xmark = (x, y, s = 30, col = C.red, w = 9) => `<path d="M ${f(x - s)} ${f(y - s)} L ${f(x + s)} ${f(y + s)} M ${f(x + s)} ${f(y - s)} L ${f(x - s)} ${f(y + s)}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
  const check = (x, y, s = 24, col = C.grn, w = 8) => `<path d="M ${f(x - s)} ${f(y)} L ${f(x - s * .3)} ${f(y + s * .7)} L ${f(x + s)} ${f(y - s * .8)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const spark = (x, y, k, col = C.yel, n = 6, L = 20) => { let s = ''; for (let i = 0; i < n; i++) { const a = rad(i * 360 / n + k * 40); s += `<line x1="${f(x + Math.cos(a) * 6)}" y1="${f(y + Math.sin(a) * 6)}" x2="${f(x + Math.cos(a) * L)}" y2="${f(y + Math.sin(a) * L)}" stroke="${col}" stroke-width="4" stroke-linecap="round"/>`; } return s; };
  const emoji = (x, y, s, name) => `<image href="assets/emoji/${name}.png" x="${f(x - s / 2)}" y="${f(y - s / 2)}" width="${s}" height="${s}"/>`;

  // ---------- generic gauge (used by the gauge card) ----------
  function _gauge(fr, zones, ends, mid) {
    const cx = 298, cy = 262, R = 214; let s = '';
    const arc = (a0, a1, r, col, w) => { const [x0, y0] = P2(cx, cy, r, a0), [x1, y1] = P2(cx, cy, r, a1); return `<path d="M ${f(x0)} ${f(y0)} A ${r} ${r} 0 0 1 ${f(x1)} ${f(y1)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="butt"/>`; };
    s += arc(Math.PI, 2 * Math.PI, R, 'rgba(255,255,255,.08)', 34);
    zones.forEach(([a, b, col]) => { s += arc(Math.PI + a * Math.PI, Math.PI + b * Math.PI, R, col, 30); });
    for (let i = 0; i <= 20; i++) { const a = Math.PI + i / 20 * Math.PI; const big = i % 5 === 0; const [x0, y0] = P2(cx, cy, R - 30, a), [x1, y1] = P2(cx, cy, R - (big ? 58 : 44), a);
      s += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${C.w}" stroke-width="${big ? 5 : 3}" opacity="${big ? .9 : .5}"/>`; }
    s += T(cx - R + 10, cy + 34, ends[0], { s: 22, c: C.dim, a: 'middle' }) + T(cx + R - 10, cy + 34, ends[1], { s: 22, c: C.dim, a: 'middle' });
    if (mid) s += T(cx, cy - 92, mid, { s: 22, c: C.dim, a: 'middle' });
    const a = Math.PI + cl(fr, 0, 1.02) * Math.PI; const [nx, ny] = P2(cx, cy, R - 40, a); const [bx1, by1] = P2(cx, cy, 16, a + Math.PI / 2), [bx2, by2] = P2(cx, cy, 16, a - Math.PI / 2);
    const ncol = fr > .8 ? C.red : fr > .6 ? C.yel : C.w;
    s += `<path d="M ${f(bx1)} ${f(by1)} L ${f(nx)} ${f(ny)} L ${f(bx2)} ${f(by2)} Z" fill="${ncol}" stroke="#000" stroke-opacity=".4" stroke-width="2"/>`;
    s += `<circle cx="${cx}" cy="${cy}" r="24" fill="#0B1F36" stroke="${C.w}" stroke-width="5"/>`;
    return s;
  }

  // ---------- shared turbo core (side section) ----------
  function turboCore(dx, dy, rot, opt = {}) {
    // housing (fixed), rotating assembly offset by dx,dy (and rot for broken part)
    let s = '';
    const yc = 215; // shaft centre line
    // compressor housing (left) & turbine housing (right) – fixed outlines
    s += `<path d="M 262 108 C 190 96 118 116 98 168 L 98 262 C 118 314 190 334 262 322" fill="none" stroke="${C.cyD}" stroke-width="6"/>`;
    s += `<path d="M 652 108 C 724 96 796 116 816 168 L 816 262 C 796 314 724 334 652 322" fill="none" stroke="${C.cyD}" stroke-width="6"/>`;
    s += T(150, 368, 'COMPRESOR', { s: 17, c: C.dim, a: 'middle' }) + T(764, 368, 'TURBINĂ', { s: 17, c: C.dim, a: 'middle' });
    // bearing housing (fixed)
    s += `<rect x="352" y="146" width="210" height="138" rx="18" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    s += `<rect x="440" y="104" width="34" height="46" fill="${opt.oilFeed ? C.oil : C.body2}" stroke="${C.cy}" stroke-width="3"/>`;
    s += `<rect x="440" y="282" width="34" height="34" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/>`;
    // seals at both ends (housing bore)
    const sc = opt.sealBad ? C.red : C.grn;
    s += `<rect x="350" y="${yc - 20}" width="8" height="40" fill="${sc}"/><rect x="556" y="${yc - 20}" width="8" height="40" fill="${sc}"/>`;
    // rotating assembly
    const brk = opt.breakX; // x of the break (turbine side moves with rot)
    const g1 = `<g transform="translate(${f(dx)} ${f(dy)})">`;
    let a = '';
    // shaft
    a += `<rect x="236" y="${yc - 9}" width="${brk ? brk - 236 : 446}" height="18" rx="4" fill="${C.steel}" stroke="${C.steelD}" stroke-width="2"/>`;
    // bearings (journal) – drawn with the shaft for clarity
    const bc = opt.bearBad ? C.red : C.body2;
    a += `<rect x="382" y="${yc - 26}" width="34" height="52" rx="5" fill="${bc}" stroke="${C.cy}" stroke-width="2.5"/><rect x="500" y="${yc - 26}" width="34" height="52" rx="5" fill="${bc}" stroke="${C.cy}" stroke-width="2.5"/>`;
    // compressor wheel (left)
    const spin = (opt.spin || 0);
    a += `<path d="M 248 ${yc - 70} L 248 ${yc + 70} L 172 ${yc + 46} Q 150 ${yc} 172 ${yc - 46} Z" fill="${C.body2}" stroke="${C.cy}" stroke-width="3.5"/>`;
    for (let i = 0; i < 5; i++) { const yy = yc - 56 + ((i * 28 + spin * 140) % 140); a += `<line x1="170" y1="${f(yc + (yy - yc) * .6)}" x2="246" y2="${f(yy)}" stroke="${C.cy}" stroke-width="2.5" opacity=".7"/>`; }
    let b = '';
    if (!brk) {
      b += `<path d="M 666 ${yc - 70} L 666 ${yc + 70} L 742 ${yc + 46} Q 764 ${yc} 742 ${yc - 46} Z" fill="${C.body2}" stroke="${C.cy}" stroke-width="3.5"/>`;
      for (let i = 0; i < 5; i++) { const yy = yc - 56 + ((i * 28 + spin * 140) % 140); b += `<line x1="744" y1="${f(yc + (yy - yc) * .6)}" x2="668" y2="${f(yy)}" stroke="${C.cy}" stroke-width="2.5" opacity=".7"/>`; }
      s += g1 + a + b + '</g>';
    } else {
      // broken: turbine side rotates down around the break point
      b += `<rect x="${brk + 6}" y="${yc - 9}" width="${682 - brk - 6}" height="18" rx="4" fill="${C.steel}" stroke="${C.steelD}" stroke-width="2"/>`;
      b += `<path d="M 666 ${yc - 70} L 666 ${yc + 70} L 742 ${yc + 46} Q 764 ${yc} 742 ${yc - 46} Z" fill="${C.body2}" stroke="${C.red}" stroke-width="3.5"/>`;
      s += g1 + a + '</g>' + `<g transform="translate(${f(dx)} ${f(dy + (opt.drop || 0))}) rotate(${f(rot)} ${brk} ${yc})">` + b + '</g>';
      // crack zigzag
      s += `<path d="M ${brk - 2} ${yc - 16} L ${brk + 6} ${yc - 6} L ${brk - 4} ${yc + 2} L ${brk + 7} ${yc + 16}" fill="none" stroke="${C.red}" stroke-width="4" stroke-linejoin="round"/>`;
    }
    return s;
  }

  // 1) turbo axial / radial play -> broken core (Ford Transit)
  function turboPlay(tl, ph, pt, P) {
    let s = ''; const r = eo(pt / .35);
    let dx = 0, dy = 0, rot = 0, dropY = 0;
    if (ph === 1) dx = 11 * Math.sin(pt * 11) * r;
    if (ph === 2) dy = 9 * Math.sin(pt * 13) * r;
    const broken = ph >= 3;
    if (broken) { rot = 9 * eo(pt / .45); dropY = 10 * eo(pt / .45); }
    s += turboCore(dx, dy, rot, { spin: broken ? 0 : tl * 2.4, breakX: broken ? 610 : 0, drop: dropY, sealBad: ph >= 3, bearBad: ph >= 1, oilFeed: true });
    s += T(457, 92, 'ULEI', { s: 17, c: C.oil, a: 'middle' });
    s += tag(457, 330 + 34, 'LAGĂRE', ph >= 1 ? C.red : C.cy, 'middle', 18);
    if (ph === 0) { s += tag(250, 48, 'AXUL TURBINEI (MIEZ)', C.cy, 'middle', 19); s += ARW(250, 66, 300, 204, C.cy, 3); }
    if (ph === 1) { s += DBL(300 + dx, 52, 614 + dx, 52, C.red, 5); s += tag(457 + dx, 52, 'JOC AXIAL', C.red, 'middle', 22); s += T(457, 404, 'AXUL SE MIȘCĂ PE LUNGIME (FAȚĂ-SPATE)', { s: 19, c: C.dim, a: 'middle' }); }
    if (ph === 2) { s += DBL(126, 120 + dy, 126, 310 + dy, C.red, 5) + DBL(788, 120 + dy, 788, 310 + dy, C.red, 5); s += tag(457, 52, 'JOC RADIAL', C.red, 'middle', 22);
      if (Math.abs(Math.sin(pt * 13)) > .85) { s += spark(176, 160 + dy, pt * 10, C.yel, 5, 18) + spark(740, 270 + dy, pt * 10 + 2, C.yel, 5, 18); }
      s += T(457, 404, 'AXUL SE MIȘCĂ LATERAL → ROȚILE ATING CARCASA', { s: 19, c: C.dim, a: 'middle' }); }
    if (broken) {
      const fl = Math.max(0, 1 - pt * 2); if (fl > 0) s += glowC(610, 215, 40 + 60 * (1 - fl), C.red, .5 * fl);
      s += tag(610, 52, 'MIEZ RUPT', C.red, 'middle', 24);
      for (let i = 0; i < 8; i++) { const k = ((pt * .9 + i / 8) % 1); const side = i % 2 ? 1 : -1; const x0 = side < 0 ? 350 : 564; s += drop(x0 + side * k * 120, 215 + 40 * k * k + (i % 3) * 8, 6, C.oil, 1 - k); }
      s += T(457, 404, 'PIERDERI DE ULEI PRIN ETANȘĂRI', { s: 19, c: C.oil, a: 'middle' });
    }
    return s;
  }

  // 2) turbo oil seals leak (Ford Focus)
  function turboOil(tl, ph, pt, P) {
    let s = turboCore(0, 0, 0, { spin: tl * 2.4, sealBad: ph >= 1, oilFeed: true });
    // oil circulation in centre housing
    for (let i = 0; i < 6; i++) { const k = ((tl * .8 + i / 6) % 1); const y = 110 + k * 200; s += drop(457, y, 6, C.oil, ph >= 1 ? .6 : .95); }
    s += T(492, 120, 'ULEI SPRE LAGĂRE', { s: 16, c: C.oil }) + T(492, 312, 'RETUR ÎN BAIE', { s: 16, c: C.oil });
    if (ph >= 1) {
      for (let i = 0; i < 10; i++) { const k = ((pt * .8 + i / 10) % 1); const side = i % 2 ? 1 : -1; const x0 = side < 0 ? 350 : 564; s += drop(x0 + side * k * 150, 215 + (i % 4 - 1.5) * 10, 6, C.oil, 1 - k * .8); }
      s += tag(457, 52, 'ETANȘĂRI UZATE', C.red, 'middle', 22);
    }
    if (ph >= 2) {
      s += tag(170, 404, 'ULEI ÎN ADMISIE', C.oil, 'middle', 18) + tag(720, 404, 'ULEI ÎN EVACUARE / DPF', C.oil, 'middle', 18);
      for (let i = 0; i < 5; i++) { const k = ((pt * .6 + i / 5) % 1); s += glowC(840 + k * 40, 180 - k * 120, 14 + k * 26, C.smoke, .35 * (1 - k)); }
    }
    return s;
  }

  // 3) injector over-fuelling -> melted / cracked piston (Suzuki SX4)
  function injectorSpray(tl, ph, pt, P) {
    let s = ''; const x0 = 307, x1 = 607, cx = 457;
    // head + walls
    s += `<rect x="250" y="40" width="414" height="64" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    s += `<line x1="${x0}" y1="104" x2="${x0}" y2="420" stroke="${C.cy}" stroke-width="6"/><line x1="${x1}" y1="104" x2="${x1}" y2="420" stroke="${C.cy}" stroke-width="6"/>`;
    // injector
    s += `<rect x="${cx - 16}" y="0" width="32" height="98" rx="6" fill="${C.steelD}" stroke="${ph >= 1 ? C.red : C.cy}" stroke-width="3"/><path d="M ${cx - 9} 98 L ${cx + 9} 98 L ${cx} 116 Z" fill="${C.steel}"/>`;
    s += tag(cx + 120, 30, 'INJECTOR', ph >= 1 ? C.red : C.cy, 'middle', 18);
    if (!P || P.cyl !== '') s += T(x0 - 14, 140, (P && P.cyl) || 'CILINDRUL 3', { s: 18, c: C.dim, a: 'end' });
    // piston (slight motion)
    const py = 262 + 10 * Math.sin(tl * 3.2) * (ph >= 3 ? 0 : 1);
    const heat = ph >= 2 ? eo(pt / 1.2) : 0; const melted = ph >= 3;
    const crown = heat > 0 ? `rgb(${Math.round(lerp(169, 255, heat))},${Math.round(lerp(188, 110, heat))},${Math.round(lerp(208, 40, heat))})` : C.steel;
    let top = `M ${x0 + 5} ${py} L ${cx - 70} ${py} Q ${cx} ${py + 46} ${cx + 70} ${py} L ${x1 - 5} ${py}`;
    if (melted) top = `M ${x0 + 5} ${py} L ${cx - 120} ${py} L ${cx - 104} ${py + 22} L ${cx - 86} ${py + 8} L ${cx - 70} ${py + 30} Q ${cx} ${py + 46} ${cx + 70} ${py} L ${x1 - 5} ${py}`;
    s += `<path d="${top} L ${x1 - 5} ${py + 150} L ${x0 + 5} ${py + 150} Z" fill="${crown}" stroke="${melted ? C.red : C.steelD}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) s += `<line x1="${x0 + 5}" y1="${py + 22 + i * 12}" x2="${x1 - 5}" y2="${py + 22 + i * 12}" stroke="${C.steelD}" stroke-width="3"/>`;
    s += T(x1 + 18, py + 70, 'PISTON', { s: 18, c: C.dim });
    if (melted) { s += `<path d="M ${cx - 96} ${py + 16} L ${cx - 80} ${py + 52} L ${cx - 98} ${py + 80} L ${cx - 78} ${py + 118} L ${cx - 92} ${py + 148}" fill="none" stroke="${C.red}" stroke-width="5" stroke-linejoin="round"/>`;
      s += tag(160, py + 70, 'TOPIT + CRĂPAT', C.red, 'middle', 20); }
    if (heat > 0 && !melted) for (let i = 0; i < 4; i++) { const k = ((tl * 1.2 + i / 4) % 1); s += `<path d="M ${cx - 90 + i * 60} ${py - 6 - k * 40} q 8 -10 0 -20 q -8 -10 0 -20" fill="none" stroke="${C.org}" stroke-width="3" opacity="${f(1 - k)}"/>`; }
    // spray jets
    if (!melted) {
      const heavy = ph >= 1; const angs = [-62, -38, -14, 14, 38, 62]; const L = heavy ? (py - 116) / Math.cos(rad(14)) + 8 : 70; const n = heavy ? 9 : 5;
      const cyc = (tl * (heavy ? 2.2 : 3)) % 1; const show = heavy || cyc < .45;
      if (show) angs.forEach((ad, j) => { const a = rad(90 + ad); for (let i = 0; i < n; i++) { const k = (i + 1) / n; const rr = (heavy ? 5.5 : 3) * (heavy ? 1 : (1 - k * .5));
        const len = Math.min(L, Math.abs(ad) > 40 ? L * .85 : L); const x = cx + Math.cos(a) * len * k * (heavy ? 1 : cyc / .45 + .2), y = 116 + Math.sin(a) * len * k * (heavy ? 1 : cyc / .45 + .2);
        s += `<circle cx="${f(x)}" cy="${f(y)}" r="${f(rr)}" fill="${heavy ? C.yel : '#A5E9FF'}" opacity="${heavy ? .9 : .8}"/>`; } });
      if (!heavy && cyc > .4 && cyc < .7) { const q = Math.sin((cyc - .4) / .3 * Math.PI); s += `<ellipse cx="${cx}" cy="${f((116 + py) / 2)}" rx="${f(70 + 50 * q)}" ry="${f((py - 116) / 3)}" fill="#FFB347" opacity="${f(.5 * q)}"/><ellipse cx="${cx}" cy="${f((116 + py) / 2)}" rx="${f(30 + 30 * q)}" ry="${f((py - 116) / 6)}" fill="#FFE8A3" opacity="${f(.6 * q)}"/>`; s += T(cx + 200, 200, 'ARDERE NORMALĂ', { s: 16, c: C.dim, a: 'middle' }); }
      if (heavy) { s += tag(160, 200, 'PREA MULTĂ MOTORINĂ', C.yel, 'middle', 18); s += `<ellipse cx="${cx}" cy="${f(py + 6)}" rx="140" ry="9" fill="${C.yel}" opacity=".55"/>`; }
    } else {
      for (let i = 0; i < 7; i++) { const k = ((pt * .5 + i / 7) % 1); s += glowC(cx + (rnd(i) - .5) * 160 + k * 140, 220 - k * 170, 16 + k * 28, C.smoke, .45 * (1 - k)); }
      s += tag(cx + 230, 150, 'FUM ALBASTRU', C.smoke, 'middle', 18);
    }
    return s;
  }

  // 4) timing chain: tensioner fails -> chain goes slack -> skips a tooth -> engine out of time (Dacia 1.0 TCe)
  function chainSkip(tl, ph, pt, P) {
    let s = ''; const A = [360, 112], B = [614, 112], Cc = [487, 350], RA = 56, RC = 40;
    const skip = ph >= 2 ? 16 * eo(pt / .25) + (ph === 2 ? 3 * Math.exp(-pt * 6) * Math.sin(pt * 40) : 0) : 0;
    const run = ph >= 3 ? 0 : tl;
    const sprocket = (c, R, ang, col) => { let g = `<circle cx="${c[0]}" cy="${c[1]}" r="${R}" fill="${C.body}" stroke="${col}" stroke-width="4"/>`;
      for (let i = 0; i < 16; i++) { const a = rad(ang + i * 22.5); const [x0, y0] = P2(c[0], c[1], R - 2, a), [x1, y1] = P2(c[0], c[1], R + 7, a); g += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${col}" stroke-width="5"/>`; }
      g += `<circle cx="${c[0]}" cy="${c[1]}" r="${R * .3}" fill="${C.body2}" stroke="${col}" stroke-width="3"/>`; return g; };
    const camAng = run * 60 + skip, crankAng = run * 120;
    // left (slack-side) run between left cam and crank, with the tensioner pushing on it
    const P1 = [A[0] - RA - 6, A[1]], P2r = [Cc[0] - RC - 6, Cc[1]];
    const dx = P2r[0] - P1[0], dy = P2r[1] - P1[1], L = Math.hypot(dx, dy); const d = [dx / L, dy / L], n = [-d[1], d[0]]; // n points outward (left)
    const M = [(P1[0] + P2r[0]) / 2, (P1[1] + P2r[1]) / 2];
    const slack = ph === 0 ? 0 : (ph === 1 ? eo(pt / .5) : 1);
    let off = lerp(-12, 46, slack); if (ph >= 1 && ph < 3) off += (ph === 1 ? 10 : 6) * Math.sin(pt * 17) * (ph === 2 ? Math.exp(-pt * .8) + .3 : 1);
    const Cq = [M[0] + n[0] * off * 2, M[1] + n[1] * off * 2];
    const chainCol = ph >= 1 ? C.yel : C.steel;
    const path = `M ${A[0]} ${A[1] - RA - 6} L ${B[0]} ${B[1] - RA - 6} A ${RA + 6} ${RA + 6} 0 0 1 ${B[0] + RA + 6} ${B[1]} L ${Cc[0] + RC + 6} ${Cc[1]} A ${RC + 6} ${RC + 6} 0 0 1 ${f(P2r[0])} ${f(P2r[1])} Q ${f(Cq[0])} ${f(Cq[1])} ${f(P1[0])} ${f(P1[1])} A ${RA + 6} ${RA + 6} 0 0 1 ${A[0]} ${A[1] - RA - 6} Z`;
    s += `<path d="${path}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="15"/><path d="${path}" fill="none" stroke="${chainCol}" stroke-width="9" stroke-dasharray="12 6" stroke-dashoffset="${f(-run * 90)}"/>`;
    s += sprocket(A, RA, camAng, C.cy) + sprocket(B, RA, camAng, C.cy) + sprocket(Cc, RC, crankAng, C.cy);
    // tensioner: shoe follows the run when healthy; retracted (failed) when slack
    const shoeOff = ph === 0 ? -12 + 14 : lerp(2, 78, slack);
    const S1 = [P1[0] + d[0] * 46 + n[0] * shoeOff, P1[1] + d[1] * 46 + n[1] * shoeOff], S2 = [P2r[0] - d[0] * 46 + n[0] * shoeOff, P2r[1] - d[1] * 46 + n[1] * shoeOff];
    const SM = [M[0] + n[0] * (shoeOff + (ph === 0 ? -12 : 0) * 2) , M[1] + n[1] * (shoeOff + (ph === 0 ? -12 : 0) * 2)];
    const sc = ph >= 1 ? C.red : C.grn;
    s += `<path d="M ${f(S1[0])} ${f(S1[1])} Q ${f(SM[0])} ${f(SM[1])} ${f(S2[0])} ${f(S2[1])}" fill="none" stroke="${sc}" stroke-width="13" stroke-linecap="round"/>`;
    const SB = [M[0] + n[0] * (shoeOff + 6), M[1] + n[1] * (shoeOff + 6)]; const body = [M[0] + n[0] * 150, M[1] + n[1] * 150];
    s += `<line x1="${f(SB[0])}" y1="${f(SB[1])}" x2="${f(body[0])}" y2="${f(body[1])}" stroke="${C.steel}" stroke-width="10"/>`;
    s += `<g transform="translate(${f(body[0])} ${f(body[1])}) rotate(${f(Math.atan2(n[1], n[0]) * 180 / Math.PI)})"><rect x="-6" y="-26" width="82" height="52" rx="8" fill="${C.body2}" stroke="${ph >= 1 ? C.red : C.cy}" stroke-width="4"/></g>`;
    s += tag(body[0] - 10, body[1] + 62, 'ÎNTINZĂTOR', ph >= 1 ? C.red : C.cy, 'middle', 18);
    if (ph === 0) s += ARW(body[0] - n[0] * 30, body[1] - n[1] * 30, SB[0] + n[0] * 22, SB[1] + n[1] * 22, C.grn, 5);
    // timing marks
    const mark = (c, R, ang) => { const a = rad(ang - 90); const [x, y] = P2(c[0], c[1], R - 14, a); return `<circle cx="${f(x)}" cy="${f(y)}" r="8" fill="${C.yel}"/><line x1="${c[0]}" y1="${f(c[1] - R - 30)}" x2="${c[0]}" y2="${f(c[1] - R - 12)}" stroke="${C.w}" stroke-width="5" stroke-linecap="round"/>`; };
    s += mark(A, RA, ph < 2 ? 0 : skip) + mark(B, RA, ph < 2 ? 0 : skip) + mark(Cc, RC, 0);
    s += T(A[0], 26, 'AX CU CAME', { s: 16, c: C.dim, a: 'middle' }) + T(B[0], 26, 'AX CU CAME', { s: 16, c: C.dim, a: 'middle' }) + T(Cc[0], 422, 'ARBORE COTIT', { s: 16, c: C.dim, a: 'middle' });
    if (ph === 0) s += tag(790, 250, 'SINCRONIZAT', C.grn, 'middle', 22);
    if (ph === 1) s += tag(790, 250, 'LANȚ SLĂBIT', C.red, 'middle', 22);
    if (ph >= 2) { [A, B].forEach(c => { const a0 = rad(-90), a1 = rad(skip - 90); const [x0, y0] = P2(c[0], c[1], RA + 22, a0), [x1, y1] = P2(c[0], c[1], RA + 22, a1); s += `<path d="M ${f(x0)} ${f(y0)} A ${RA + 22} ${RA + 22} 0 0 1 ${f(x1)} ${f(y1)}" fill="none" stroke="${C.red}" stroke-width="6"/>`; });
      s += tag(790, 222, 'A SĂRIT UN DINTE', C.red, 'middle', 20) + tag(790, 276, 'DEFAZAT', C.red, 'middle', 20); }
    if (ph >= 3) { s += xmark(Cc[0], Cc[1], 30, C.red, 10); s += tag(790, 340, 'NU MAI PORNEȘTE', C.red, 'middle', 21); }
    return s;
  }

  // 5) wastegate flap ("bănuț") worn -> rattles -> exhaust bypasses turbine -> underboost
  function wastegate(tl, ph, pt, P) {
    let s = ''; const wc = [300, 210];
    // turbine housing scroll + wheel
    s += `<path d="M 300 70 A 140 140 0 1 1 186 300" fill="none" stroke="${C.cy}" stroke-width="7"/>`;
    s += `<path d="M 60 360 L 186 300" stroke="${C.cy}" stroke-width="7"/><path d="M 60 410 L 230 330" stroke="${C.cy}" stroke-width="7"/>`;
    const slow = ph >= 2 ? .35 : ph === 1 ? .8 : 1; const ang = tl * 400 * slow;
    s += `<circle cx="${wc[0]}" cy="${wc[1]}" r="76" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    for (let i = 0; i < 9; i++) { const a = rad(ang + i * 40); const [x0, y0] = P2(wc[0], wc[1], 20, a), [x1, y1] = P2(wc[0], wc[1], 70, a + .5); s += `<path d="M ${f(x0)} ${f(y0)} Q ${f(wc[0] + Math.cos(a + .2) * 52)} ${f(wc[1] + Math.sin(a + .2) * 52)} ${f(x1)} ${f(y1)}" fill="none" stroke="${C.cy}" stroke-width="4"/>`; }
    s += T(wc[0], 395, 'TURBINĂ', { s: 17, c: C.dim, a: 'middle' });
    // outlet pipe
    s += `<path d="M 440 150 L 860 150 M 440 270 L 860 270" stroke="${C.cy}" stroke-width="7"/>`;
    // wastegate port + flap
    const open = ph === 0 ? 0 : ph === 1 ? 4 + 5 * Math.abs(Math.sin(pt * 22)) : 26 + 4 * Math.sin(pt * 18);
    s += `<rect x="500" y="270" width="64" height="16" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/>`;
    s += `<g transform="rotate(${f(-open)} 498 278)"><rect x="498" y="262" width="74" height="14" rx="5" fill="${ph >= 1 ? C.red : C.steel}"/><circle cx="498" cy="278" r="7" fill="${C.w}"/></g>`;
    s += `<line x1="572" y1="300" x2="700" y2="380" stroke="${C.steel}" stroke-width="6"/><rect x="690" y="350" width="120" height="70" rx="14" fill="${C.body}" stroke="${C.cyD}" stroke-width="3"/>`;
    s += T(750, 392, 'ACTUATOR', { s: 15, c: C.dim, a: 'middle' });
    s += tag(536, 330, 'BĂNUȚ (CLAPETĂ)', ph >= 1 ? C.red : C.cy, 'middle', 17);
    if (ph === 1) for (let i = 0; i < 3; i++) s += `<path d="M ${590 + i * 16} ${236 - i * 4} l 8 -8 l -8 -8 l 8 -8" fill="none" stroke="${C.yel}" stroke-width="3" opacity="${f(.5 + .5 * Math.sin(pt * 30 + i))}"/>`;
    // gas particles: through wheel (main) or bypass
    const bypassShare = ph === 0 ? 0 : ph === 1 ? .3 : .75;
    for (let i = 0; i < 14; i++) { const k = ((tl * (0.7 + .1 * (i % 3)) + i / 14) % 1); const by = rnd(i) < bypassShare;
      let x, y; if (!by) { if (k < .4) { x = lerp(80, 210, k / .4); y = lerp(380, 310, k / .4); } else if (k < .7) { const a = rad(lerp(150, 330, (k - .4) / .3)); x = wc[0] + Math.cos(a) * 100; y = wc[1] + Math.sin(a) * 100; } else { x = lerp(400, 860, (k - .7) / .3); y = 210; } }
      else { if (k < .5) { x = lerp(80, 520, k / .5); y = lerp(390, 300, k / .5); } else { x = lerp(540, 860, (k - .5) / .5); y = lerp(290, 240, (k - .5) / .5); } }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${by ? C.org : C.smoke}" opacity=".85"/>`; }
    // mini boost gauge
    const fr = ph === 0 ? .62 + .03 * Math.sin(tl * 3) : ph === 1 ? .5 : lerp(.5, .18, eo(pt / .8));
    s += `<g transform="translate(694 6) scale(.36)">${_gauge(fr, [[0, .35, '#FF4B4B'], [.35, .8, '#4ADE80'], [.8, 1, '#FFD21F']], ['MIN', 'MAX'], '')}</g>`;
    s += T(802, 128, 'PRESIUNE TURBO', { s: 15, c: C.dim, a: 'middle' });
    s += T(60, 424, 'GAZE DE EVACUARE', { s: 15, c: C.dim }) + T(860, 196, 'SPRE EVACUARE', { s: 15, c: C.dim, a: 'end' });
    if (ph >= 2) { s += tag(470, 60, 'UNDERBOOST', C.red, 'middle', 24); s += tag(640, 236, 'GAZELE OCOLESC TURBINA', C.org, 'middle', 16); }
    if (ph === 1) s += tag(470, 60, 'SUNET METALIC', C.yel, 'middle', 22);
    if (ph === 0) s += tag(470, 60, 'GAZELE ROTESC TURBINA', C.grn, 'middle', 19);
    return s;
  }

  // 6) overheating -> piston expands -> oil film breaks -> scuffing -> seized (Dacia Dokker)
  function pistonSeize(tl, ph, pt, P) {
    let s = ''; const x0 = 300, x1 = 614;
    s += `<line x1="${x0}" y1="40" x2="${x0}" y2="410" stroke="${C.cy}" stroke-width="7"/><line x1="${x1}" y1="40" x2="${x1}" y2="410" stroke="${C.cy}" stroke-width="7"/>`;
    const heat = ph >= 1 ? (ph === 1 ? eo(pt / 1.2) : 1) : 0;
    const gap = lerp(9, 0, heat); const seized = ph >= 3;
    const y = seized ? 190 + 3 * Math.sin(pt * 50) * Math.exp(-pt * 4) : 190 + 60 * Math.sin(tl * 4.2 * (ph === 2 ? .7 : 1));
    const col = `rgb(${Math.round(lerp(169, 255, heat))},${Math.round(lerp(188, 118, heat))},${Math.round(lerp(208, 52, heat))})`;
    s += `<rect x="${f(x0 + 4 + gap)}" y="${f(y)}" width="${f(x1 - x0 - 8 - 2 * gap)}" height="150" rx="6" fill="${col}" stroke="${seized ? C.red : C.steelD}" stroke-width="4"/>`;
    for (let i = 0; i < 3; i++) s += `<line x1="${f(x0 + 4 + gap)}" y1="${f(y + 18 + i * 12)}" x2="${f(x1 - 4 - gap)}" y2="${f(y + 18 + i * 12)}" stroke="${C.steelD}" stroke-width="3"/>`;
    s += `<rect x="${f(x0 + 70)}" y="${f(y + 150)}" width="${f(x1 - x0 - 140)}" height="70" fill="${C.steelD}" opacity=".7"/>`;
    // oil film
    const film = ph <= 1 ? 1 : ph === 2 ? 1 - eo(pt / .8) : 0;
    if (film > 0) { s += `<rect x="${x0 + 4}" y="40" width="5" height="370" fill="${C.oil}" opacity="${f(film)}"/><rect x="${x1 - 9}" y="40" width="5" height="370" fill="${C.oil}" opacity="${f(film)}"/>`; }
    if (ph >= 2) for (let i = 0; i < 9; i++) { const yy = 70 + i * 36; const k = cl((pt - i * .05) / .3); s += `<path d="M ${x0 + 3} ${yy} l 6 10 l -6 10 l 6 10" fill="none" stroke="${C.red}" stroke-width="3" opacity="${f(k)}"/><path d="M ${x1 - 3} ${yy + 14} l -6 10 l 6 10 l -6 10" fill="none" stroke="${C.red}" stroke-width="3" opacity="${f(k)}"/>`; }
    // labels
    s += T(x0 - 16, 70, 'CILINDRU', { s: 18, c: C.dim, a: 'end' });
    if (ph === 0) { s += DBL(x0 + 4, 120, x0 + 30, 120, C.yel, 3); s += tag(x0 - 90, 120, 'JOC + ULEI', C.yel, 'middle', 17); }
    if (ph <= 1) s += tag(x0 - 130, 300, 'PELICULĂ DE ULEI', C.oil, 'middle', 16);
    if (ph === 1) s += tag(457, 36, 'PISTONUL SE DILATĂ', C.org, 'middle', 21);
    if (ph === 2) s += tag(457, 36, 'ZGÂRIETURI PE CILINDRU', C.red, 'middle', 21);
    if (seized) s += tag(457, 36, 'PISTON BLOCAT (GRIPAT)', C.red, 'middle', 22);
    // thermometer
    const tx = 800; s += `<rect x="${tx - 16}" y="60" width="32" height="270" rx="16" fill="${C.body}" stroke="${C.cy}" stroke-width="3"/><circle cx="${tx}" cy="350" r="34" fill="${heat > .6 ? C.red : C.org}" stroke="${C.cy}" stroke-width="3"/>`;
    const lev = lerp(.35, 1, heat) * (1 + .02 * Math.sin(tl * 9)); s += `<rect x="${tx - 9}" y="${f(330 - 262 * lev)}" width="18" height="${f(262 * lev)}" rx="9" fill="${heat > .6 ? C.red : C.org}"/>`;
    s += T(tx, 40, heat > .6 ? 'TEMPERATURĂ CRITICĂ' : 'TEMPERATURĂ', { s: 15, c: heat > .6 ? C.red : C.dim, a: 'middle' });
    return s;
  }

  // 7) system status map (Ford Focus: intake, injectors, exhaust, turbo, DPF)
  function systemMap(tl, ph, pt, P, t) {
    let s = ''; const N = P.nodes; // [[x,y,label,emoji]]
    const st = N.map(() => 'n'); (P.events || []).forEach(([te, i, v]) => { if (t >= te) st[i] = v; });
    const colOf = v => v === 'bad' ? C.red : v === 'ok' ? C.grn : v === 'lab' ? '#38BDF8' : C.cy;
    (P.links || []).forEach(([a, b, dashed]) => { const [xa, ya] = N[a], [xb, yb] = N[b]; const ang = Math.atan2(yb - ya, xb - xa); const ox = Math.cos(ang), oy = Math.sin(ang);
      const sx = xa + ox * 122 * Math.abs(ox) + 0, sy = ya + oy * 50, ex = xb - ox * 122 * Math.abs(ox), ey = yb - oy * 50;
      s += ARW(sx, sy, ex, ey, dashed ? C.dim : C.cyD, 5, 16);
      for (let i = 0; i < 3; i++) { const k = ((tl * .6 + i / 3) % 1); s += `<circle cx="${f(lerp(sx, ex, k))}" cy="${f(lerp(sy, ey, k))}" r="6" fill="${C.cy}" opacity=".8"/>`; } });
    N.forEach(([x, y, lab, em], i) => { const c = colOf(st[i]); const pulse = st[i] === 'bad' ? 1 + .04 * Math.sin(tl * 8) : 1;
      s += `<g transform="translate(${x} ${y}) scale(${f(pulse)})"><rect x="-118" y="-46" width="236" height="92" rx="18" fill="${C.body}" stroke="${c}" stroke-width="5"/>` + emoji(-80, 0, 52, em) + T(-44, 9, lab, { s: 22, c: C.w }) + '</g>';
      const bx = x + 104, by = y - 40; if (st[i] === 'bad') s += `<circle cx="${bx}" cy="${by}" r="20" fill="${C.red}"/>` + T(bx, by + 8, '!', { s: 26, a: 'middle', c: '#fff' });
      if (st[i] === 'ok') s += `<circle cx="${bx}" cy="${by}" r="20" fill="${C.grn}"/>` + check(bx, by, 10, '#fff', 5);
      if (st[i] === 'lab') s += `<circle cx="${bx}" cy="${by}" r="20" fill="#38BDF8"/>` + T(bx, by + 7, 'L', { s: 22, a: 'middle', c: '#fff' }); });
    return s;
  }

  // 8) oil burning paths: worn rings (from below) + valve stem seals (from above) (Suzuki SX4)
  function oilPaths(tl, ph, pt, P) {
    let s = ''; const x0 = 300, x1 = 614;
    // head with valve
    s += `<rect x="240" y="20" width="434" height="110" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    s += `<rect x="548" y="20" width="24" height="98" fill="${C.body2}" stroke="${C.cyD}" stroke-width="2"/>`; // guide
    s += `<rect x="554" y="10" width="12" height="150" fill="${C.steel}"/><path d="M 512 160 L 608 160 L 590 148 L 530 148 Z" fill="${C.steel}"/>`;
    s += `<rect x="542" y="40" width="36" height="14" rx="4" fill="${ph >= 2 ? C.red : C.grn}"/>`;
    s += tag(700, 46, 'SEMERING SUPAPĂ', ph >= 2 ? C.red : C.cy, 'start', 16);
    // cylinder + piston
    s += `<line x1="${x0}" y1="130" x2="${x0}" y2="420" stroke="${C.cy}" stroke-width="6"/><line x1="${x1}" y1="130" x2="${x1}" y2="420" stroke="${C.cy}" stroke-width="6"/>`;
    const py = 250 + 8 * Math.sin(tl * 3);
    s += `<rect x="${x0 + 5}" y="${f(py)}" width="${x1 - x0 - 10}" height="120" rx="6" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) s += `<rect x="${x0 + 5}" y="${f(py + 14 + i * 13)}" width="${x1 - x0 - 10}" height="6" fill="${ph >= 1 ? C.red : C.steelD}"/>`;
    s += tag(x0 - 100, py + 30, 'SEGMENȚI', ph >= 1 ? C.red : C.cy, 'middle', 17);
    s += `<rect x="${x0 + 5}" y="404" width="${x1 - x0 - 10}" height="16" fill="${C.oil}" opacity=".9"/>`; s += T(x0 - 16, 416, 'ULEI', { s: 16, c: C.oil, a: 'end' });
    // chamber
    const smokeOn = ph >= 3;
    if (ph >= 1) for (let i = 0; i < 8; i++) { const k = ((tl * .7 + i / 8) % 1); const side = i % 2 ? x1 - 12 : x0 + 12; s += drop(side, lerp(400, py - 20, k), 5, C.oil, 1 - k * .6); }
    if (ph >= 2) for (let i = 0; i < 6; i++) { const k = ((tl * .8 + i / 6) % 1); s += drop(560 + 10, lerp(56, 200, k), 5, C.oil, 1 - k * .5); }
    if (smokeOn) { if (!P.noSmoke) { for (let i = 0; i < 8; i++) { const k = ((pt * .5 + i / 8) % 1); s += glowC(lerp(400, 820, k) + (rnd(i) - .5) * 30, lerp(200, 120, k), 16 + k * 26, C.smoke, .45 * (1 - k)); }
      s += tag(780, 200, 'FUM ALBASTRU', C.smoke, 'middle', 18); } else { const fl = .5 + .5 * Math.sin(tl * 12); s += `<ellipse cx="457" cy="190" rx="${f(110 + 10 * fl)}" ry="34" fill="${C.org}" opacity="${f(.25 + .2 * fl)}"/>`; s += tag(780, 200, 'ULEIUL ARDE AICI', C.org, 'middle', 18); }
      s += tag(780, 380, 'CONSUM DE ULEI', C.red, 'middle', 19); }
    return s;
  }

  // 9) common-rail pressure build-up while cranking (Renault Megane): healthy vs faulty
  function railPressure(tl, ph, pt, P) {
    let s = ''; const ox = 110, oy = 370, W = 740, H = 300;
    s += `<line x1="${ox}" y1="${oy}" x2="${ox + W}" y2="${oy}" stroke="${C.dim}" stroke-width="3"/><line x1="${ox}" y1="${oy}" x2="${ox}" y2="${oy - H}" stroke="${C.dim}" stroke-width="3"/>`;
    s += T(ox + W, oy + 32, 'TIMP DE PORNIRE', { s: 17, c: C.dim, a: 'end' }); s += T(ox - 10, oy - H - 14, 'PRESIUNE ÎN RAMPĂ', { s: 17, c: C.dim });
    const thr = oy - H * .55; s += `<line x1="${ox}" y1="${f(thr)}" x2="${ox + W}" y2="${f(thr)}" stroke="${C.yel}" stroke-width="3" stroke-dasharray="12 8"/>`;
    s += T(ox + W - 6, thr + 30, 'PRAG MINIM PENTRU INJECȚIE', { s: 16, c: C.yel, a: 'end' });
    const curve = (fn, upto, col) => { let d = ''; for (let i = 0; i <= 100; i++) { const x = i / 100; if (x > upto) break; d += (i ? 'L' : 'M') + f(ox + x * W) + ' ' + f(oy - fn(x) * H); } return `<path d="${d}" fill="none" stroke="${col}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`; };
    const good = x => .86 * (1 - Math.exp(-x / .09)), bad = x => .72 * (1 - Math.exp(-x / .42));
    if (ph >= 1) { s += curve(good, ph === 1 ? eo(pt / 1.0) : 1, C.grn); if (ph > 1 || pt > .8) s += tag(ox + 160, oy - H * .97, P.goodLab || 'INSTALAȚIE SĂNĂTOASĂ: PORNEȘTE IMEDIAT', C.grn, 'start', 16); }
    if (ph >= 2) { s += curve(bad, ph === 2 ? eo(pt / 1.6) : 1, C.red); if (ph > 2 || pt > 1.2) s += tag(ox + W - 6, oy - H * .3, P.badLab || 'INJECTOARE / POMPĂ UZATE: PORNEȘTE GREU', C.red, 'end', 16); }   // P.goodLab / P.badLab (01.01.2027): textele curbelor, după ce spune vorbitorul
    if (ph >= 3) { const xg = ox + .092 * W, xb = ox + .607 * W; s += `<circle cx="${f(xg)}" cy="${f(thr)}" r="9" fill="${C.grn}"/><circle cx="${f(xb)}" cy="${f(thr)}" r="9" fill="${C.red}"/>`;
      s += DBL(xg, thr + 46, xb, thr + 46, C.yel, 4); s += tag((xg + xb) / 2, thr + 46, 'SECUNDE PIERDUTE LA PORNIRE', C.yel, 'middle', 16); }
    if (ph === 0) s += tag(ox + W / 2, oy - H * .3, 'CÂT DE REPEDE CREȘTE PRESIUNEA?', C.cy, 'middle', 19);
    return s;
  }

  // 10) engine swap (Dacia Dokker): old overheated engine out, ancillaries moved, new engine in
  function engineSwap(tl, ph, pt, P) {
    let s = '';
    const block = (x, y, col, glow, op = 1, dash = false) => { let g = `<g transform="translate(${f(x)} ${f(y)})" opacity="${f(op)}">`;
      const da = dash ? ' stroke-dasharray="14 9"' : '';
      g += `<rect x="-120" y="-40" width="240" height="150" rx="14" fill="${C.body}" stroke="${col}" stroke-width="6"${da}/><rect x="-108" y="-92" width="216" height="56" rx="10" fill="${C.body2}" stroke="${col}" stroke-width="5"${da}/>`;
      for (let i = 0; i < 4; i++) g += `<circle cx="${-78 + i * 52}" cy="-64" r="16" fill="none" stroke="${col}" stroke-width="4"/>`;
      g += `<path d="M -96 110 L 96 110 L 76 150 L -76 150 Z" fill="${C.body2}" stroke="${col}" stroke-width="5"${da}/>`;
      if (glow) g += `<rect x="-130" y="-102" width="260" height="262" rx="22" fill="none" stroke="${col}" stroke-width="3" opacity=".5"/>`;
      return g + '</g>'; };
    const OLD = 230, NEW = 684, Y = 200;
    const acc = [['gear', -150, -40], ['wrench', 150, -40], ['nutbolt', -150, 80], ['test_tube', 150, 80]];
    // old engine
    let oldX = OLD, oldOp = 1; if (ph === 2) { oldX = lerp(OLD, -260, eio(cl((pt - 1.0) / .7))); } if (ph >= 3) { oldX = -400; oldOp = 0; }
    if (oldOp > 0) s += block(oldX, Y, ph >= 1 ? C.red : C.org, false, oldOp);
    if (ph === 0) for (let i = 0; i < 5; i++) { const k = ((tl * 1.1 + i / 5) % 1); s += `<path d="M ${OLD - 80 + i * 40} ${100 - k * 70} q 10 -12 0 -24 q -10 -12 0 -24" fill="none" stroke="${C.org}" stroke-width="4" opacity="${f(1 - k)}"/>`; }
    if (ph === 1) { s += xmark(OLD, Y, 66, C.red, 13); }
    if (ph === 0) s += tag(OLD, 395, 'MOTOR VECHI', C.org, 'middle', 18);
    if (ph === 1) s += tag(OLD, 395, 'SUPRAÎNCĂLZIT', C.red, 'middle', 18);
    // new engine: arrives as an outline in ph1, gets ancillaries in ph2, goes live + centre in ph3
    let newX = 1150, newCol = C.dim, newDash = true, newOp = 1;
    if (ph === 1) newX = lerp(1150, NEW, eo(pt / .7));
    if (ph === 2) newX = NEW;
    if (ph >= 3) { newX = lerp(NEW, 457, eio(pt / .8)); newCol = C.grn; newDash = false; }
    if (ph >= 1) s += block(newX, Y, newCol, ph >= 3, newOp, newDash);
    if (ph === 1 || ph === 2) s += tag(NEW, 395, 'MOTOR NOU', C.dim, 'middle', 18);
    // ancillaries: on the old engine (ph0-1), travel (ph2), mounted on the new one (ph3)
    acc.forEach(([e, dx, dy], i) => {
      let x = OLD + dx * .62, y = Y + dy, sz = 50;
      if (ph === 2) { const k = eio(cl((pt - i * .14) / .75)); x = lerp(OLD + dx * .62, NEW + dx * .62, k); y = Y + dy - Math.sin(k * Math.PI) * 120; }
      if (ph >= 3) { x = newX + dx * .62; y = Y + dy; }
      if (ph <= 1) { x = oldX + dx * .62; }
      s += emoji(x, y, sz, e);
    });
    if (ph === 2) s += tag(457, 50, 'ANEXELE TRECUTE PE MOTORUL NOU', C.cy, 'middle', 19);
    if (ph >= 3 && pt > .7) s += tag(457, 395, 'MOTOR NOU, ECHIPAT', C.grn, 'middle', 20);
    return s;
  }

  // 11) cam timing offset + compression per cylinder (Mercedes C200)
  function camTiming(tl, ph, pt, P) {
    let s = ''; const A = [210, 130], Cc = [210, 340];
    const offOn = P.compFirst ? ph >= 2 : ph >= 1, compOn = P.compFirst ? ph >= 1 : ph >= 2; const offT = P.compFirst && ph === 2 ? pt : (P.compFirst ? 9 : pt);
    const off = offOn ? -32 * eo(offT / .6) : 0;
    const sp = (c, R, ang, col) => { let g = `<circle cx="${c[0]}" cy="${c[1]}" r="${R}" fill="${C.body}" stroke="${col}" stroke-width="4"/>`; for (let i = 0; i < 18; i++) { const a = rad(ang + i * 20); const [x0, y0] = P2(c[0], c[1], R - 2, a), [x1, y1] = P2(c[0], c[1], R + 7, a); g += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${col}" stroke-width="5"/>`; } return g; };
    s += `<path d="M ${A[0] - 66} ${A[1]} L ${Cc[0] - 46} ${Cc[1]} A 46 46 0 0 0 ${Cc[0] + 46} ${Cc[1]} L ${A[0] + 66} ${A[1]} A 66 66 0 0 0 ${A[0] - 66} ${A[1]} Z" fill="none" stroke="${offOn ? C.yel : C.steel}" stroke-width="8" stroke-dasharray="12 6" stroke-dashoffset="${f(-tl * 60)}"/>`;
    s += sp(A, 60, off, C.cy) + sp(Cc, 40, 0, C.cy);
    const [mx, my] = P2(A[0], A[1], 46, rad(off - 90)); s += `<circle cx="${f(mx)}" cy="${f(my)}" r="9" fill="${C.yel}"/><line x1="${A[0]}" y1="${A[1] - 96}" x2="${A[0]}" y2="${A[1] - 74}" stroke="${C.w}" stroke-width="6" stroke-linecap="round"/>`;
    if (offOn) { const a0 = rad(-90), a1 = rad(off - 90); const [x0, y0] = P2(A[0], A[1], 84, a0), [x1, y1] = P2(A[0], A[1], 84, a1); s += `<path d="M ${f(x0)} ${f(y0)} A 84 84 0 0 0 ${f(x1)} ${f(y1)}" fill="none" stroke="${C.red}" stroke-width="9" stroke-linecap="round"/>`; const [lx, ly] = P2(A[0], A[1], 60, rad(off - 90)); s += `<line x1="${A[0]}" y1="${A[1]}" x2="${f(lx)}" y2="${f(ly)}" stroke="${C.yel}" stroke-width="4" stroke-dasharray="6 5"/><line x1="${A[0]}" y1="${A[1]}" x2="${A[0]}" y2="${A[1] - 60}" stroke="${C.w}" stroke-width="4" stroke-dasharray="6 5"/>`; s += tag(330, 34, 'DEFAZAJ', C.red, 'middle', 21); }
    else s += tag(210, 22, 'REPERE ALINIATE', C.grn, 'middle', 18);
    s += T(210, 420, 'DISTRIBUȚIE', { s: 16, c: C.dim, a: 'middle' });
    // compression bars
    s += T(640, 40, 'COMPRESIE PE CILINDRI', { s: 18, c: C.dim, a: 'middle' });
    const base = 370, Hm = 260; [1, 2, 3, 4].forEach((c, i) => { const x = 470 + i * 92; const target = (c === 1 && compOn) ? .32 : .9; const cpt = P.compFirst ? (ph === 1 ? pt : 9) : pt; const grow = compOn ? eo(cl((cpt - i * .12) / .5)) : .9;
      const h = Hm * target * (compOn ? grow : 1); const col = (c === 1 && compOn) ? C.red : C.grn;
      s += `<rect x="${x}" y="${f(base - Hm)}" width="60" height="${Hm}" rx="8" fill="rgba(255,255,255,.06)"/><rect x="${x}" y="${f(base - h)}" width="60" height="${f(h)}" rx="8" fill="${col}"/>` + T(x + 30, base + 30, 'C' + c, { s: 20, a: 'middle', c: C.w }); });
    if (compOn) s += tag(500, 92, 'LIPSĂ COMPRESIE', C.red, 'middle', 17);
    return s;
  }

  // 12) hybrid cooling circuits (engine + inverter), leaks, pressure test (Nissan e-Power)
  function coolingHybrid(tl, ph, pt, P) {
    let s = '';
    if (ph >= 3) { // pressure test chart
      const ox = 110, oy = 360, W = 720, H = 260; const fade = eo(pt / .4);
      s += `<g opacity="${f(fade)}"><line x1="${ox}" y1="${oy}" x2="${ox + W}" y2="${oy}" stroke="${C.dim}" stroke-width="3"/><line x1="${ox}" y1="${oy}" x2="${ox}" y2="${oy - H}" stroke="${C.dim}" stroke-width="3"/>`;
      s += T(ox + W, oy + 32, 'TIMP', { s: 17, c: C.dim, a: 'end' }) + T(ox - 10, oy - H - 14, 'PRESIUNE ÎN SISTEMUL DE RĂCIRE', { s: 17, c: C.dim });
      const prog = eo(pt / 1.6); let d1 = '', d2 = ''; for (let i = 0; i <= 100; i++) { const x = i / 100; if (x > prog) break; d1 += (i ? 'L' : 'M') + f(ox + x * W) + ' ' + f(oy - .8 * H); d2 += (i ? 'L' : 'M') + f(ox + x * W) + ' ' + f(oy - (.8 - .32 * x) * H); }
      s += `<path d="${d1}" fill="none" stroke="${C.w}" stroke-width="4" stroke-dasharray="10 8"/><path d="${d2}" fill="none" stroke="${C.red}" stroke-width="7" stroke-linecap="round"/>`;
      s += T(ox + 20, oy - .8 * H - 16, 'SISTEM ETANȘ: PRESIUNEA RĂMÂNE CONSTANTĂ', { s: 15, c: C.w });
      if (prog > .7) s += tag(ox + W - 10, oy - .5 * H + 30, 'PRESIUNEA SCADE = PIERDERE', C.red, 'end', 18);
      return s + '</g>';
    }
    const loop = (x, y, w, h, col, sp) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="40" fill="none" stroke="${col}" stroke-width="8" stroke-dasharray="16 10" stroke-dashoffset="${f(-tl * sp)}"/>`;
    s += loop(40, 86, 400, 290, '#38BDF8', 60) + loop(474, 86, 400, 290, '#22D3EE', 60);
    const box = (x, y, lab, em, bad) => `<g transform="translate(${x} ${y})"><rect x="-96" y="-34" width="192" height="68" rx="14" fill="${C.body}" stroke="${bad ? C.red : C.cy}" stroke-width="4"/>` + emoji(-66, 0, 40, em) + T(-40, 8, lab, { s: 17 }) + '</g>';
    s += T(240, 30, 'CIRCUIT MOTOR TERMIC', { s: 17, c: C.dim, a: 'middle' }) + T(674, 30, 'CIRCUIT INVERTOR', { s: 17, c: C.dim, a: 'middle' });
    const egrBad = ph >= 1, invBad = ph >= 2;
    s += box(150, 86, 'MOTOR', 'gear', false) + box(330, 376, P.egrLab || 'RĂCITOR EGR', 'wrench', egrBad) + box(140, 376, 'VAS 1', 'droplet', false);
    s += box(584, 86, 'INVERTOR', 'battery', false) + box(770, 376, 'RADIATOR INV.', 'snowflake', invBad) + box(574, 376, 'VAS 2', 'droplet', false);
    if (egrBad) { for (let i = 0; i < 3; i++) { const k = ((tl * .9 + i / 3) % 1); s += drop(330 + (i - 1) * 18, 300 - k * 0 + 0, 6, '#38BDF8', 1 - k); } s += tag(330, 314, 'PIERDERE MICĂ', C.red, 'middle', 16); }
    if (invBad) { s += tag(770, 314, 'PIERDERE', C.red, 'middle', 16); }
    if (ph >= 1) s += tag(457, 230, 'TEST GARNITURĂ CHIULASĂ: NEGATIV', C.grn, 'middle', 16);
    return s;
  }

  // 13) oil filter clogged by sludge -> bypass valve opens -> unfiltered oil (Skoda)
  function oilFilter(tl, ph, pt, P) {
    let s = ''; const L = 300, R = 614;
    s += `<rect x="${L}" y="40" width="${R - L}" height="356" rx="24" fill="none" stroke="${C.cy}" stroke-width="6"/>`;
    const dirt = ph === 0 ? 0 : ph === 1 ? eo(pt / 1.6) : 1;
    const pc = `rgb(${Math.round(lerp(214, 26, dirt))},${Math.round(lerp(176, 22, dirt))},${Math.round(lerp(110, 18, dirt))})`;
    const zig = (xa, xb) => { let d = `M ${xa} 90`; for (let i = 0; i < 14; i++) { d += ` L ${i % 2 ? xa : xb} ${90 + (i + 1) * 20}`; } return d; };
    s += `<path d="${zig(342, 392)}" fill="none" stroke="${pc}" stroke-width="9" stroke-linejoin="round"/><path d="${zig(522, 572)}" fill="none" stroke="${pc}" stroke-width="9" stroke-linejoin="round"/>`;
    s += `<rect x="426" y="80" width="62" height="300" fill="${C.body}" stroke="${C.cy}" stroke-width="3"/>`; for (let i = 0; i < 8; i++) s += `<circle cx="${i % 2 ? 474 : 440}" cy="${100 + i * 36}" r="6" fill="${C.bg}" stroke="${C.cyD}" stroke-width="2"/>`;
    // bypass valve at top of centre tube
    const open = ph >= 2 ? eo(pt / .4) : 0; s += `<rect x="430" y="${f(64 - 18 * open)}" width="54" height="12" rx="5" fill="${ph >= 2 ? C.red : C.steel}"/>`; s += `<path d="M 444 ${f(40 - 18 * open)} l 8 8 l -8 8 l 8 8" fill="none" stroke="${C.steel}" stroke-width="3"/>`;
    s += tag(457 + 210, 64, 'SUPAPĂ BYPASS', ph >= 2 ? C.red : C.cy, 'middle', 16);
    s += T(457, 422, 'FILTRU DE ULEI · SECȚIUNE', { s: 16, c: C.dim, a: 'middle' });
    // particles
    for (let i = 0; i < 12; i++) { const k = ((tl * (ph === 1 ? .45 : .7) + i / 12) % 1); const left = i % 2 === 0;
      let x, y, col = C.oil;
      if (ph < 2) { if (k < .5) { x = left ? lerp(L + 14, 360, k / .5) : lerp(R - 14, 554, k / .5); y = 380 - i * 22; } else { x = lerp(left ? 380 : 534, 457, (k - .5) / .5); y = lerp(380 - i * 22, 60, (k - .5) / .5); col = ph === 1 ? '#9C7A2A' : C.oil; } if (ph === 1 && k > .35 && k < .5 && rnd(i) < dirt) { x = left ? 360 : 554; } }
      else { col = '#3B2A12'; if (k < .6) { x = left ? lerp(L + 14, 410, k / .6) : lerp(R - 14, 504, k / .6); y = lerp(360, 70, k / .6); } else { x = 457; y = lerp(60, 10, (k - .6) / .4); col = C.red; } }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${col}" opacity=".95"/>`; }
    s += ARW(457, 30, 457, -4, ph >= 2 ? C.red : C.grn, 6); s += T(520, 24, ph >= 2 ? 'ULEI NEFILTRAT SPRE MOTOR' : 'ULEI FILTRAT SPRE MOTOR', { s: 16, c: ph >= 2 ? C.red : C.grn });
    if (ph === 1) s += tag(160, 230, 'NĂMOL', C.org, 'middle', 22);
    if (ph >= 2) s += tag(160, 230, 'FILTRU BLOCAT', C.red, 'middle', 20);
    return s;
  }

  // 14) cam lobe + tappet: oil film breaks down -> metal contact -> wear (Opel Combo)
  function camWear(tl, ph, pt, P) {
    let s = ''; const cx = 457, cy = 300; const ang = tl * 2.2;
    const wear = ph >= 2 ? eo(pt / 1.2) : 0; const lift = (a) => { const c = Math.cos(a); return c > 0 ? Math.pow(c, 2) * (62 - 26 * wear) : 0; };
    let d = ''; for (let i = 0; i <= 72; i++) { const a = i / 72 * Math.PI * 2; const r = 70 + lift(a); const [x, y] = P2(cx, cy, r, a + ang - Math.PI / 2); d += (i ? 'L' : 'M') + f(x) + ' ' + f(y); }
    s += `<path d="${d} Z" fill="${C.body2}" stroke="${ph >= 2 ? C.red : C.cy}" stroke-width="5"/><circle cx="${cx}" cy="${cy}" r="18" fill="${C.steelD}"/>`;
    // contact point is at top (angle -90°): lift at the top = lift(-ang)
    const topR = 70 + lift(-ang); const tappetY = cy - topR; const film = ph === 0 ? 10 : ph === 1 ? lerp(10, 3, eo(pt / 1.2)) : 0;
    s += `<rect x="${cx - 60}" y="${f(tappetY - film - 120)}" width="120" height="120" rx="10" fill="${C.steel}" stroke="${ph >= 2 ? C.red : C.steelD}" stroke-width="4"/>`;
    if (film > 0) s += `<rect x="${cx - 60}" y="${f(tappetY - film)}" width="120" height="${f(film)}" fill="${ph === 1 ? '#8A5A0A' : C.oil}"/>`;
    s += tag(cx + 170, tappetY - 70, 'TACHET', ph >= 2 ? C.red : C.cy, 'middle', 18) + tag(cx - 210, cy + 20, 'CAMĂ', ph >= 2 ? C.red : C.cy, 'middle', 18);
    if (ph <= 1) s += tag(cx + 80, tappetY - 4, ph === 1 ? 'ULEI UZAT, PELICULĂ SUBȚIRE' : 'PELICULĂ DE ULEI', ph === 1 ? C.org : C.oil, 'start', 16);
    if (ph >= 2) { s += spark(cx, tappetY, tl * 8, C.yel, 7, 26); s += tag(cx, 36, 'CONTACT METAL PE METAL', C.red, 'middle', 22); for (let i = 0; i < 5; i++) s += `<circle cx="${cx - 40 + i * 20}" cy="${f(tappetY - 6)}" r="3" fill="${C.red}"/>`; }
    return s;
  }

  // 15) route: engine shipped from Germany to Piatra Neamț and back (Opel Combo)
  function route(tl, ph, pt, P) {
    let s = ''; const A = [180, 150], B = [740, 300];
    s += `<circle cx="${A[0]}" cy="${A[1]}" r="14" fill="${C.yel}"/><circle cx="${B[0]}" cy="${B[1]}" r="14" fill="${C.red}"/>`;
    s += tag(A[0], A[1] - 44, 'GERMANIA (CLIENT)', C.yel, 'middle', 18) + tag(B[0], B[1] + 46, 'TURBO DOCTOR PIATRA NEAMȚ', C.red, 'middle', 17);
    const ctrl = [460, 40]; const pth = `M ${A[0]} ${A[1]} Q ${ctrl[0]} ${ctrl[1]} ${B[0]} ${B[1]}`;
    s += `<path d="${pth}" fill="none" stroke="${C.cyD}" stroke-width="5" stroke-dasharray="14 10"/>`;
    const q = (k) => [ (1 - k) * (1 - k) * A[0] + 2 * (1 - k) * k * ctrl[0] + k * k * B[0], (1 - k) * (1 - k) * A[1] + 2 * (1 - k) * k * ctrl[1] + k * k * B[1] ];
    const k = ph === 0 ? eio(pt / 1.6) : ph === 1 ? 1 : 1 - eio(pt / 1.6); const [x, y] = q(k);
    s += emoji(x, y - 10, 70, 'gear');
    if (ph === 0) s += tag(457, 380, 'MOTORUL VINE LA RECONDIȚIONARE', C.cy, 'middle', 18);
    if (ph === 1) s += tag(457, 380, 'RECONDIȚIONARE COMPLETĂ', C.grn, 'middle', 20);
    if (ph >= 2) s += tag(457, 380, 'ÎNAPOI LA CLIENT', C.grn, 'middle', 20);
    return s;
  }

  // 16) rail pressure sensor -> ECU feedback loop: healthy / wrong readings / ECU blind -> injection goes haywire (BMW N47)
  //     P.real = real rail pressure (bar). Steps: 0 sensor OK, 1 sensor defective, 2 wrong/incoherent data, 3 ECU blind, 4 injection haywire
  function sensorFeedback(tl, ph, pt, P) {
    let s = ''; const bad = ph >= 1;
    // rail + injectors
    const rx = 60, ry = 300, rw = 470;
    s += `<rect x="${rx}" y="${ry - 22}" width="${rw}" height="44" rx="22" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    s += T(rx + rw / 2, ry + 112, 'RAMPA COMUNĂ + INJECTOARE', { s: 17, c: C.dim, a: 'middle' });
    for (let i = 0; i < 4; i++) { const x = rx + 70 + i * 105; const wild = ph >= 4; const amp = wild ? (.4 + .6 * rnd(i + Math.floor(tl * 6))) : .55;
      s += `<rect x="${x - 11}" y="${ry + 22}" width="22" height="46" rx="5" fill="${C.steelD}" stroke="${wild ? C.red : C.cy}" stroke-width="3"/>`;
      const cyc = ((tl * (wild ? 3.3 + i * .7 : 2.4)) + i * .25) % 1; if (cyc < .4) { const k = cyc / .4; for (let j = 0; j < 3; j++) s += `<circle cx="${f(x + (j - 1) * 12 * k)}" cy="${f(ry + 74 + 26 * k * amp * 2)}" r="${f(4 * (1 - k * .4))}" fill="${wild ? C.yel : '#A5E9FF'}" opacity="${f(1 - k * .6)}"/>`; } }
    // fuel moving inside the rail
    for (let i = 0; i < 7; i++) { const k = ((tl * .5 + i / 7) % 1); s += `<circle cx="${f(rx + 24 + k * (rw - 48))}" cy="${ry}" r="7" fill="${C.cy}" opacity=".75"/>`; }
    s += tag(rx + rw / 2 - 40, ry - 58, 'PRESIUNE REALĂ ÎN RAMPĂ', C.cy, 'middle', 18);
    // sensor at the rail end
    const sx = rx + rw + 30, sy = ry; const scol = bad ? C.red : C.grn; const pulse = bad ? 1 + .06 * Math.sin(tl * 10) : 1;
    s += `<g transform="translate(${sx} ${sy}) scale(${f(pulse)})"><rect x="-30" y="-24" width="60" height="48" rx="10" fill="${C.body}" stroke="${scol}" stroke-width="5"/><rect x="-46" y="-11" width="16" height="22" fill="${C.steel}"/>` +
      (bad ? xmark(0, 0, 11, C.red, 6) : check(0, 0, 12, C.grn, 6)) + '</g>';
    s += T(sx, sy + 58, 'SENZOR', { s: 17, c: scol, a: 'middle' });
    // ECU
    const ex = 770, ey = 120; const blind = ph >= 3;
    s += `<rect x="${ex - 112}" y="${ey - 72}" width="224" height="144" rx="16" fill="${C.body}" stroke="${blind ? C.red : C.cy}" stroke-width="5"/>`;
    s += T(ex, ey - 40, 'CALCULATOR', { s: 17, c: C.dim, a: 'middle' }) + T(ex, ey - 18, 'INJECȚIE', { s: 17, c: C.dim, a: 'middle' });
    // ECU display: what the ECU "believes" (bar) vs the real rail pressure (cyan marker)
    const bx0 = ex - 86, bw = 172, by = ey + 4, lvl = .62; let rd = lvl, rcol = C.grn;
    if (ph === 1 || ph === 2) { const q = Math.floor(tl * (ph === 2 ? 9 : 4)); rd = .1 + .85 * rnd(q + 3); rcol = C.red; }
    if (blind) { const k = .5 + .5 * Math.sin(tl * 8); s += T(ex, ey + 50, '???', { s: 46, c: C.red, a: 'middle', op: f(.6 + .4 * k) }); }
    else { s += `<rect x="${bx0}" y="${by}" width="${bw}" height="26" rx="6" fill="rgba(255,255,255,.08)"/><rect x="${bx0}" y="${by}" width="${f(bw * rd)}" height="26" rx="6" fill="${rcol}"/>`;
      s += `<line x1="${f(bx0 + bw * lvl)}" y1="${by - 8}" x2="${f(bx0 + bw * lvl)}" y2="${by + 34}" stroke="${C.cy}" stroke-width="4"/>`;
      s += T(ex, by + 56, rcol === C.grn ? 'CITIRE = REALĂ' : 'CITIRE GREȘITĂ', { s: 15, c: rcol, a: 'middle' }); }
    // signal wire sensor -> ECU
    const wx0 = sx, wy0 = sy - 26, wx1 = ex, wy1 = ey + 72; const path = `M ${wx0} ${wy0} L ${wx0} ${ey + 150} L ${wx1} ${ey + 150} L ${wx1} ${wy1}`;
    s += `<path d="${path}" fill="none" stroke="${bad ? 'rgba(255,75,75,.45)' : C.cyD}" stroke-width="5" stroke-dasharray="10 7"/>`;
    const segL = [(wy0 - (ey + 150)), (wx1 - wx0), ((ey + 150) - wy1)]; const tot = segL.reduce((a, b) => a + Math.abs(b), 0);
    const ptOn = k => { let d = k * tot; if (d < Math.abs(segL[0])) return [wx0, wy0 - d]; d -= Math.abs(segL[0]); if (d < segL[1]) return [wx0 + d, ey + 150]; d -= segL[1]; return [wx1, ey + 150 - d]; };
    for (let i = 0; i < 4; i++) { const k = ((tl * .9 + i / 4) % 1); let [x, y] = ptOn(k); if (bad) { x += (rnd(i + Math.floor(tl * 12)) - .5) * 18; y += (rnd(i + 7 + Math.floor(tl * 12)) - .5) * 18; }
      s += bad ? `<rect x="${f(x - 7)}" y="${f(y - 7)}" width="14" height="14" fill="${C.red}" transform="rotate(45 ${f(x)} ${f(y)})"/>` : `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${C.grn}"/>`; }
    s += T((wx0 + wx1) / 2 + 30, ey + 182, ph >= 2 ? 'SEMNAL INCOERENT' : 'SEMNAL', { s: 16, c: bad ? C.red : C.dim, a: 'middle' });
    // ECU commands -> rail (regulator / injectors)
    const cmdCol = blind ? C.red : C.cy; const jit = ph >= 4 ? (rnd(Math.floor(tl * 10)) - .5) * 30 : 0;
    s += ARW(ex - 112, ey, rx + rw / 2 + 60 + jit, ry - 84, cmdCol, 4, 16);
    s += T(ex - 300, ey + 34, 'COMANDĂ', { s: 16, c: cmdCol, a: 'middle' });
    if (ph >= 4) { s += tag(300, 34, 'INJECȚIA O IA RAZNA', C.red, 'middle', 21); }
    else if (ph === 0) s += tag(300, 34, 'CITIRE CORECTĂ = INJECȚIE CORECTĂ', C.grn, 'middle', 18);
    else if (ph === 3) s += tag(300, 34, 'NU MAI ȘTIE PRESIUNEA REALĂ', C.red, 'middle', 19);
    return s;
  }

  // 18) diesel filter not replaced: filter clogs -> dirt reaches the HP pump -> pump wears -> metal shavings in rail + injectors
  function fuelFilterFlow(tl, ph, pt, P) {
    let s = '';
    const pl = pts => { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
      return k => { let d = cl(k) * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const q = L[i] ? d / L[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)]; } d -= L[i]; } }; };
    const pipe = (pts, col, w = 14) => { const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
      return `<path d="${d}" fill="none" stroke="${C.cy}" stroke-width="${w + 8}" stroke-linejoin="round" stroke-linecap="round" opacity=".9"/><path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`; };
    const A = [[105, 300], [105, 236], [258, 236]], B = [[300, 132], [300, 96], [392, 96], [392, 252], [428, 252]], Cc = [[492, 176], [492, 68], [572, 68]], R = [[572, 68], [866, 68]];
    const injX = [622, 694, 766, 838];
    const clog = ph === 0 ? 0 : ph === 1 ? eo(pt / 1.4) : 1; const pumpBad = ph >= 3; const shav = ph >= 3 && !P.noShav; const injBad = ph >= 4;   // P.noShav: the speaker didn't mention shavings
    // tank
    s += `<rect x="30" y="300" width="150" height="104" rx="14" fill="${C.body}" stroke="${C.cy}" stroke-width="5"/><rect x="36" y="350" width="138" height="48" rx="9" fill="${C.oil}" opacity=".55"/>`;
    s += T(105, 428, 'REZERVOR', { s: 16, c: C.dim, a: 'middle' });
    // pipes
    s += pipe(A, C.body2) + pipe(B, C.body2) + pipe(Cc, C.body2);
    // rail
    s += `<rect x="560" y="46" width="320" height="44" rx="22" fill="${C.body2}" stroke="${injBad ? C.red : C.cy}" stroke-width="5"/>`;
    s += T(720, 30, 'RAMPA COMUNĂ', { s: 16, c: injBad ? C.red : C.dim, a: 'middle' });
    injX.forEach((x, i) => { s += `<rect x="${x - 12}" y="90" width="24" height="88" rx="6" fill="${C.steelD}" stroke="${injBad ? C.red : C.cy}" stroke-width="3"/><path d="M ${x - 7} 178 L ${x + 7} 178 L ${x} 194 Z" fill="${C.steel}"/>`;
      if (injBad) s += xmark(x, 226, 13, C.red, 6);
      else { const cyc = (tl * 2.4 + i * .25) % 1; if (cyc < .4) { const k = cyc / .4; for (let j = 0; j < 3; j++) s += `<circle cx="${f(x + (j - 1) * 10 * k)}" cy="${f(198 + 26 * k)}" r="${f(3.6 * (1 - k * .4))}" fill="#A5E9FF" opacity=".85"/>`; } } });
    s += T(730, 268, 'INJECTOARE', { s: 16, c: injBad ? C.red : C.dim, a: 'middle' });
    // filter (vertical cartridge with pleats); dirt fills it from the bottom
    const fx0 = 248, fx1 = 352, fy0 = 132, fy1 = 340; const fcol = clog > .5 ? C.red : clog > 0 ? C.org : C.grn;
    s += `<rect x="${fx0}" y="${fy0}" width="${fx1 - fx0}" height="${fy1 - fy0}" rx="18" fill="${C.body}" stroke="${fcol}" stroke-width="6"/>`;
    const dirtH = (fy1 - fy0 - 16) * (.08 + .8 * clog); s += `<rect x="${fx0 + 8}" y="${f(fy1 - 8 - dirtH)}" width="${fx1 - fx0 - 16}" height="${f(dirtH)}" rx="10" fill="#4A3417" opacity="${f(.25 + .65 * clog)}"/>`;
    for (let i = 0; i < 9; i++) { const x = fx0 + 18 + i * 8.6; const pc = `rgb(${Math.round(lerp(236, 92, clog))},${Math.round(lerp(214, 66, clog))},${Math.round(lerp(160, 30, clog))})`;
      s += `<line x1="${f(x)}" y1="${fy0 + 26}" x2="${f(x)}" y2="${fy1 - 26}" stroke="${pc}" stroke-width="4"/>`; }
    s += T(300, 372, 'FILTRU DE', { s: 16, c: fcol === C.grn ? C.dim : fcol, a: 'middle' }) + T(300, 392, 'MOTORINĂ', { s: 16, c: fcol === C.grn ? C.dim : fcol, a: 'middle' });
    // high-pressure pump (piston going up and down)
    const px0 = 428, px1 = 556, py0 = 176, py1 = 330; const shake = pumpBad ? (rnd(Math.floor(tl * 20)) - .5) * 5 : 0;
    s += `<g transform="translate(${f(shake)} 0)"><rect x="${px0}" y="${py0}" width="${px1 - px0}" height="${py1 - py0}" rx="14" fill="${C.body}" stroke="${pumpBad ? C.red : ph >= 2 ? C.org : C.cy}" stroke-width="5"/>`;
    const pst = 236 + 26 * Math.sin(tl * 7); s += `<rect x="470" y="${f(pst)}" width="44" height="66" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/><rect x="484" y="${f(pst - 50)}" width="16" height="52" fill="${C.steelD}"/>`;
    if (pumpBad) for (let i = 0; i < 3; i++) s += spark(470 + rnd(i * 3 + Math.floor(tl * 8)) * 44, pst + rnd(i * 5 + Math.floor(tl * 8)) * 60, tl * 6 + i, C.yel, 6, 15);
    s += '</g>' + T(492, 356, 'POMPĂ DE', { s: 16, c: pumpBad ? C.red : C.dim, a: 'middle' }) + T(492, 376, 'ÎNALTĂ PRESIUNE', { s: 16, c: pumpBad ? C.red : C.dim, a: 'middle' });
    // flow: fuel droplets + dirt (+ metal shavings from the pump)
    const pA = pl(A), pB = pl(B), pC = pl(Cc), pR = pl(R); const sp = 1 - .55 * clog;
    for (let i = 0; i < 6; i++) { const k = (tl * .55 * sp + i / 6) % 1; const [x, y] = pA(k); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".8"/>`; }
    for (let i = 0; i < 7; i++) { const k = (tl * .5 * sp + i / 7) % 1; const [x, y] = pB(k); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".8"/>`; }
    for (let i = 0; i < 6; i++) { const k = (tl * .7 + i / 6) % 1; const [x, y] = k < .45 ? pC(k / .45) : pR((k - .45) / .55); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".8"/>`; }
    // dirt: stopped at the filter while it is good; passes it from step 2
    for (let i = 0; i < 5; i++) { const k = (tl * .45 + i / 5 + .1) % 1;
      if (ph < 2) { const [x, y] = pA(Math.min(k * 1.3, 1)); s += `<rect x="${f(x - 6)}" y="${f(y - 6)}" width="12" height="12" fill="#5A3D16" stroke="#000" stroke-opacity=".5" stroke-width="2" transform="rotate(${f(k * 360)} ${f(x)} ${f(y)})"/>`; }
      else { const [x, y] = k < .45 ? pA(k / .45) : pB((k - .45) / .55); s += `<rect x="${f(x - 6)}" y="${f(y - 6)}" width="12" height="12" fill="#7A4A12" stroke="${C.org}" stroke-width="2" transform="rotate(${f(k * 360)} ${f(x)} ${f(y)})"/>`; } }
    if (shav) for (let i = 0; i < 7; i++) { const k = (tl * .6 + i / 7) % 1; let x, y;
      if (!injBad) { [x, y] = k < .45 ? pC(k / .45) : pR((k - .45) / .55); }
      else { const j = i % 4; if (k < .55) { [x, y] = k < .25 ? pC(k / .25) : pR(((k - .25) / .3) * ((injX[j] - 572) / 294)); } else { x = injX[j]; y = lerp(68, 180, (k - .55) / .45); } }
      s += `<path d="M ${f(x)} ${f(y - 9)} L ${f(x + 7)} ${f(y + 6)} L ${f(x - 7)} ${f(y + 6)} Z" fill="#E8EEF4" stroke="${C.red}" stroke-width="2" transform="rotate(${f(k * 540)} ${f(x)} ${f(y)})"/>`; }
    // headline tag per step
    const H = [['FILTRUL REȚINE IMPURITĂȚILE', C.grn], ['FILTRU ÎMBÂCSIT, NESCHIMBAT LA TIMP', C.org], ['IMPURITĂȚILE TREC SPRE POMPĂ', C.red], ['POMPA SE UZEAZĂ: APARE PILITURA', C.red], ['PILITURĂ ÎN RAMPĂ ȘI INJECTOARE', C.red]][Math.min(ph, 4)];
    const HP = P.heads && P.heads[Math.min(ph, 4)];   // P.heads: {phase: 'TEXT'} – the headline from what the speaker says
    s += tag(250, 34, HP || H[0], H[1], 'middle', 18);
    return s;
  }

  // 19) rail pressure regulator: hard acceleration -> ECU asks for high pressure -> faulty regulator can't raise it fast enough -> error + Limp Mode
  function pressureLag(tl, ph, pt, P) {
    let s = ''; const ox = 110, oy = 382, W = 740, H = 290;
    s += `<line x1="${ox}" y1="${oy}" x2="${ox + W}" y2="${oy}" stroke="${C.dim}" stroke-width="3"/><line x1="${ox}" y1="${oy}" x2="${ox}" y2="${oy - H}" stroke="${C.dim}" stroke-width="3"/>`;
    s += T(ox + W, oy + 32, 'TIMP', { s: 17, c: C.dim, a: 'end' }); s += T(ox - 10, oy - H - 16, 'PRESIUNE ÎN RAMPĂ', { s: 17, c: C.dim });
    const xa = .22; const req = x => x < xa ? .3 : .9;
    const good = x => x < xa ? .3 : .3 + .58 * (1 - Math.exp(-(x - xa) / .05));
    const bad = x => x < xa ? .3 : .3 + .26 * (1 - Math.exp(-(x - xa) / .45));
    const curve = (fn, upto, col, w = 7, dash = '') => { let d = ''; for (let i = 0; i <= 120; i++) { const x = i / 120; if (x > upto) break; d += (i ? 'L' : 'M') + f(ox + x * W) + ' ' + f(oy - fn(x) * H); }
      return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`; };
    // pedal mark at the hard acceleration
    s += `<line x1="${f(ox + xa * W)}" y1="${oy}" x2="${f(ox + xa * W)}" y2="${oy - H}" stroke="${C.cyD}" stroke-width="3" stroke-dasharray="6 8"/>`;
    s += tag(ox + xa * W, oy - H + 14, 'ACCELERARE BRUSCĂ', C.cy, 'middle', 16);
    s += curve(req, ph === 0 ? eo(pt / .8) : 1, C.yel, 5, '14 10'); if (ph > 0 || pt > .6) s += T(ox + W - 6, oy - .9 * H - 24, 'PRESIUNE CERUTĂ DE CALCULATOR', { s: 16, c: C.yel, a: 'end' });
    s += curve(good, ph === 0 ? eo((pt - .3) / 1.0) : 1, ph >= 1 ? 'rgba(74,222,128,.45)' : C.grn); if (ph === 0 && pt > 1.0 || ph >= 1) s += T(ox + .36 * W, oy - .86 * H + 34, 'REGULATOR BUN', { s: 16, c: ph >= 1 ? 'rgba(74,222,128,.7)' : C.grn });
    if (ph >= 1) { s += curve(bad, ph === 1 ? eo(pt / 2.0) : 1, C.red, 8); if (ph > 1 || pt > 1.2) s += T(ox + W - 6, oy - bad(1) * H + 36, 'REGULATOR DEFECT', { s: 16, c: C.red, a: 'end' });
      if (ph > 1 || pt > 1.6) { const xg = ox + .62 * W; s += DBL(xg, oy - .9 * H + 8, xg, oy - bad(.62) * H - 8, C.red, 4); s += tag(xg - 150, oy - .62 * H, 'PREA LENT', C.red, 'middle', 18); } }
    if (ph >= 2) { const k = .55 + .45 * Math.sin(tl * 9); s += `<rect x="${ox + 8}" y="${oy - H - 2}" width="${W - 8}" height="${H}" fill="${C.red}" opacity="${f(.07 + .06 * k)}"/>`;
      s += tag(ox + W / 2 + 40, oy - H * .17, '⚠ PRESIUNE PREA MICĂ → EROARE · LIMP MODE', C.red, 'middle', 19); }
    return s;
  }

  // 20) winter + low tank: lots of humid air above the fuel -> condensation on the walls -> water at the bottom -> sucked into the injection system
  function tankCondens(tl, ph, pt, P) {
    let s = ''; const tx0 = 70, tx1 = 470, ty0 = 70, ty1 = 360;
    const lvl = ph === 0 ? .82 : ph === 1 ? lerp(.82, .16, eo(pt / 1.2)) : .16; const ly = ty1 - (ty1 - ty0) * lvl;
    // tank shell + fuel
    s += `<rect x="${tx0}" y="${ty0}" width="${tx1 - tx0}" height="${ty1 - ty0}" rx="26" fill="${C.body}" stroke="${ph >= 1 ? C.red : C.cy}" stroke-width="6"/>`;
    s += `<rect x="${tx0 + 6}" y="${f(ly)}" width="${tx1 - tx0 - 12}" height="${f(ty1 - ly - 6)}" rx="18" fill="${C.oil}" opacity=".55"/>`;
    s += T((tx0 + tx1) / 2, ty1 + 34, 'REZERVOR · SECȚIUNE', { s: 16, c: C.dim, a: 'middle' });
    // humid air above the fuel
    const air = (ly - ty0 - 12); const nAir = Math.round(4 + 14 * (air / (ty1 - ty0)));
    for (let i = 0; i < nAir; i++) { const x = tx0 + 30 + rnd(i) * (tx1 - tx0 - 60), y = ty0 + 16 + ((rnd(i + 9) * air + tl * 14 * (rnd(i + 3) + .4)) % Math.max(10, air)); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".35"/>`; }
    if (air > 70) s += T((tx0 + tx1) / 2, ty0 + 44, 'AER UMED', { s: 17, c: '#A5E9FF', a: 'middle', op: .9 });
    // condensation on the walls, dripping into the fuel; water layer at the bottom
    const wet = ph >= 2 ? eo(pt / 1.4) * (ph === 2 ? 1 : 1) : 0; const water = ph >= 2 ? (ph === 2 ? eo(pt / 2.5) : 1) : 0;
    if (wet > 0 || ph >= 3) { for (let i = 0; i < 10; i++) { const side = i % 2 ? tx1 - 14 : tx0 + 14; const k = (tl * .5 + rnd(i)) % 1; const y = lerp(ty0 + 20, ly, k);
        s += drop(side + (i % 2 ? -4 : 4), y, 7, '#A5E9FF', .9); } }
    if (water > 0) { const wh = 30 * water; s += `<rect x="${tx0 + 6}" y="${f(ty1 - 6 - wh)}" width="${tx1 - tx0 - 12}" height="${f(wh)}" rx="12" fill="#3FA9F5" opacity=".85"/>`;
      s += tag(tx0 + 120, ty1 - 6 - wh / 2, 'APĂ', '#62D8FF', 'middle', 17); }
    // pickup line -> filter -> pump -> injectors
    const lx = tx1, lyy = ty1 - 24; const path = [[tx1 - 70, ty1 - 18], [tx1 - 70, ty1 + 0], [560, ty1 + 0], [560, 200], [640, 200], [640, 120], [860, 120]];
    const d = path.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
    s += `<path d="${d}" fill="none" stroke="${C.cy}" stroke-width="20" stroke-linejoin="round" opacity=".9"/><path d="${d}" fill="none" stroke="${C.body2}" stroke-width="12" stroke-linejoin="round"/>`;
    const inj = ph >= 3; s += `<rect x="600" y="170" width="80" height="80" rx="12" fill="${C.body}" stroke="${inj ? C.red : C.cy}" stroke-width="4"/>` + T(640, 274, 'POMPĂ', { s: 15, c: inj ? C.red : C.dim, a: 'middle' });
    s += `<rect x="660" y="98" width="214" height="44" rx="22" fill="${C.body2}" stroke="${inj ? C.red : C.cy}" stroke-width="4"/>`;
    [700, 760, 820].forEach(x => { s += `<rect x="${x - 10}" y="142" width="20" height="60" rx="5" fill="${C.steelD}" stroke="${inj ? C.red : C.cy}" stroke-width="3"/>`; if (inj) s += xmark(x, 226, 11, C.red, 5); });
    s += T(767, 84, 'SISTEM DE INJECȚIE', { s: 15, c: inj ? C.red : C.dim, a: 'middle' });
    // flow
    const L = []; let tot = 0; for (let i = 1; i < path.length; i++) { const dd = Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]); L.push(dd); tot += dd; }
    const at = k => { let dd = k * tot; for (let i = 0; i < L.length; i++) { if (dd <= L[i] || i === L.length - 1) { const q = dd / L[i]; return [lerp(path[i][0], path[i + 1][0], q), lerp(path[i][1], path[i + 1][1], q)]; } dd -= L[i]; } };
    for (let i = 0; i < 8; i++) { const k = (tl * .4 + i / 8) % 1; const [x, y] = at(k); const isW = inj && i % 2 === 0;
      s += isW ? drop(x, y + 4, 7, '#3FA9F5', 1) : `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.oil}" opacity=".9"/>`; }
    const H = [['REZERVOR PLIN: PUȚIN AER, PUȚIN CONDENS', C.grn], ['NIVEL FOARTE JOS: MULT AER UMED', C.org], ['APARE CONDENS ÎN CANTITATE MARE', '#62D8FF'], ['APA AJUNGE ÎN SISTEMUL DE INJECȚIE', C.red]][Math.min(ph, 3)];
    s += tag(457, 30, H[0], H[1], 'middle', 18);
    return s;
  }

  // 21) live data on the diagnosis tool: sensor fault = physically impossible jumps; regulator fault = unstable (hunting) regulation
  function liveData(tl, ph, pt, P) {
    let s = ''; const x0 = 70, x1 = 880, y0 = 60, y1 = 330, span = 5;
    s += `<rect x="${x0 - 14}" y="${y0 - 14}" width="${x1 - x0 + 28}" height="${y1 - y0 + 28}" rx="14" fill="rgba(0,0,0,.35)" stroke="${C.cyD}" stroke-width="3"/>`;
    for (let i = 1; i < 6; i++) { const y = y0 + (y1 - y0) * i / 6; s += `<line x1="${x0}" y1="${f(y)}" x2="${x1}" y2="${f(y)}" stroke="rgba(98,216,255,.12)" stroke-width="2"/>`; }
    for (let i = 1; i < 10; i++) { const x = x0 + (x1 - x0) * i / 10; s += `<line x1="${f(x)}" y1="${y0}" x2="${f(x)}" y2="${y1}" stroke="rgba(98,216,255,.08)" stroke-width="2"/>`; }
    const req = u => .52 + .14 * Math.sin(u * .8) + .05 * Math.sin(u * 2.1);
    const realF = (u, p) => { if (p === 1) { const q = Math.floor(u * 2.6); return req(u) + (rnd(q + 11) > .45 ? (rnd(q + 3) - .5) * .7 : 0); }
      if (p === 2) return req(u) + .13 * Math.sin(u * 7.5) + .04 * Math.sin(u * 17); return req(u) + .012 * Math.sin(u * 9); };
    const Y = v => y1 - cl(v, .02, .98) * (y1 - y0);
    let dq = '', dr = ''; const N = 220; const spk = [];
    for (let i = 0; i <= N; i++) { const k = i / N; const x = x0 + k * (x1 - x0); const age = (1 - k) * span; const u = tl - age;
      const p = age < pt ? ph : (ph === 2 ? 0 : Math.max(0, ph - 1)); dq += (i ? 'L' : 'M') + f(x) + ' ' + f(Y(req(u)));
      const v = realF(u, p); dr += (i ? 'L' : 'M') + f(x) + ' ' + f(Y(v)); if (ph === 1 && p === 1 && Math.abs(v - req(u)) > .2 && i % 6 === 0) spk.push([x, Y(v)]); }
    s += `<path d="${dq}" fill="none" stroke="${C.yel}" stroke-width="4" stroke-dasharray="12 8"/>`;
    const rc = ph === 1 ? C.red : ph === 2 ? C.org : C.cy;
    s += `<path d="${dr}" fill="none" stroke="${rc}" stroke-width="6" stroke-linejoin="round"/>`;
    spk.slice(-4).forEach(([x, y]) => { s += `<circle cx="${f(x)}" cy="${f(y)}" r="16" fill="none" stroke="${C.red}" stroke-width="4"/>`; });
    s += `<circle cx="${x1}" cy="${f(Y(realF(tl, ph)))}" r="9" fill="#fff"/>`;
    // legend
    s += `<line x1="${x0 + 10}" y1="${y0 + 16}" x2="${x0 + 50}" y2="${y0 + 16}" stroke="${C.yel}" stroke-width="4" stroke-dasharray="10 6"/>` + T(x0 + 60, y0 + 22, 'PRESIUNE CERUTĂ', { s: 15, c: C.yel });
    s += `<line x1="${x0 + 290}" y1="${y0 + 16}" x2="${x0 + 330}" y2="${y0 + 16}" stroke="${rc}" stroke-width="6"/>` + T(x0 + 340, y0 + 22, 'PRESIUNE CITITĂ', { s: 15, c: rc });
    s += T(x1, y0 - 22, 'VALORI REALE · LIVE', { s: 15, c: C.dim, a: 'end' });
    const H = (P.heads || [['VALORI NORMALE', C.grn], ['SARE BRUSC: FIZIC IMPOSIBIL → SENZOR', C.red], ['REGLARE INSTABILĂ → REGULATOR', C.org]])[Math.min(ph, 2)];   // P.heads (01.01.2027): textele celor trei faze, după ce spune vorbitorul
    s += tag(457, 392, H[0], H[1], 'middle', 20);
    return s;
  }

  // 22) impurities / metal shavings in the injectors -> return flow too big -> rail pressure drops -> pressure error
  function injectorReturn(tl, ph, pt, P) {
    let s = ''; const injX = [220, 360, 500, 640], ry0 = 74, ry1 = 116, retY = 180;
    const dirt = ph >= 1 ? (ph === 1 ? eo(pt / 1.2) : 1) : 0; const big = ph >= 2 ? (ph === 2 ? eo(pt / 1.0) : 1) : 0;
    const press = lerp(.86, .34, big); const pcol = big > .5 ? C.red : C.grn;
    // rail + pressure gauge
    s += `<rect x="150" y="${ry0}" width="560" height="${ry1 - ry0}" rx="21" fill="${C.body2}" stroke="${big > .5 ? C.red : C.cy}" stroke-width="5"/>`;
    s += T(430, ry0 - 18, 'RAMPA COMUNĂ', { s: 16, c: big > .5 ? C.red : C.dim, a: 'middle' });
    const gx = 76, gy = 95, gr = 50; s += `<circle cx="${gx}" cy="${gy}" r="${gr}" fill="${C.body}" stroke="${pcol}" stroke-width="5"/>`;
    for (let i = 0; i <= 8; i++) { const a = rad(150 + i * 30); const [x1, y1] = P2(gx, gy, gr - 6, a), [x2, y2] = P2(gx, gy, gr - 16, a); s += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C.dim}" stroke-width="3"/>`; }
    const na = rad(150 + 240 * (press + (big > .5 ? .03 * Math.sin(tl * 13) : .008 * Math.sin(tl * 5)))); const [nx, ny] = P2(gx, gy, gr - 12, na);
    s += `<line x1="${gx}" y1="${gy}" x2="${f(nx)}" y2="${f(ny)}" stroke="${pcol}" stroke-width="6" stroke-linecap="round"/><circle cx="${gx}" cy="${gy}" r="7" fill="${pcol}"/>`;
    s += T(gx, gy + gr + 24, 'PRESIUNE', { s: 15, c: pcol, a: 'middle' }) + `<line x1="${gx + gr}" y1="${gy}" x2="150" y2="${gy}" stroke="${C.cy}" stroke-width="6"/>`;
    // metal shavings travelling along the rail into the injectors
    if (dirt > 0) for (let i = 0; i < 9; i++) { const k = (tl * .45 + i / 9) % 1; const x = 170 + k * 640; const y = ry0 + 12 + rnd(i * 7) * 18;
      s += `<rect x="${f(x)}" y="${f(y)}" width="9" height="5" rx="1.5" fill="${C.steel}" transform="rotate(${f(rnd(i) * 180)} ${f(x + 4)} ${f(y + 2)})" opacity="${f(dirt)}"/>`; }
    // return line (top side of the injectors -> back to the tank)
    s += `<path d="M ${injX[0] + 22} ${retY} L 880 ${retY}" fill="none" stroke="${big > .5 ? C.org : C.cyD}" stroke-width="12" stroke-linecap="round"/>`;
    s += T(884, retY - 18, big > .5 ? 'RETUR PREA MARE!' : 'RETUR', { s: 16, c: big > .5 ? C.org : C.dim, a: 'end' }) + T(884, retY + 32, '→ REZERVOR', { s: 14, c: C.dim, a: 'end' });
    injX.forEach((x, i) => {
      const bad = dirt > .5; const oc = big > .5 ? C.red : bad ? C.org : C.cy;
      s += `<rect x="${x - 16}" y="${ry1}" width="32" height="170" rx="8" fill="${C.steelD}" stroke="${oc}" stroke-width="3"/><rect x="${x - 9}" y="${ry1 + 172}" width="18" height="22" rx="4" fill="${C.steel}"/><path d="M ${x - 6} ${ry1 + 194} L ${x + 6} ${ry1 + 194} L ${x} ${ry1 + 208} Z" fill="${C.steel}"/>`;
      s += `<line x1="${x + 16}" y1="${retY}" x2="${x + 22}" y2="${retY}" stroke="${C.steelD}" stroke-width="10"/>`;
      if (bad) for (let j = 0; j < 4; j++) s += `<rect x="${f(x - 10 + rnd(i * 5 + j) * 16)}" y="${f(ry1 + 40 + rnd(i * 3 + j) * 110)}" width="7" height="4" rx="1" fill="${C.yel}" opacity=".85"/>`;
      // spray at the nozzle: weaker when the pressure drops
      const cyc = (tl * 2.4 + i * .25) % 1; if (cyc < .4) { const k = cyc / .4, sp = lerp(1, .45, big); for (let j = 0; j < 3; j++) s += `<circle cx="${f(x + (j - 1) * 12 * k * sp)}" cy="${f(ry1 + 214 + 34 * k * sp)}" r="${f(3.8 * (1 - k * .4))}" fill="#A5E9FF" opacity=".85"/>`; }
    });
    // return flow: a few drops when healthy, a stream when the injectors leak back
    const nR = Math.round(lerp(3, 14, big)), spR = lerp(.22, .9, big);
    for (let i = 0; i < nR; i++) { const k = (tl * spR + i / nR) % 1; const x = injX[0] + 26 + k * (880 - injX[0] - 40); s += `<circle cx="${f(x)}" cy="${retY}" r="${f(lerp(4, 6, big))}" fill="${big > .5 ? C.org : '#A5E9FF'}" opacity=".9"/>`; }
    const H = [['INJECTOARE BUNE · RETUR MIC', C.grn], ['IMPURITĂȚI / PILITURĂ ÎN INJECTOARE', C.org], ['PRESIUNEA SCADE ÎN RAMPĂ', C.red], ['⚠ EROARE: PRESIUNE ÎN RAMPA COMUNĂ', C.red]][Math.min(ph, 3)];
    if (ph >= 3) { const k = .55 + .45 * Math.sin(tl * 9); s += `<rect x="150" y="${ry0}" width="560" height="${ry1 - ry0}" rx="21" fill="${C.red}" opacity="${f(.15 + .15 * k)}"/>`; }
    s += tag(457, 404, H[0], H[1], 'middle', 19);
    return s;
  }

  // 23) low-pressure supply: in-tank pump -> fuel filter -> high-pressure pump -> rail; a clogged filter or a weak tank pump starves the HP pump -> low rail pressure (looks like a bad regulator)
  function supplyChain(tl, ph, pt, P) {
    let s = '';
    const pl = pts => { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
      return k => { let d = cl(k) * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const q = L[i] ? d / L[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)]; } d -= L[i]; } }; };
    const pipe = (pts, col, w = 14) => { const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
      return `<path d="${d}" fill="none" stroke="${C.cyD}" stroke-width="${w + 8}" stroke-linejoin="round" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`; };
    const clog = ph === 1 ? eo(pt / 1.2) : ph === 2 ? 1 : 0; const weak = ph === 3 ? eo(pt / 1.0) : ph >= 4 ? 1 : 0; const starve = Math.max(clog, weak);
    const flash = ph === 2 || ph >= 4;
    // tank with the electric low-pressure pump inside
    const tx0 = 26, tx1 = 214, ty0 = 200, ty1 = 334;
    s += `<rect x="${tx0}" y="${ty0}" width="${tx1 - tx0}" height="${ty1 - ty0}" rx="18" fill="${C.body}" stroke="${C.cy}" stroke-width="5"/><rect x="${tx0 + 6}" y="${ty0 + 50}" width="${tx1 - tx0 - 12}" height="${ty1 - ty0 - 56}" rx="12" fill="${C.oil}" opacity=".5"/>`;
    const pc = weak > .5 ? C.red : C.cy; const px = 120, py = 266;
    s += `<rect x="${px - 30}" y="${py - 44}" width="60" height="78" rx="10" fill="${C.body2}" stroke="${pc}" stroke-width="4"/>`;
    const rot = tl * lerp(9, 1.6, weak); for (let i = 0; i < 4; i++) { const a = rot + i * Math.PI / 2; const [x2, y2] = P2(px, py, 20, a); s += `<line x1="${px}" y1="${py}" x2="${f(x2)}" y2="${f(y2)}" stroke="${pc}" stroke-width="5" stroke-linecap="round"/>`; }
    s += `<circle cx="${px}" cy="${py}" r="6" fill="${pc}"/>`;
    s += T((tx0 + tx1) / 2, ty1 + 26, 'REZERVOR', { s: 15, c: C.dim, a: 'middle' }) + T((tx0 + tx1) / 2, ty1 + 46, 'POMPA DE JOASĂ', { s: 15, c: weak > .5 ? C.red : C.cy, a: 'middle' });
    // pipes: tank pump -> filter -> HP pump -> rail
    const A = [[120, 222], [120, 168], [270, 168]], B = [[330, 110], [330, 70], [432, 70], [432, 220], [462, 220]], Cc = [[526, 150], [526, 64], [620, 64]];
    s += pipe(A, C.body2) + pipe(B, C.body2) + pipe(Cc, C.body2);
    // fuel filter (pleated cartridge, darkens when clogged)
    const fx0 = 270, fx1 = 390, fy0 = 110, fy1 = 310; const fcol = clog > .5 ? C.red : clog > 0 ? C.org : C.grn;
    s += `<rect x="${fx0}" y="${fy0}" width="${fx1 - fx0}" height="${fy1 - fy0}" rx="18" fill="${C.body}" stroke="${fcol}" stroke-width="6"/>`;
    const dirtH = (fy1 - fy0 - 16) * (.06 + .86 * clog); s += `<rect x="${fx0 + 8}" y="${f(fy1 - 8 - dirtH)}" width="${fx1 - fx0 - 16}" height="${f(dirtH)}" rx="10" fill="#4A3417" opacity="${f(.2 + .7 * clog)}"/>`;
    for (let i = 0; i < 10; i++) { const x = fx0 + 18 + i * 9.4; const c2 = `rgb(${Math.round(lerp(236, 92, clog))},${Math.round(lerp(214, 66, clog))},${Math.round(lerp(160, 30, clog))})`; s += `<line x1="${f(x)}" y1="${fy0 + 24}" x2="${f(x)}" y2="${fy1 - 24}" stroke="${c2}" stroke-width="4"/>`; }
    s += T((fx0 + fx1) / 2, fy1 + 26, clog > .5 ? 'FILTRU ÎNFUNDAT' : 'FILTRU', { s: 15, c: clog > .5 ? C.red : C.dim, a: 'middle' }) + T((fx0 + fx1) / 2, fy1 + 46, 'COMBUSTIBIL', { s: 15, c: clog > .5 ? C.red : C.dim, a: 'middle' });
    // high-pressure pump
    const hx0 = 462, hx1 = 590, hy0 = 150, hy1 = 300; const hcol = starve > .5 ? C.org : C.cy;
    s += `<rect x="${hx0}" y="${hy0}" width="${hx1 - hx0}" height="${hy1 - hy0}" rx="14" fill="${C.body}" stroke="${hcol}" stroke-width="5"/>`;
    const pst = 206 + 24 * Math.sin(tl * 7); s += `<rect x="504" y="${f(pst)}" width="44" height="60" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/><rect x="518" y="${f(pst - 46)}" width="16" height="48" fill="${C.steelD}"/>`;
    s += T(526, hy1 + 26, 'POMPA DE', { s: 15, c: starve > .5 ? C.org : C.dim, a: 'middle' }) + T(526, hy1 + 46, 'ÎNALTĂ PRESIUNE', { s: 15, c: starve > .5 ? C.org : C.dim, a: 'middle' });
    if (starve > .5) s += tag(526, hy0 - 26, 'NU PRIMEȘTE DESTUL', C.org, 'middle', 15);
    // rail + gauge
    s += `<rect x="610" y="44" width="280" height="40" rx="20" fill="${C.body2}" stroke="${flash ? C.red : C.cy}" stroke-width="5"/>` + T(750, 30, 'RAMPA COMUNĂ', { s: 15, c: flash ? C.red : C.dim, a: 'middle' });
    const press = lerp(.84, .3, starve); const gcol = starve > .5 ? C.red : C.grn; const gx = 780, gy = 196, gr = 54;
    s += `<line x1="${gx}" y1="84" x2="${gx}" y2="${gy - gr}" stroke="${C.cy}" stroke-width="6"/><circle cx="${gx}" cy="${gy}" r="${gr}" fill="${C.body}" stroke="${gcol}" stroke-width="5"/>`;
    for (let i = 0; i <= 8; i++) { const a = rad(150 + i * 30); const [x1, y1] = P2(gx, gy, gr - 6, a), [x2, y2] = P2(gx, gy, gr - 16, a); s += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C.dim}" stroke-width="3"/>`; }
    const [nx, ny] = P2(gx, gy, gr - 12, rad(150 + 240 * (press + .01 * Math.sin(tl * 6)))); s += `<line x1="${gx}" y1="${gy}" x2="${f(nx)}" y2="${f(ny)}" stroke="${gcol}" stroke-width="6" stroke-linecap="round"/><circle cx="${gx}" cy="${gy}" r="7" fill="${gcol}"/>`;
    s += T(gx, gy + gr + 26, starve > .5 ? 'PRESIUNE PREA MICĂ' : 'PRESIUNE OK', { s: 15, c: gcol, a: 'middle' });
    // flow droplets (slower and sparser when the supply is starved)
    const pA = pl(A), pB = pl(B), pC = pl(Cc); const sA = lerp(1, .3, weak), sB = lerp(1, .25, starve);
    const dots = (fn, n, sp, off) => { let o = ''; const m = Math.max(2, Math.round(n * (.35 + .65 * sp))); for (let i = 0; i < m; i++) { const k = (tl * .55 * sp + i / m + off) % 1; const [x, y] = fn(k); o += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".85"/>`; } return o; };
    s += dots(pA, 5, sA, 0) + dots(pB, 7, sB, .2) + dots(pC, 5, sB, .4);
    if (flash) { const k = .55 + .45 * Math.sin(tl * 9); s += `<rect x="610" y="44" width="280" height="40" rx="20" fill="${C.red}" opacity="${f(.15 + .15 * k)}"/>`; }
    const H = [['ALIMENTARE NORMALĂ · PRESIUNE CORECTĂ', C.grn], ['FILTRUL ÎNFUNDAT BLOCHEAZĂ ALIMENTAREA', C.red], ['⚠ SIMPTOME CA LA UN REGULATOR DEFECT', C.red], ['POMPA DE JOASĂ PRESIUNE FUNCȚIONEAZĂ DEFECTUOS', C.red], ['⚠ ERORI CA LA REGULATORUL DE PE RAMPĂ', C.red]][Math.min(ph, 4)];
    s += tag(457, 412, H[0], H[1], 'middle', 18);
    return s;
  }

  // 24) how it works: rail pressure sensor -> injection ECU -> two regulators (flow regulator on the HP pump, pressure regulator on the rail)
  function controlLoop(tl, ph, pt, P) {
    let s = '';
    const pl = pts => { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
      return k => { let d = cl(k) * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const q = L[i] ? d / L[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)]; } d -= L[i]; } }; };
    const wire = (pts, col, on) => { const d = pts.map((q, i) => (i ? 'L' : 'M') + q[0] + ' ' + q[1]).join(' ');
      return `<path d="${d}" fill="none" stroke="${on ? col : 'rgba(234,246,255,.18)'}" stroke-width="${on ? 5 : 3}" stroke-dasharray="12 9" stroke-linecap="round"/>`; };
    const pulses = (pts, col, n, sp) => { const fn = pl(pts); let o = ''; for (let i = 0; i < n; i++) { const k = (tl * sp + i / n) % 1; const [x, y] = fn(k); o += `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${col}"/><circle cx="${f(x)}" cy="${f(y)}" r="14" fill="${col}" opacity=".25"/>`; } return o; };
    const glow = (x, y, r, col) => { const k = .5 + .5 * Math.sin(tl * 6); return `<circle cx="${x}" cy="${y}" r="${f(r + 6 * k)}" fill="none" stroke="${col}" stroke-width="4" opacity="${f(.5 + .4 * k)}"/>`; };
    // ECU
    s += `<rect x="330" y="24" width="260" height="96" rx="14" fill="${C.body}" stroke="${ph >= 1 ? C.cy : C.cyD}" stroke-width="5"/>`;
    for (let i = 0; i < 6; i++) s += `<line x1="${352 + i * 43}" y1="24" x2="${352 + i * 43}" y2="14" stroke="${C.steelD}" stroke-width="4"/>`;
    s += T(460, 64, 'CALCULATOR', { s: 18, c: C.w, a: 'middle' }) + T(460, 90, 'DE INJECȚIE', { s: 18, c: C.w, a: 'middle' });
    if (ph >= 1) s += T(460, 112, ph >= 2 ? 'COMANDĂ CORECT' : 'PRIMEȘTE PRESIUNEA', { s: 13, c: ph >= 2 ? C.grn : C.yel, a: 'middle' });
    // HP pump + flow regulator on top
    s += `<rect x="60" y="262" width="160" height="124" rx="14" fill="${C.body}" stroke="${C.cy}" stroke-width="5"/>` + T(140, 316, 'POMPA DE', { s: 13, c: C.dim, a: 'middle', ls: .5 }) + T(140, 338, 'ÎNALTĂ PRESIUNE', { s: 13, c: C.dim, a: 'middle', ls: .5 });
    const dOn = ph === 3; s += `<rect x="112" y="214" width="46" height="48" rx="8" fill="${C.body2}" stroke="${dOn ? C.grn : ph >= 2 ? C.cy : C.steelD}" stroke-width="5"/>`;
    s += T(170, 242, 'REGULATOR DE DEBIT', { s: 15, c: dOn ? C.grn : C.dim });
    if (dOn) s += glow(135, 238, 40, C.grn);
    // pump -> rail
    s += `<line x1="220" y1="330" x2="360" y2="330" stroke="${C.cyD}" stroke-width="20" stroke-linecap="round"/><line x1="220" y1="330" x2="360" y2="330" stroke="${C.body2}" stroke-width="12" stroke-linecap="round"/>`;
    // rail, pressure regulator (left end), sensor (right end)
    s += `<rect x="360" y="300" width="480" height="44" rx="22" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    for (let i = 0; i < 7; i++) { const k = (tl * .5 + i / 7) % 1; s += `<circle cx="${f(380 + k * 440)}" cy="322" r="5" fill="#A5E9FF" opacity=".85"/>`; }
    const pOn = ph === 4; s += `<rect x="382" y="252" width="46" height="48" rx="8" fill="${C.body2}" stroke="${pOn ? C.grn : ph >= 2 ? C.cy : C.steelD}" stroke-width="5"/>`;
    if (pOn) s += glow(405, 276, 40, C.grn);
    const sOn = ph <= 1; s += `<rect x="790" y="262" width="40" height="38" rx="6" fill="${C.body2}" stroke="${sOn ? C.yel : C.cy}" stroke-width="5"/><rect x="800" y="248" width="20" height="14" fill="${C.steelD}"/>`;
    if (ph === 0) s += glow(810, 280, 36, C.yel);
    s += T(405, 374, 'REGULATOR DE PRESIUNE', { s: 15, c: pOn ? C.grn : C.dim, a: 'middle' }) + T(615, 374, 'RAMPA COMUNĂ', { s: 15, c: C.dim, a: 'middle' }) + T(810, 374, 'SENZOR DE PRESIUNE', { s: 15, c: sOn ? C.yel : C.dim, a: 'middle' });
    // signal + commands
    const SIG = [[810, 248], [810, 72], [590, 72]], CMD1 = [[330, 72], [135, 72], [135, 214]], CMD2 = [[405, 120], [405, 252]];
    s += wire(SIG, C.yel, ph >= 1) + wire(CMD1, C.grn, ph >= 2) + wire(CMD2, C.grn, ph >= 2);
    if (ph >= 1) s += pulses(SIG, C.yel, 3, .6);
    if (ph >= 2) { s += pulses(CMD1, C.grn, ph === 3 ? 3 : 2, .55) + pulses(CMD2, C.grn, ph === 4 ? 3 : 1, .7); }
    const H = [['SENZORUL CITEȘTE PRESIUNEA DIN RAMPĂ', C.yel], ['INFORMAȚIA AJUNGE LA CALCULATOR', C.yel], ['CALCULATORUL COMANDĂ 2 COMPONENTE VITALE', C.grn], ['REGULATORUL DE DEBIT · POMPA DE ÎNALTĂ', C.grn], ['REGULATORUL DE PRESIUNE · RAMPA COMUNĂ', C.grn]][Math.min(ph, 4)];
    s += tag(457, 412, H[0], H[1], 'middle', 18);
    return s;
  }

  // 25) oscilloscope: how the sensor and the regulator talk to the injection ECU (CH1 sensor signal, CH2 PWM command)
  function scopeTrace(tl, ph, pt, P) {
    let s = ''; const x0 = 40, x1 = 700, y0 = 34, y1 = 350;
    s += `<rect x="${x0 - 20}" y="${y0 - 20}" width="${x1 - x0 + 220}" height="${y1 - y0 + 40}" rx="22" fill="${C.body}" stroke="${C.steelD}" stroke-width="5"/>`;
    s += `<rect x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}" rx="8" fill="#03101C" stroke="${C.cyD}" stroke-width="3"/>`;
    for (let i = 1; i < 10; i++) { const x = x0 + (x1 - x0) * i / 10; s += `<line x1="${f(x)}" y1="${y0}" x2="${f(x)}" y2="${y1}" stroke="rgba(98,216,255,${i === 5 ? .22 : .09})" stroke-width="2"/>`; }
    for (let i = 1; i < 8; i++) { const y = y0 + (y1 - y0) * i / 8; s += `<line x1="${x0}" y1="${f(y)}" x2="${x1}" y2="${f(y)}" stroke="rgba(98,216,255,${i === 4 ? .22 : .09})" stroke-width="2"/>`; }
    // knobs / channel buttons
    const kx = x1 + 100; [[92, C.yel], [182, C.cy], [272, C.steel]].forEach(([y, c], i) => { s += `<circle cx="${kx}" cy="${y}" r="30" fill="${C.body2}" stroke="${c}" stroke-width="5"/>`; const [ax, ay] = P2(kx, y, 22, tl * (i === 2 ? .4 : 0) - 1.2 + i); s += `<line x1="${kx}" y1="${y}" x2="${f(ax)}" y2="${f(ay)}" stroke="${c}" stroke-width="5" stroke-linecap="round"/>`; });
    s += T(kx, 138, 'CH1', { s: 14, c: C.yel, a: 'middle' }) + T(kx, 228, 'CH2', { s: 14, c: C.cy, a: 'middle' }) + T(kx, 318, 'TIMP', { s: 14, c: C.dim, a: 'middle' });
    // CH1: sensor signal (analog, follows the rail pressure), upper half
    const on1 = ph === 0 || ph >= 2, on2 = ph >= 1; const sc = tl * 1.6; let d1 = '', d2 = '';
    for (let i = 0; i <= 160; i++) { const k = i / 160, u = k * 6 + sc; const x = x0 + k * (x1 - x0);
      const v = .5 + .28 * Math.sin(u * .9) + .06 * Math.sin(u * 4.3); d1 += (i ? 'L' : 'M') + f(x) + ' ' + f(y0 + 20 + (1 - v) * 130); }
    // CH2: PWM command from the ECU to the regulator, lower half (duty follows CH1)
    let prev = null; for (let i = 0; i <= 320; i++) { const k = i / 320, u = k * 6 + sc; const x = x0 + k * (x1 - x0); const duty = .35 + .3 * (.5 + .5 * Math.sin(u * .9));
      const hi = ((u * 3) % 1) < duty; const y = hi ? y0 + 196 : y0 + 288; if (prev !== null && prev !== y) d2 += 'L' + f(x) + ' ' + f(prev); d2 += (i ? 'L' : 'M') + f(x) + ' ' + f(y); prev = y; }
    s += `<path d="${d1}" fill="none" stroke="${C.yel}" stroke-width="${on1 ? 5 : 3}" opacity="${on1 ? 1 : .35}" stroke-linejoin="round"/>`;
    s += `<path d="${d2}" fill="none" stroke="${C.cy}" stroke-width="${on2 ? 5 : 3}" opacity="${on2 ? 1 : .35}" stroke-linejoin="round"/>`;
    s += T(x0 + 12, y0 + 24, 'CH1 · SEMNAL SENZOR PRESIUNE', { s: 15, c: C.yel, op: on1 ? 1 : .5 }) + T(x0 + 12, y0 + 180, 'CH2 · COMANDĂ CALCULATOR → REGULATOR', { s: 15, c: C.cy, op: on2 ? 1 : .5 });
    const H = [['OSCILOSCOP · SEMNALUL SENZORULUI', C.yel], ['COMANDA CALCULATORULUI CĂTRE REGULATOR', C.cy], ['CUM COMUNICĂ CU CALCULATORUL DE INJECȚIE', C.grn]][Math.min(ph, 2)];
    s += tag(457, 412, H[0], H[1], 'middle', 18);
    return s;
  }

  function wearCurve(tl, ph, pt, P) {
    let s = ''; const x0 = 96, x1 = 860, y0 = 30, y1 = 330;
    const X = k => x0 + k * (x1 - x0), Y = v => y1 - cl(v, 0, 1) * (y1 - y0);
    const w = k => .05 + 1.1 * Math.pow(k, 1.7);
    // zones: normal / high wear / failure
    [[0, .45, C.grn, 'NORMAL'], [.45, .75, C.yel, 'UZURĂ RIDICATĂ'], [.75, 1, C.red, 'DEFECȚIUNE']].forEach(([a, b, c, l]) => {
      s += `<rect x="${x0}" y="${f(Y(b))}" width="${x1 - x0}" height="${f(Y(a) - Y(b))}" fill="${c}" opacity=".09"/>`;
      s += T(x0 + 14, Y(b) + 22, l, { s: 13, c, a: 'start', op: .85 }); });
    s += `<line x1="${x0}" y1="${y1}" x2="${x1 + 14}" y2="${y1}" stroke="${C.steel}" stroke-width="4"/><line x1="${x0}" y1="${y1}" x2="${x0}" y2="${y0 - 10}" stroke="${C.steel}" stroke-width="4"/>`;
    s += T(x0 - 18, (y0 + y1) / 2, 'UZURĂ', { s: 16, c: C.dim, a: 'middle' }).replace('<text ', `<text transform="rotate(-90 ${x0 - 18} ${(y0 + y1) / 2})" `);
    s += T(x1, y1 + 30, 'TIMP · KILOMETRI →', { s: 15, c: C.dim, a: 'end' });
    // periodic check-ups
    const ks = [.2, .4, .6];
    const kc = ph === 0 ? Math.min(.6, .04 + pt * .16) : .6;
    ks.forEach((k, i) => { const on = kc >= k - .001; const warn = i === 2 && ph >= 1; const col = warn ? C.yel : on ? C.grn : C.steelD;
      s += `<line x1="${f(X(k))}" y1="${y0 + 18}" x2="${f(X(k))}" y2="${y1}" stroke="${col}" stroke-width="3" stroke-dasharray="8 8" opacity="${on ? .9 : .5}"/>`;
      s += T(X(k), y1 + 30, 'DIAGNOZĂ ' + (i + 1), { s: 14, c: col, a: 'middle' });
      if (on && !warn) s += check(X(k), y0 + 6, 11, C.grn, 5); });
    // wear curve up to the current point
    let d = ''; const N = 90; for (let i = 0; i <= N; i++) { const k = kc * i / N; d += (i ? 'L' : 'M') + f(X(k)) + ' ' + f(Y(w(k))); }
    s += `<path d="${d}" fill="none" stroke="${ph >= 1 ? C.yel : C.cy}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`;
    const px = X(kc), py = Y(w(kc));
    if (ph >= 1) { const pr = (pt * 1.4) % 1; s += `<circle cx="${f(px)}" cy="${f(py)}" r="${f(14 + pr * 34)}" fill="none" stroke="${C.yel}" stroke-width="4" opacity="${f(ph === 1 ? 1 - pr : .3 * (1 - pr))}"/>`; }
    s += `<circle cx="${f(px)}" cy="${f(py)}" r="11" fill="${ph >= 1 ? C.yel : C.cy}" stroke="#071425" stroke-width="3"/>`;
    if (ph === 1) s += tag(px - 16, py - 44, 'UZURĂ RIDICATĂ!', C.yel, 'end', 17);
    // without intervention the wear keeps rising (ghost, then the failure)
    if (ph >= 2) { const kg = ph === 2 ? Math.min(.74, .6 + pt * .05) : Math.min(.88, .74 + pt * .14); let g = '';
      for (let i = 0; i <= 40; i++) { const k = .6 + (kg - .6) * i / 40; g += (i ? 'L' : 'M') + f(X(k)) + ' ' + f(Y(w(k))); }
      s += `<path d="${g}" fill="none" stroke="${C.red}" stroke-width="${ph === 3 ? 7 : 4}" stroke-dasharray="${ph === 3 ? 'none' : '12 9'}" opacity="${ph === 3 ? 1 : .55}" stroke-linecap="round"/>`;
      if (ph === 3 && kg >= .86) { const bx = X(kg), by = Y(w(kg)); const pu = 1 + .12 * Math.sin(pt * 12); let st = '';
        for (let i = 0; i < 16; i++) { const r = (i % 2 ? 16 : 36) * pu, [sx, sy] = P2(bx, by, r, rad(i * 22.5 - 90)); st += (i ? 'L' : 'M') + f(sx) + ' ' + f(sy); }
        s += `<path d="${st}Z" fill="${C.red}" stroke="${C.yel}" stroke-width="4"/>` + tag(bx - 46, by + 10, 'CATASTROFĂ', C.red, 'end', 19); }
      // intervention in time: wear drops back and stays low
      const kr = ph === 2 ? Math.min(1, .6 + pt * .16) : 1; let r = `M ${f(X(.6))} ${f(Y(w(.6)))}`;
      for (let i = 1; i <= 40; i++) { const k = .6 + (kr - .6) * i / 40; const v = k < .63 ? lerp(w(.6), .1, (k - .6) / .03) : .1 + .08 * Math.pow((k - .63) / .37, 1.4); r += ' L' + f(X(k)) + ' ' + f(Y(v)); }
      s += `<path d="${r}" fill="none" stroke="${C.grn}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>`;
      s += tag(X(.8), Y(.1) - 34, 'INTERVENIM LA TIMP', C.grn, 'middle', 17); }
    const H = [['DIAGNOZĂ PERIODICĂ · PARAMETRII REALI', C.cy], ['DETERMINĂM UZURA SISTEMULUI DE INJECȚIE', C.yel], ['INTERVENIM LA TIMP · PREVENIM DEFECȚIUNEA', C.grn], ['⚠ ÎN LOC SĂ TRATĂM O CATASTROFĂ', C.red]][Math.min(ph, 3)];
    s += tag(457, 412, H[0], H[1], 'middle', 18);
    return s;
  }

  // ---------- DPF (wall-flow) in section: flow, loading, regeneration, ash, clogging, cleaned ----------
  // phase = step[3] name ('flow' | 'load' | 'regen' | 'ash' | 'clog' | 'clean') or index into P.modes
  function dpfFlow(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['flow', 'load', 'regen', 'ash'])[ph] || 'flow';
    const X0 = 176, X1 = 738, Y0 = 104, Y1 = 326, N = 6, CH = (Y1 - Y0 - 12) / N, PL = 26; let s = '';
    let soot = .3, ash = .12, glow = 0, block = 0;
    if (mode === 'flow') soot = .22 + .12 * eo(pt / 3);
    if (mode === 'load') soot = lerp(.3, .92, eo(pt / 2.6));
    const BURN = P.burn || 2.4; // seconds the soot takes to burn off in the regen step
    if (mode === 'regen') { soot = lerp(.92, .04, eio(pt / BURN)); ash = lerp(.12, .3, eo(pt / BURN)); glow = cl(pt / .5) * (pt < BURN ? 1 : cl(1 - (pt - BURN) / .8)); }
    if (mode === 'ash') { soot = .04; ash = .32 + .04 * Math.sin(tl * 4); }
    if (mode === 'clog') { soot = 1; ash = .62; block = 1; }
    if (mode === 'clean') { soot = 0; ash = 0; }
    // inlet / outlet pipes + cones
    s += `<path d="M 26 194 L 120 194 L ${X0} ${Y0 + 10} L ${X0} ${Y1 - 10} L 120 236 L 26 236" fill="${C.body}" stroke="${C.cy}" stroke-width="5" stroke-linejoin="round"/>`;
    s += `<path d="M 888 194 L 794 194 L ${X1} ${Y0 + 10} L ${X1} ${Y1 - 10} L 794 236 L 888 236" fill="${C.body}" stroke="${C.cy}" stroke-width="5" stroke-linejoin="round"/>`;
    s += `<rect x="${X0}" y="${Y0}" width="${X1 - X0}" height="${Y1 - Y0}" rx="16" fill="${C.body2}" stroke="${C.cy}" stroke-width="6"/>`;
    if (glow > 0) s += `<rect x="${X0 + 4}" y="${Y0 + 4}" width="${X1 - X0 - 8}" height="${Y1 - Y0 - 8}" rx="13" fill="${C.org}" opacity="${f(.28 * glow * (.85 + .15 * Math.sin(tl * 9)))}"/>`;
    for (let i = 0; i < N; i++) {
      const y0 = Y0 + 6 + i * CH, y1 = y0 + CH, inlet = i % 2 === 0;
      // plugs: inlet channels closed at the outlet end, outlet channels closed at the inlet end
      s += inlet ? `<rect x="${X1 - PL}" y="${f(y0 + 1)}" width="${PL - 4}" height="${f(CH - 2)}" fill="${C.steelD}"/>` : `<rect x="${X0 + 4}" y="${f(y0 + 1)}" width="${PL - 4}" height="${f(CH - 2)}" fill="${C.steelD}"/>`;
      if (inlet) {
        const th = soot * (CH / 2 - 3); // soot cake on both walls of the inlet channel
        if (th > .5) { const sc = block ? '#050505' : '#151515';
          s += `<rect x="${X0 + 6}" y="${f(y0 + 1)}" width="${X1 - X0 - PL - 8}" height="${f(th)}" fill="${sc}"/><rect x="${X0 + 6}" y="${f(y1 - 1 - th)}" width="${X1 - X0 - PL - 8}" height="${f(th)}" fill="${sc}"/>`;
          if (glow > .05) for (let k = 0; k < 7; k++) { const xx = X0 + 40 + k * 72 + 20 * Math.sin(tl * 3 + k + i); const fl = .5 + .5 * Math.sin(tl * 13 + k * 2 + i);
            s += `<circle cx="${f(xx)}" cy="${f(y0 + th * .6)}" r="${f(3 + 3 * fl)}" fill="${C.yel}" opacity="${f(glow * .9)}"/><circle cx="${f(xx + 30)}" cy="${f(y1 - th * .6)}" r="${f(3 + 3 * (1 - fl))}" fill="${C.org}" opacity="${f(glow * .9)}"/>`; } }
        const aw = ash * 150; if (aw > 1) s += `<rect x="${f(X1 - PL - aw)}" y="${f(y0 + 2)}" width="${f(aw)}" height="${f(CH - 4)}" rx="4" fill="#8E949C" opacity=".95"/>`;
      }
    }
    for (let i = 1; i < N; i++) { const y = Y0 + 6 + i * CH; s += `<line x1="${X0 + 4}" y1="${f(y)}" x2="${X1 - 4}" y2="${f(y)}" stroke="${C.cyD}" stroke-width="4" stroke-dasharray="12 7"/>`; }
    // moving gas (cyan) and soot (black) particles
    const speed = block ? .18 : .55;
    for (let j = 0; j < 18; j++) {
      const i = (j % 3) * 2; const y0 = Y0 + 6 + i * CH; const k = ((tl * speed + rnd(j) ) % 1); const isSoot = j % 3 === 1 && mode !== 'clean';
      let x, y;
      if (k < .18) { x = lerp(30, X0 + 8, k / .18); y = lerp(215, y0 + CH / 2, k / .18); }
      else if (k < .62) { x = lerp(X0 + 8, X0 + 70 + rnd(j + 7) * (X1 - X0 - 180), (k - .18) / .44); y = y0 + CH / 2; }
      else if (isSoot) { x = X0 + 70 + rnd(j + 7) * (X1 - X0 - 180); y = y0 + CH / 2 + (rnd(j + 3) > .5 ? -1 : 1) * (CH / 2 - 4 - soot * (CH / 2 - 6)); }
      else if (block) { x = X0 + 70 + rnd(j + 7) * (X1 - X0 - 180) + 4 * Math.sin(tl * 9 + j); y = y0 + CH / 2; }
      else { const xs = X0 + 70 + rnd(j + 7) * (X1 - X0 - 180); const yo = y0 + CH / 2 + CH * (rnd(j + 3) > .5 ? 1 : -1) * (i === 0 ? 1 : (i === N - 2 ? -1 : 1));
        if (k < .74) { x = xs; y = lerp(y0 + CH / 2, yo, (k - .62) / .12); } else { x = lerp(xs, 900, (k - .74) / .26); y = x > X1 ? lerp(yo, 215, cl((x - X1) / 60)) : yo; } }
      s += isSoot ? `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="#111" stroke="#bbb" stroke-width="1.5"/>` : `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.cy}" opacity=".85"/>`;
    }
    // labels
    s += tag(10, 160, mode === 'clean' ? 'GAZE' : 'GAZE + FUNINGINE', mode === 'clean' ? C.cy : C.dim, 'start', 15);
    s += tag(904, 160, block ? 'BLOCAT' : 'GAZE CURATE', block ? C.red : C.grn, 'end', 15);
    const L = Object.assign({ flow: ['FILTREAZĂ PARTICULELE', C.cy], load: ['SE ÎNCARCĂ CU FUNINGINE', C.red], regen: ['REGENERARE: FUNINGINEA ARDE', C.yel], ash: ['RĂMÂNE CENUȘA', '#C9CED4'],
      clog: ['DPF ÎNFUNDAT', C.red], clean: ['CURĂȚAT', C.grn] }, P.labels || {})[mode];
    s += tag(457, 372, L[0], L[1], 'middle', 22);
    if (mode === 'clog') { s += xmark(457, 215, 34, C.red, 10); s += tag(457, 62, 'CONTRAPRESIUNE MARE', C.red, 'middle', 17); }
    if (mode === 'clean') s += check(457, 215, 34, C.grn, 10);
    s += T(457, 420, P.cap || 'FILTRU DE PARTICULE · SECȚIUNE', { s: 15, c: C.dim, a: 'middle' });
    return s;
  }

  // ---------- DPF: the three regeneration types (passive / active / forced) ----------
  // ph = 0 pasivă, 1 activă, 2 forțată (index of the highlighted panel); P.all = true shows all three lit
  function regenModes(tl, ph, pt, P) {
    let s = ''; const cols = [[152, 'PASIVĂ', 'racing_car', ['MERS LUNG, TURAȚIE', 'ARDE SINGURĂ'], C.grn], [457, 'ACTIVĂ', 'brain', ['CALCULATORUL VEDE', 'DPF ÎNCĂRCAT'], C.yel], [762, 'FORȚATĂ', 'wrench', ['ÎN SERVICE,', 'CU TESTERUL'], C.org]];
    cols.forEach(([x, lab, em, lines, col], i) => {
      const on = P.all || i === ph, seen = i <= ph || P.all, k = i === ph ? eo(pt / .45) : 1;
      if (!seen) { s += `<rect x="${x - 136}" y="58" width="272" height="300" rx="20" fill="${C.body}" stroke="${C.cyD}" stroke-width="3" stroke-dasharray="10 8" opacity=".55"/>` + T(x, 220, '?', { s: 64, a: 'middle', c: C.dim }); return; }
      const op = on ? 1 : .45; const sc = i === ph ? lerp(.82, 1, k) : 1;
      s += `<g transform="translate(${x} 208) scale(${f(sc)}) translate(${-x} -208)" opacity="${op}">`;
      s += `<rect x="${x - 136}" y="58" width="272" height="300" rx="20" fill="${C.body}" stroke="${on ? col : C.cyD}" stroke-width="${on ? 6 : 3}"/>`;
      s += T(x, 104, lab, { s: 30, a: 'middle', c: col, ls: 3 });
      s += emoji(x, 176, 84, em);
      // little DPF bar: soot level falls as it burns
      const lvl = i === 0 ? .55 - .25 * cl(pt / 2) : i === 1 ? .9 - .6 * cl(pt / 2.2) : 1 - .85 * cl(pt / 2.4);
      s += `<rect x="${x - 96}" y="236" width="192" height="26" rx="8" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/><rect x="${x - 93}" y="239" width="${f(186 * (i === ph || P.all ? lvl : .3))}" height="20" rx="6" fill="#151515"/>`;
      if (i === ph) s += glowC(x - 93 + 186 * lvl, 249, 14 + 4 * Math.sin(tl * 9), C.org, .55);
      s += T(x, 300, lines[0], { s: 17, a: 'middle', c: C.w, ls: 1 }) + T(x, 326, lines[1], { s: 17, a: 'middle', c: C.w, ls: 1 });
      s += '</g>';
    });
    s += T(457, 404, P.cap || 'REGENERAREA FILTRULUI DE PARTICULE · 3 TIPURI', { s: 15, c: C.dim, a: 'middle' });
    return s;
  }

  // ---------- post-injection: fuel injected late (exhaust stroke) burns in the DPF and heats it for regeneration ----------
  // phase = 'main' | 'post' | 'weak' (worn injector: too little post-injection, DPF stays cold) or index into P.modes
  function postInject(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['main', 'post', 'weak'])[ph] || 'main';
    let s = ''; const cx = 230, cyl = [150, 70, 310, 330];
    // piston position: main = near TDC, post/weak = moving down then up (exhaust stroke)
    const cyc = (tl * .7) % 1; const py = mode === 'main' ? 150 + 20 * Math.sin(tl * 3) : 150 + 120 * Math.sin(cyc * Math.PI);
    s += `<rect x="${cyl[0]}" y="${cyl[1]}" width="${cyl[2] - cyl[0]}" height="${cyl[3] - cyl[1]}" fill="${C.body2}" stroke="${C.cy}" stroke-width="6" rx="6"/>`;
    s += `<rect x="${cyl[0] + 8}" y="${f(py)}" width="${cyl[2] - cyl[0] - 16}" height="70" rx="6" fill="${C.steelD}" stroke="${C.steel}" stroke-width="3"/>`;
    s += `<line x1="${cx}" y1="${f(py + 70)}" x2="${cx}" y2="400" stroke="${C.steel}" stroke-width="12"/>`;
    // injector on top
    s += `<rect x="${cx - 14}" y="18" width="28" height="64" rx="6" fill="${C.steel}"/>` + T(cx, 14, 'INJECTOR', { s: 15, a: 'middle', c: C.dim });
    // exhaust valve + pipe to the DPF
    s += `<path d="M ${cyl[2]} 92 L 520 92 L 520 128 L ${cyl[2]} 128" fill="${C.body}" stroke="${C.cy}" stroke-width="5"/>`;
    const hot = mode === 'post' ? cl(pt / 1.6) : 0, cold = mode === 'weak';
    const sprayAmt = mode === 'main' ? 1 : mode === 'post' ? .75 : .22;
    const sprayOn = mode === 'main' ? (Math.sin(tl * 6) > -.2) : (cyc > .05 && cyc < .4);
    if (sprayOn) for (let i = -2; i <= 2; i++) { const a = rad(90 + i * 14); const L = 30 + 60 * sprayAmt; s += `<line x1="${cx}" y1="84" x2="${f(cx + Math.cos(a) * L)}" y2="${f(84 + Math.sin(a) * L)}" stroke="${C.oil}" stroke-width="${f(3 + 4 * sprayAmt)}" stroke-linecap="round" opacity=".9"/>`; }
    if (mode === 'main') { const fl = .6 + .4 * Math.sin(tl * 11); s += glowC(cx, 120, 46 * fl, C.org, .45) + glowC(cx, 120, 24 * fl, C.yel, .6); s += tag(457, 372, 'INJECȚIA PRINCIPALĂ: ARDE ÎN CILINDRU', C.cy, 'middle', 16); }
    // fuel vapour travelling to the DPF
    if (mode !== 'main') for (let i = 0; i < 8; i++) { const k = ((tl * .5 + i / 8) % 1); const x = lerp(cyl[2], 600, k); s += `<circle cx="${f(x)}" cy="${f(110 + 6 * Math.sin(k * 9 + i))}" r="${f(mode === 'weak' ? 4 : 7)}" fill="${C.oil}" opacity="${f((mode === 'weak' ? .45 : .9) * (1 - k * .3))}"/>`; }
    // DPF block at right
    const X0 = 600, X1 = 880, Y0 = 70, Y1 = 330;
    s += `<rect x="${X0}" y="${Y0}" width="${X1 - X0}" height="${Y1 - Y0}" rx="16" fill="${C.body2}" stroke="${C.cy}" stroke-width="6"/>`;
    s += `<path d="M 520 92 L ${X0} ${Y0 + 30} M 520 128 L ${X0} ${Y0 + 70}" stroke="${C.cy}" stroke-width="5"/>`;
    const soot = mode === 'post' ? lerp(.9, .15, eio(cl(pt / 3))) : mode === 'weak' ? .9 - .1 * cl(pt / 3) : .6;
    for (let i = 0; i < 6; i++) { const y = Y0 + 16 + i * 40; s += `<rect x="${X0 + 14}" y="${y}" width="${f((X1 - X0 - 28) * soot)}" height="22" rx="5" fill="#151515"/>`; }
    if (hot > 0) s += `<rect x="${X0 + 4}" y="${Y0 + 4}" width="${X1 - X0 - 8}" height="${Y1 - Y0 - 8}" rx="13" fill="${C.org}" opacity="${f(.32 * hot * (.85 + .15 * Math.sin(tl * 9)))}"/>`;
    if (hot > .3) for (let k = 0; k < 6; k++) s += glowC(X0 + 40 + k * 40 + 10 * Math.sin(tl * 4 + k), Y0 + 40 + (k % 3) * 80, 6 + 3 * Math.sin(tl * 12 + k), C.yel, .8 * hot);
    s += T((X0 + X1) / 2, Y0 - 14, 'DPF', { s: 22, a: 'middle', c: C.cy });
    if (mode === 'post') { s += tag(712, 372, 'DPF ÎNCINS: FUNINGINEA ARDE', C.yel, 'middle', 15); s += tag(250, 372, 'POST-INJECȚIE PE EVACUARE', C.oil, 'middle', 15); }
    if (mode === 'weak') { s += tag(712, 372, 'REGENERARE INCOMPLETĂ', C.red, 'middle', 15); s += tag(250, 372, 'INJECTOR UZAT: PREA PUȚIN', C.red, 'middle', 15); s += xmark(840, 40, 18, C.red, 7); }
    s += T(457, 420, P.cap || 'POST-INJECȚIA · CUM SE ÎNCĂLZEȘTE DPF-UL', { s: 15, c: C.dim, a: 'middle' });
    return s;
  }

  // ---------- EGR loop: part of the exhaust gas goes back to the intake through the EGR valve ----------
  // phase = 'ok' | 'dirty' (deposits, valve stuck open: too much gas back -> incomplete burn -> more soot to the DPF) or index into P.modes
  function egrLoop(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'dirty'])[ph] || 'ok';
    const bad = mode === 'dirty'; let s = '';
    // engine block in the middle
    s += `<rect x="330" y="150" width="254" height="200" rx="18" fill="${C.body2}" stroke="${C.cy}" stroke-width="6"/>` + T(457, 262, 'MOTOR', { s: 26, a: 'middle', c: C.w });
    const fl = .6 + .4 * Math.sin(tl * 10); s += glowC(457, 300, 22 * fl, bad ? C.smoke : C.org, bad ? .5 : .5);
    // intake (left) and exhaust (right) pipes
    s += `<path d="M 30 250 L 330 250" stroke="${C.cy}" stroke-width="30" stroke-linecap="round" opacity=".35"/>` + T(40, 226, 'AER PROASPĂT', { s: 15, c: C.cy });
    s += `<path d="M 584 250 L 890 250" stroke="${C.smoke}" stroke-width="30" stroke-linecap="round" opacity=".35"/>` + T(880, 226, 'SPRE DPF', { s: 15, c: bad ? C.red : C.smoke, a: 'end' });
    // EGR loop on top: exhaust -> valve -> intake
    s += `<path d="M 700 250 L 700 70 L 214 70 L 214 250" fill="none" stroke="${C.smoke}" stroke-width="22" stroke-linejoin="round" opacity=".35"/>`;
    const vx = 457, vy = 70; const open = bad ? 1 : .35 + .3 * Math.sin(tl * 1.4);
    s += `<circle cx="${vx}" cy="${vy}" r="40" fill="${C.body}" stroke="${bad ? C.red : C.cy}" stroke-width="6"/>`;
    s += `<line x1="${f(vx - 30 * Math.cos(open * 1.4))}" y1="${f(vy - 30 * Math.sin(open * 1.4))}" x2="${f(vx + 30 * Math.cos(open * 1.4))}" y2="${f(vy + 30 * Math.sin(open * 1.4))}" stroke="${C.w}" stroke-width="8" stroke-linecap="round"/>`;
    if (bad) for (let i = 0; i < 9; i++) { const a = rad(i * 40 + 10); s += `<circle cx="${f(vx + Math.cos(a) * 30)}" cy="${f(vy + Math.sin(a) * 30)}" r="7" fill="#111"/>`; }
    s += T(vx, 140, bad ? 'EGR ÎNCĂRCAT · NU MAI ÎNCHIDE' : 'SUPAPA EGR', { s: 16, a: 'middle', c: bad ? C.red : C.cy });
    // particles: fresh air (cyan), recirculated gas (grey), soot (black)
    const nR = bad ? 12 : 5;
    for (let i = 0; i < nR; i++) { const k = ((tl * .45 + i / nR) % 1); let x, y;
      if (k < .2) { x = 700; y = lerp(250, 70, k / .2); } else if (k < .8) { x = lerp(700, 214, (k - .2) / .6); y = 70; } else { x = 214; y = lerp(70, 250, (k - .8) / .2); }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${C.smoke}" opacity=".9"/>`; }
    const nA = bad ? 3 : 7;
    for (let i = 0; i < nA; i++) { const k = ((tl * .6 + i / nA) % 1); s += `<circle cx="${f(lerp(30, 330, k))}" cy="${f(250 + 6 * Math.sin(i))}" r="7" fill="${C.cy}"/>`; }
    const nS = bad ? 10 : 3;
    for (let i = 0; i < nS; i++) { const k = ((tl * .6 + i / nS) % 1); s += `<circle cx="${f(lerp(584, 890, k))}" cy="${f(250 + 8 * Math.sin(i * 2))}" r="${bad ? 8 : 6}" fill="#111" stroke="#bbb" stroke-width="1.5"/>`; }
    if (bad) { s += tag(457, 392, 'ARDERE INCOMPLETĂ → MAI MULTĂ FUNINGINE ÎN DPF', C.red, 'middle', 17); }
    else s += tag(457, 392, 'RECIRCULĂ DOAR O PARTE DIN GAZE', C.grn, 'middle', 17);
    return s;
  }
  // turbo oil consumption caused by the ENGINE (blow-by): ring seals, pressure balance, crankcase pressure up the oil return
  // phases: 0 seals, 1 seals leak-by, 2 pressure principle, 3 intake +, 4 exhaust +, 5 interior pressure up, 6 engine blow-by, 7 good turbo leaks oil
  function turboBlowby(tl, ph, pt, P) {
    let s = ''; const yc = 215; const pulse = .5 + .5 * Math.sin(tl * 7);
    if (ph <= 5) {
      const sealCol = ph === 1 ? C.yel : ph === 5 ? C.red : C.grn;
      s += turboCore(0, 0, 0, { spin: tl * 2.4, oilFeed: true });
      s += `<rect x="350" y="${yc - 20}" width="8" height="40" fill="${sealCol}"/><rect x="556" y="${yc - 20}" width="8" height="40" fill="${sealCol}"/>`;
      if (ph === 5) s += `<rect x="352" y="146" width="210" height="138" rx="18" fill="${C.red}" opacity="${f(.12 + .16 * pulse)}"/>`;
      for (let i = 0; i < 6; i++) { const k = ((tl * .7 + i / 6) % 1); s += drop(lerp(436, 478, rnd(i)), lerp(112, 300, k), 6, C.oil, .9 - .4 * k); }
      s += T(457, 92, 'ULEI', { s: 17, c: C.oil, a: 'middle' });
      if (ph <= 1) {
        s += tag(250, 52, 'SEGMENT', sealCol, 'middle', 19) + ARW(268, 70, 346, 196, sealCol, 3);
        s += tag(664, 52, 'SEGMENT', sealCol, 'middle', 19) + ARW(646, 70, 566, 196, sealCol, 3);
        s += T(150, 140, 'ADMISIE', { s: 18, c: C.cy, a: 'middle' }) + T(764, 140, 'EVACUARE', { s: 18, c: C.cy, a: 'middle' });
        if (ph === 0) s += T(457, 398, 'SEGMENTUL ȚINE ULEIUL ÎN ANSAMBLUL CENTRAL', { s: 18, c: C.dim, a: 'middle' });
        else {
          for (const [x, d] of [[354, -1], [560, 1]]) for (let i = 0; i < 3; i++) { const k = ((tl * 1.1 + i / 3) % 1); s += `<circle cx="${f(x + d * (4 + k * 34))}" cy="${f(yc - 10 + i * 10)}" r="3.5" fill="${C.yel}" opacity="${f(1 - k)}"/>`; }
          s += T(457, 398, 'UN SEGMENT NU POATE ETANȘA COMPLET', { s: 19, c: C.yel, a: 'middle' });
        }
      } else {
        s += tag(457, 352, ph === 5 ? 'P INTERIOR ↑' : 'P INTERIOR', ph === 5 ? C.red : C.cy, 'middle', 18);
        const okL = ph >= 3, okR = ph >= 4, rev = ph === 5;
        s += tag(160, 120, okL ? 'P ADMISIE +' : 'P ADMISIE', okL ? (rev ? C.dim : C.grn) : C.dim, 'middle', 18);
        s += tag(754, 120, okR ? 'P EVACUARE +' : 'P EVACUARE', okR ? (rev ? C.dim : C.grn) : C.dim, 'middle', 18);
        const sh = 6 * Math.sin(tl * 6);
        if (okL && !rev) { s += ARW(270 + sh, 168, 340 + sh, 196, C.grn, 5); s += ARW(270 + sh, 262, 340 + sh, 234, C.grn, 5); }
        if (okR && !rev) { s += ARW(644 - sh, 168, 574 - sh, 196, C.grn, 5); s += ARW(644 - sh, 262, 574 - sh, 234, C.grn, 5); }
        if (rev) { s += ARW(344 - sh, 196, 274 - sh, 168, C.red, 5) + ARW(344 - sh, 234, 274 - sh, 262, C.red, 5) + ARW(570 + sh, 196, 640 + sh, 168, C.red, 5) + ARW(570 + sh, 234, 640 + sh, 262, C.red, 5);
          for (let i = 0; i < 6; i++) { const k = ((pt * .6 + i / 6) % 1); const L = i % 2; s += drop(L ? 350 - k * 90 : 564 + k * 90, yc + (i % 3 - 1) * 12, 5, C.oil, eo(pt / 1.5) * (1 - k)); } }
        if (ph === 2) s += T(457, 398, 'TURBINA FUNCȚIONEAZĂ PE O DIFERENȚĂ DE PRESIUNE', { s: 18, c: C.dim, a: 'middle' });
        if (ph === 4) s += T(457, 398, 'PRESIUNE MAI MARE AFARĂ → ULEIUL RĂMÂNE ÎNĂUNTRU', { s: 18, c: C.grn, a: 'middle' });
        if (ph === 5) s += T(457, 398, 'PRESIUNE MAI MARE ÎN INTERIOR → ULEIUL E ÎMPINS AFARĂ', { s: 18, c: C.red, a: 'middle' });
      }
      return s;
    }
    // ---- engine + turbo (ph 6, 7) ----
    const ox = 330, oy = 4, sc = .64; const X = x => ox + x * sc, Y = y => oy + y * sc;
    s += `<g transform="translate(${ox} ${oy}) scale(${sc})">` + turboCore(0, 0, 0, { spin: tl * 2.4, oilFeed: true }) + `<rect x="352" y="146" width="210" height="138" rx="18" fill="${C.red}" opacity="${f(.12 + .16 * pulse)}"/></g>`;
    const goodCol = ph === 7 ? C.grn : C.cy;
    // engine: head, cylinder, piston
    s += `<rect x="70" y="86" width="220" height="34" rx="6" fill="${C.body}" stroke="${C.cy}" stroke-width="3"/>`;
    s += `<line x1="92" y1="120" x2="92" y2="322" stroke="${C.cy}" stroke-width="5"/><line x1="268" y1="120" x2="268" y2="322" stroke="${C.cy}" stroke-width="5"/>`;
    const py = 196 + 14 * Math.sin(tl * 4);
    s += `<rect x="96" y="${f(py)}" width="168" height="74" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="2.5"/>`;
    for (let i = 0; i < 3; i++) s += `<rect x="96" y="${f(py + 9 + i * 10)}" width="168" height="4" fill="${C.red}"/>`;
    const fl = .5 + .5 * Math.sin(tl * 13); s += `<ellipse cx="180" cy="${f((120 + py) / 2)}" rx="${f(60 + 8 * fl)}" ry="${f(Math.max(8, (py - 124) / 2.4))}" fill="${C.org}" opacity="${f(.28 + .22 * fl)}"/>`;
    // crankcase + oil
    s += `<rect x="40" y="322" width="700" height="82" rx="14" fill="${C.body}" stroke="${C.cy}" stroke-width="3"/>`;
    s += `<rect x="44" y="384" width="692" height="16" rx="6" fill="${C.oil}" opacity=".85"/>`;
    s += T(80, 360, 'CARTER', { s: 17, c: C.dim });
    // oil return pipe turbo -> crankcase
    const rx = X(457); s += `<rect x="${f(rx - 10)}" y="${f(Y(316))}" width="20" height="${f(322 - Y(316))}" fill="${C.body2}" stroke="${C.red}" stroke-width="2.5"/>`;
    // blow-by gas: chamber -> past rings -> crankcase -> along -> up the return
    for (let i = 0; i < 10; i++) { const k = ((tl * .55 + i / 10) % 1);
      let x, y; const side = i % 2 ? 100 : 260;
      if (k < .3) { x = side; y = lerp(py - 6, 340, k / .3); }
      else if (k < .7) { x = lerp(side, rx, (k - .3) / .4); y = 342 + (i % 3) * 6; }
      else { x = rx; y = lerp(330, Y(300), (k - .7) / .3); }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="5.5" fill="${C.red}" opacity="${f(.95 - .3 * k)}"/>`; }
    s += ARW(rx + 34, 300, rx + 34, Y(318), C.red, 5);
    s += tag(180, 48, 'MOTOR CARE PIERDE COMPRESIE', C.red, 'middle', 17);
    s += tag(400, 300, 'GAZE ÎN CARTER', C.red, 'middle', 16);
    s += tag(rx + 150, 298, 'PRESIUNE PE RETUR', C.red, 'middle', 16);
    if (ph === 7) {
      for (let i = 0; i < 8; i++) { const k = ((pt * .7 + i / 8) % 1); const L = i % 2; const x0 = L ? X(354) : X(560); s += drop(L ? x0 - k * 120 : x0 + k * 110, Y(215) + (i % 3 - 1) * 8 + k * 26, 5, C.oil, eo(pt / 1.2) * (1 - k * .7)); }
      s += tag(X(150), Y(330) + 26, 'ULEI ÎN ADMISIE', C.oil, 'middle', 15) + tag(X(764) - 8, Y(330) + 26, 'ULEI ÎN EVACUARE', C.oil, 'middle', 15);
      s += tag(X(457), 24, 'TURBINA E BUNĂ', goodCol, 'middle', 18);
    } else s += tag(X(457), 24, 'TURBINA', C.cy, 'middle', 17);
    return s;
  }

  // why all injectors go together: same diesel / temperature / pulses -> same wear; repairing one -> big correction factors; 1st failure at high km -> the rest follow
  // phases: 0 base, 1 diesel, 2 temperature, 3 pulses, 4 same wear, 5 balanced, 6 one repaired, 7 correction factors, 8 inj3 fails first, 9 20.000 km case, 10 300.000 km: all fail
  function injectorSet(tl, ph, pt, P) {
    let s = ''; const IX = [230, 390, 550, 710];
    if (ph <= 7) {
      s += `<rect x="150" y="60" width="640" height="26" rx="13" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/>`;
      s += T(140, 80, 'RAMPĂ', { s: 15, c: C.dim, a: 'end' });
      for (let i = 0; i < 16; i++) { const k = ((tl * .35 + i / 16) % 1); s += `<circle cx="${f(lerp(162, 778, k))}" cy="73" r="5" fill="${C.yel}" opacity="${ph >= 1 ? .95 : .45}"/>`; }
      const wear = ph === 4 ? .62 * eo(pt / 1.4) : .62;
      IX.forEach((x, i) => {
        const rep = ph >= 6 && i === 2; const col = rep ? C.grn : (ph === 5 ? C.grn : C.cy);
        s += `<rect x="${x - 10}" y="86" width="20" height="10" fill="${C.steelD}"/>`;
        s += `<rect x="${x - 22}" y="96" width="44" height="136" rx="8" fill="${rep ? '#0F3B2A' : C.steelD}" stroke="${col}" stroke-width="3"/>`;
        s += `<path d="M ${x - 12} 232 L ${x + 12} 232 L ${x} 256 Z" fill="${C.steel}"/>`;
        s += T(x, 182, String(i + 1), { s: 30, c: rep ? C.grn : C.w, a: 'middle', fam: 'Anton', w: 400, ls: 0 });
        if (ph >= 1 && ph <= 3) for (let j = 0; j < 3; j++) { const k = ((tl * .8 + j / 3 + i * .07) % 1); s += `<circle cx="${x}" cy="${f(lerp(100, 226, k))}" r="4" fill="${C.yel}" opacity="${f(.9 - .5 * k)}"/>`; }
        if (ph >= 2 && ph <= 3) { const fl = .5 + .5 * Math.sin(tl * 9 + i); s += `<ellipse cx="${x}" cy="246" rx="${f(26 + 6 * fl)}" ry="16" fill="${C.org}" opacity="${f(.25 + .2 * fl)}"/>`;
          for (let j = 0; j < 2; j++) { const k = ((tl * 1.1 + j / 2 + i * .2) % 1); s += `<path d="M ${x + 28 + j * 10} ${f(232 - k * 36)} q 6 -8 0 -16 q -6 -8 0 -16" fill="none" stroke="${C.org}" stroke-width="3" opacity="${f(1 - k)}"/>`; } }
        if (ph === 3) { let d = ''; for (let q = 0; q <= 120; q += 4) { const ph2 = ((q / 120) * 3 - tl * 1.3) % 1; const hi = ((ph2 + 1) % 1) < .35; d += (q ? 'L' : 'M') + f(x - 60 + q) + ' ' + (hi ? 318 : 346); } s += `<path d="${d}" fill="none" stroke="${C.cy}" stroke-width="4" stroke-linejoin="round"/>`; }
        if (ph === 4 || ph >= 6) { const w = rep ? .04 : wear; const bc = w > .5 ? C.yel : C.grn;
          s += `<rect x="${x + 30}" y="96" width="14" height="136" rx="4" fill="none" stroke="${C.steelD}" stroke-width="2"/><rect x="${x + 31}" y="${f(232 - 136 * w)}" width="12" height="${f(136 * w)}" rx="3" fill="${bc}"/>`; }
        if (ph === 5 || ph >= 6) { const amt = ph === 7 && !rep ? [1.35, .6, 1, 1.25][i] : 1; const cyc = (tl * 3 + i * .25) % 1;
          if (cyc < .55) for (let j = -2; j <= 2; j++) for (let q = 1; q <= 4; q++) { const a = rad(90 + j * 14), r = q * 9 * amt * (cyc / .55 + .3); s += `<circle cx="${f(x + Math.cos(a) * r)}" cy="${f(258 + Math.sin(a) * r)}" r="${f(3.2 * Math.min(1.3, amt))}" fill="${ph === 7 && !rep ? C.red : '#A5E9FF'}" opacity=".85"/>`; } }
        if (ph === 5) s += check(x, 120, 14, C.grn, 6);
        if (ph === 7) { const v = [.85, -.7, .08, .75][i]; const h = 46 * v * eo((pt - .15 * i) / .5); const bc = Math.abs(v) > .4 ? C.red : C.grn;
          s += `<line x1="${x - 34}" y1="350" x2="${x + 34}" y2="350" stroke="${C.steelD}" stroke-width="2"/><rect x="${x - 12}" y="${f(h > 0 ? 350 - h : 350)}" width="24" height="${f(Math.abs(h))}" rx="3" fill="${bc}"/>`;
          s += T(x, 404, Math.abs(v) > .4 ? 'MARE' : 'MIC', { s: 14, c: bc, a: 'middle' }); }
      });
      const TOP = { 1: ['ACEEAȘI MOTORINĂ', C.yel], 2: ['ACEEAȘI TEMPERATURĂ', C.org], 3: ['ACELAȘI NUMĂR DE IMPULSURI', C.cy], 4: ['ACEEAȘI UZURĂ → ACELEAȘI PROBLEME', C.yel],
        5: ['4 INJECTOARE BUNE ȘI ECHILIBRATE', C.grn], 7: ['FACTORI DE CORECȚIE MARI PE CELELALTE', C.red] };
      if (TOP[ph]) s += tag(457, 24, TOP[ph][0], TOP[ph][1], 'middle', 19);
      if (ph === 0) s += tag(457, 24, 'INJECTOARELE: 4, 6, 8...', C.cy, 'middle', 19);
      if (ph === 6) s += tag(457, 24, 'INJ 3 RECONDIȚIONAT · CELELALTE RĂMÂN UZATE', C.grn, 'middle', 18);
      if (ph === 7) s += T(70, 356, 'CORECȚIE', { s: 14, c: C.dim, a: 'middle' });
      if (ph === 2 || ph === 3) s += T(457, 404, ph === 2 ? 'LA ACEEAȘI TEMPERATURĂ' : 'ACELEAȘI COMENZI DE LA CALCULATOR', { s: 16, c: C.dim, a: 'middle' });
      return s;
    }
    // ---- wear vs kilometres ----
    const x0 = 120, x1 = 870, yt = 50, yb = 330, KM = 320000;
    const X = km => x0 + km / KM * (x1 - x0), Y = w => yb - cl(w, 0, 1.05) * (yb - yt);
    s += `<rect x="${x0}" y="${f(Y(1.02))}" width="${x1 - x0}" height="${f(Y(.8) - Y(1.02))}" fill="${C.red}" opacity=".1"/>`;
    s += `<line x1="${x0}" y1="${f(Y(.8))}" x2="${x1}" y2="${f(Y(.8))}" stroke="${C.red}" stroke-width="3" stroke-dasharray="12 8"/>` + T(x0 + 10, Y(.8) - 10, 'DEFECȚIUNE', { s: 14, c: C.red });
    s += `<line x1="${x0}" y1="${yb}" x2="${x1}" y2="${yb}" stroke="${C.steel}" stroke-width="4"/><line x1="${x0}" y1="${yb}" x2="${x0}" y2="${yt - 10}" stroke="${C.steel}" stroke-width="4"/>`;
    s += T(x0 - 16, (yt + yb) / 2, 'UZURĂ', { s: 15, c: C.dim, a: 'middle' }).replace('<text ', `<text transform="rotate(-90 ${x0 - 16} ${(yt + yb) / 2})" `);
    [[0, '0'], [100000, '100.000'], [200000, '200.000'], [300000, '300.000 KM']].forEach(([k, l]) => { s += `<line x1="${f(X(k))}" y1="${yb}" x2="${f(X(k))}" y2="${yb + 8}" stroke="${C.steel}" stroke-width="3"/>` + T(X(k), yb + 30, l, { s: 14, c: C.dim, a: k ? 'middle' : 'start' }); });
    const CR = [282000, 304000, 270000, 292000], COL = [C.cy, C.steel, C.red, '#B794F6'];
    const wf = (i, km) => .8 * Math.pow(km / CR[i], 1.8);
    const cross = i => CR[i];
    const curve = (fn, upto, col, w = 5, op = 1, dash = '') => { let d = ''; for (let q = 0; q <= 80; q++) { const km = upto * q / 80; d += (q ? 'L' : 'M') + f(X(km)) + ' ' + f(Y(fn(km))); }
      return `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" opacity="${op}" stroke-linecap="round" stroke-linejoin="round"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`; };
    const xm = (km, w, col, sz = 14) => xmark(X(km), Y(w), sz, col, 6);
    if (ph === 8 || ph === 10) {
      const upto = ph === 8 ? Math.min(cross(2) + 6000, 30000 + pt * 120000) : Math.min(306000, 280000 + pt * 14000);
      [0, 1, 3, 2].forEach(i => { s += curve(km => wf(i, km), upto, COL[i], i === 2 ? 7 : 5); });
      if (upto >= cross(2)) { s += xm(cross(2), .8, C.red, 16); s += tag(X(cross(2)) - 20, Y(.8) - 44, 'INJ 3 CEDEAZĂ PRIMUL', C.red, 'end', 16); }
      if (ph === 8 && upto >= cross(2) && pt > 5.5) s += tag(X(200000), Y(.36), 'ȘI URMĂTOARELE O SĂ PICE', C.yel, 'middle', 16);
      if (ph === 10) { [[0, 1.0], [3, 1.6], [1, 2.2]].forEach(([i, at]) => { if (pt > at && upto >= cross(i)) s += xm(cross(i), .8, C.red, 13); });
        if (pt > 2.4) s += tag(X(105000), Y(.62), 'LA 300.000 KM: VOR PICA TOATE', C.red, 'middle', 19); }
      [['INJ 1', 0], ['INJ 2', 1], ['INJ 3', 2], ['INJ 4', 3]].forEach(([l, i], j) => s += T(x0 + 18 + j * 96, yt - 12, l, { s: 14, c: COL[i] }));
    }
    if (ph === 9) {
      [0, 1, 3].forEach(i => { s += curve(km => .05 + km / 300000 * .12 + i * .01, 70000, COL[i], 5); });
      const sp = km => km < 8000 ? .05 : .05 + Math.pow((km - 8000) / 13000, 2) * .8;
      const up = Math.min(21500, 9000 + pt * 9000); s += curve(sp, up, C.red, 7);
      if (up >= 21000) { s += xm(21000, .82, C.red, 16); s += tag(X(21000) + 24, Y(.86), 'LA 20.000 KM: DEFECT DE FABRICAȚIE', C.yel, 'start', 16); s += tag(X(150000), Y(.3), 'CELELALTE: ÎN REGULĂ', C.grn, 'middle', 16); }
    }
    return s;
  }

  // used cars: the car loses value, labour is paid at today's price -> past a point the repair isn't worth it; plus much more intensive use
  // phases: 0 value falls / labour rises, 1 crossing: not worth repairing, 2 km per year then vs now
  function valueVsLabor(tl, ph, pt, P) {
    let s = '';
    if (ph <= 1) {
      const x0 = 120, x1 = 870, yt = 56, yb = 320; const X = k => x0 + k * (x1 - x0), Y = v => yb - cl(v) * (yb - yt);
      const val = k => 1 - .78 * Math.pow(k, .8), lab = k => .18 + .55 * Math.pow(k, 1.5);
      let kx = .64; for (let i = 0; i < 30; i++) { const d = val(kx) - lab(kx); kx += d * .4; }
      if (ph === 1) { s += `<rect x="${f(X(kx))}" y="${yt - 10}" width="${f(x1 - X(kx))}" height="${yb - yt + 10}" fill="${C.red}" opacity="${f(.12 * eo(pt / .6))}"/>`; }
      s += `<line x1="${x0}" y1="${yb}" x2="${x1 + 14}" y2="${yb}" stroke="${C.steel}" stroke-width="4"/><line x1="${x0}" y1="${yb}" x2="${x0}" y2="${yt - 14}" stroke="${C.steel}" stroke-width="4"/>`;
      s += T(x0 - 16, (yt + yb) / 2, 'LEI', { s: 15, c: C.dim, a: 'middle' }).replace('<text ', `<text transform="rotate(-90 ${x0 - 16} ${(yt + yb) / 2})" `);
      [[0, '2015'], [.45, '2020'], [1, 'AZI']].forEach(([k, l]) => { s += `<line x1="${f(X(k))}" y1="${yb}" x2="${f(X(k))}" y2="${yb + 8}" stroke="${C.steel}" stroke-width="3"/>` + T(X(k), yb + 30, l, { s: 15, c: C.dim, a: k ? (k === 1 ? 'end' : 'middle') : 'start' }); });
      const kc = ph === 0 ? Math.min(1, .05 + pt * .3) : 1;
      const path = (fn) => { let d = ''; for (let i = 0; i <= 70; i++) { const k = kc * i / 70; d += (i ? 'L' : 'M') + f(X(k)) + ' ' + f(Y(fn(k))); } return d; };
      s += `<path d="${path(val)}" fill="none" stroke="${C.cy}" stroke-width="7" stroke-linecap="round"/>`;
      s += `<path d="${path(lab)}" fill="none" stroke="${C.org}" stroke-width="7" stroke-linecap="round"/>`;
      s += `<circle cx="${f(X(kc))}" cy="${f(Y(val(kc)))}" r="9" fill="${C.cy}"/><circle cx="${f(X(kc))}" cy="${f(Y(lab(kc)))}" r="9" fill="${C.org}"/>`;
      s += tag(X(.03), Y(1) - 4, 'VALOAREA MAȘINII', C.cy, 'start', 16);
      s += tag(X(.03), Y(.18) - 30, 'COSTUL REPARAȚIEI (MANOPERA DE AZI)', C.org, 'start', 15);
      if (ph === 1) { const pr = (pt * 1.3) % 1; s += `<circle cx="${f(X(kx))}" cy="${f(Y(val(kx)))}" r="${f(14 + pr * 30)}" fill="none" stroke="${C.red}" stroke-width="4" opacity="${f(1 - pr)}"/>` + xmark(X(kx), Y(val(kx)), 13, C.red, 6);
        s += tag(x1 - 28, Y(.9), 'REPARAȚIA NU MAI MERITĂ', C.red, 'end', 18);
        s += T(x1 - 40, Y(.9) + 40, 'MOTOR · CUTIE DE VITEZE', { s: 15, c: C.red, a: 'end' }); }
      return s;
    }
    // ph 2: km per year, then vs now
    const yb = 330; const bars = [['ACUM 5-10 ANI', .34, C.steel], ['AZI', .92, C.org]];
    s += `<line x1="140" y1="${yb}" x2="790" y2="${yb}" stroke="${C.steel}" stroke-width="4"/>`;
    s += T(150, 52, 'KILOMETRI PE AN', { s: 16, c: C.dim });
    bars.forEach(([l, h, c], i) => { const x = 300 + i * 300, H = 250 * h * eo((pt - i * .35) / .8);
      s += `<rect x="${x - 70}" y="${f(yb - H)}" width="140" height="${f(H)}" rx="10" fill="${c}" opacity=".9"/>` + T(x, yb + 32, l, { s: 18, c: i ? C.org : C.dim, a: 'middle' }); });
    if (pt > 1.1) s += tag(640, 92, 'EXPLOATARE MULT MAI INTENSĂ', C.org, 'middle', 18);
    return s;
  }

  // Euro 7 exhaust line (as shown by Sabin at a trade-fair stand): turbo -> electric heater -> AdBlue 1 + NOx -> T + SCR 1 -> DOC -> T + DPF
  //   -> AdBlue 2 + NOx + T (+ O2?) -> SCR 2 + T + NOx (+ O2?) -> tailpipe. Phases: 0 overview, 1 heater, 2 AdBlue1+NOx1, 3 T1+SCR1, 4 DOC,
  //   5 T2+DPF, 6 AdBlue2+NOx2+T3, 7 O2 (probably), 8 SCR2+T4+NOx3+O2, 9 whole system. Visited parts stay lit, the current one glows yellow.
  function euro7Line(tl, ph, pt, P) {
    let s = ''; const Y = P.Y || 136, PIPE = 30, NOX = '#C084FC';
    const EL = { heat: 1, inj1: 2, nox1: 2, t1: 3, scr1: 3, doc: 4, t2: 5, dpf: 5, inj2: 6, nox2: 6, t3: 6, o2a: 7, scr2: 8, t4: 8, nox3: 8, o2b: 8 };
    const st = k => { if (ph === 0 || ph >= 9) return 'on'; const q = EL[k]; return q < ph ? 'on' : q === ph ? 'cur' : 'dim'; };
    const pulse = .5 + .5 * Math.sin(tl * 7);
    const col = v => v === 'cur' ? C.yel : C.cy, op = v => v === 'dim' ? .28 : 1;
    // pipe + turbo + tailpipe
    s += `<line x1="70" y1="${Y}" x2="896" y2="${Y}" stroke="${C.body2}" stroke-width="${PIPE}" stroke-linecap="round"/>`;
    s += `<line x1="70" y1="${Y - PIPE / 2}" x2="896" y2="${Y - PIPE / 2}" stroke="${C.cyD}" stroke-width="2"/><line x1="70" y1="${Y + PIPE / 2}" x2="896" y2="${Y + PIPE / 2}" stroke="${C.cyD}" stroke-width="2"/>`;
    s += `<circle cx="42" cy="${Y}" r="30" fill="${C.body}" stroke="${C.steel}" stroke-width="4"/>`;
    for (let i = 0; i < 6; i++) { const a = tl * 9 + i * Math.PI / 3; s += `<line x1="42" y1="${Y}" x2="${f(42 + 22 * Math.cos(a))}" y2="${f(Y + 22 * Math.sin(a))}" stroke="${C.steel}" stroke-width="4" stroke-linecap="round"/>`; }
    s += T(42, Y - 42, 'TURBO', { s: 14, c: C.dim, a: 'middle' });
    s += `<path d="M 878 ${Y - 20} L 906 ${Y - 26} L 906 ${Y + 26} L 878 ${Y + 20} Z" fill="${C.body2}" stroke="${C.steel}" stroke-width="3"/>` + T(906, Y + 72, 'TOBĂ', { s: 14, c: C.dim, a: 'end' });
    // gas flow: darker before the treatment, clean after SCR 2
    for (let i = 0; i < 26; i++) { const k = ((tl * .16 + i / 26) % 1); const x = 70 + k * 826; const y = Y + 9 * Math.sin(i * 2.3 + tl * 3);
      const c = x < 360 ? '#5B6B7C' : x < 570 ? C.smoke : x < 770 ? '#C9D6E3' : '#FFFFFF'; s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${c}" opacity=".85"/>`; }
    const ring = (x, y, r, v) => v === 'cur' ? `<circle cx="${f(x)}" cy="${f(y)}" r="${f(r + 6 + pulse * 6)}" fill="none" stroke="${C.yel}" stroke-width="4" opacity="${f(.35 + .45 * pulse)}"/>` : '';
    // monolith / heater boxes
    const box = (x0, x1, key, lab, kind) => { const v = st(key), c = col(v); let g = '';
      if (v === 'cur') g += `<rect x="${x0 - 9}" y="${Y - 51}" width="${x1 - x0 + 18}" height="102" rx="16" fill="${C.yel}" opacity="${f(.12 + .14 * pulse)}"/>`;
      g += `<rect x="${x0}" y="${Y - 42}" width="${x1 - x0}" height="84" rx="12" fill="${C.body}" stroke="${c}" stroke-width="${v === 'cur' ? 5 : 3.5}"/>`;
      if (kind === 'heat') { const hot = v !== 'dim' && ph >= 1; let d = `M ${x0 + 10} ${Y}`; for (let i = 0; i < 7; i++) d += ` L ${f(x0 + 15 + i * (x1 - x0 - 30) / 6)} ${Y + (i % 2 ? -24 : 24)}`; d += ` L ${x1 - 10} ${Y}`;
        g += `<path d="${d}" fill="none" stroke="${hot ? C.org : C.steelD}" stroke-width="5" stroke-linejoin="round" opacity="${hot ? f(.75 + .25 * Math.sin(tl * 11)) : 1}"/>`;
        if (hot) g += `<rect x="${x0}" y="${Y - 42}" width="${x1 - x0}" height="84" rx="12" fill="${C.org}" opacity="${f(.12 + .08 * Math.sin(tl * 9))}"/>`; }
      else if (kind === 'dpf') { for (let r = 0; r < 4; r++) for (let q = 0; q < 6; q++) if ((r + q) % 2) g += `<rect x="${f(x0 + 8 + q * (x1 - x0 - 16) / 6)}" y="${f(Y - 34 + r * 17)}" width="${f((x1 - x0 - 16) / 6)}" height="17" fill="${C.cyD}"/>`; }
      else { const n = kind === 'doc' ? 6 : 8; for (let i = 1; i < n; i++) { const x = x0 + i * (x1 - x0) / n; g += `<line x1="${f(x)}" y1="${Y - 34}" x2="${f(x)}" y2="${Y + 34}" stroke="${C.cyD}" stroke-width="2.5"/>`; } }
      g += T((x0 + x1) / 2, Y + 72, lab, { s: 17, c: v === 'cur' ? C.yel : C.w, a: 'middle' });
      return `<g opacity="${op(v)}">${g}</g>`; };
    // sensors (NOx purple, T orange, O2 green; "probably" = dashed) and AdBlue injectors
    const sensor = (x, key, type, maybe) => { const v = st(key); const c = type === 'nox' ? NOX : type === 't' ? C.org : C.grn;
      return `<g opacity="${op(v)}"><line x1="${x}" y1="${Y - PIPE / 2}" x2="${x}" y2="${Y - 44}" stroke="${C.steel}" stroke-width="4"/>` + ring(x, Y - 52, 9, v) +
        `<circle cx="${x}" cy="${Y - 52}" r="9" fill="${maybe ? C.bg : c}" stroke="${c}" stroke-width="3"${maybe ? ' stroke-dasharray="4 3"' : ''}/></g>`; };
    const inj = (x, key) => { const v = st(key); let g = `<rect x="${x - 7}" y="${Y - 74}" width="14" height="40" rx="4" fill="${C.steel}"/><path d="M ${x - 5} ${Y - 34} L ${x + 5} ${Y - 34} L ${x} ${Y - 22} Z" fill="${C.steel}"/>`;
      g += drop(x, Y - 90, 8, C.cy) + ring(x, Y - 60, 18, v);
      if (v !== 'dim') for (let i = 0; i < 5; i++) { const k = ((tl * 1.6 + i / 5) % 1); g += `<circle cx="${f(x + k * 30)}" cy="${f(Y - 20 + k * 22 + (i % 2 ? 4 : -4) * k)}" r="${f(4 - 2 * k)}" fill="${C.cy}" opacity="${f(1 - k)}"/>`; }
      return `<g opacity="${op(v)}">${g}</g>` + T(x, Y - 112, 'ADBLUE', { s: 13, c: v === 'cur' ? C.yel : C.cy, a: 'middle', op: op(v) }); };
    s += box(92, 162, 'heat', 'ÎNCĂLZITOR', 'heat');
    s += box(248, 338, 'scr1', 'SCR 1', 'scr') + box(366, 436, 'doc', 'DOC', 'doc') + box(478, 568, 'dpf', 'DPF', 'dpf') + box(674, 764, 'scr2', 'SCR 2', 'scr');
    s += inj(188, 'inj1') + sensor(210, 'nox1', 'nox') + sensor(230, 't1', 't') + sensor(458, 't2', 't');
    s += inj(594, 'inj2') + sensor(616, 'nox2', 'nox') + sensor(636, 't3', 't') + sensor(656, 'o2a', 'o2', true);
    s += sensor(786, 't4', 't') + sensor(806, 'nox3', 'nox') + sensor(826, 'o2b', 'o2', true);
    // legend
    const lg = [[NOX, 'NOx'], [C.org, 'TEMP.'], [C.grn, 'O2']]; lg.forEach(([c, l], i) => { const x = [690, 772, 868][i]; s += `<circle cx="${x}" cy="18" r="8" fill="${c}"/>` + T(x + 14, 24, l, { s: 15, c: C.dim }); });
    if (ph >= 9) s += tag(457, Y + 106, 'EURO 7: 4 MONOLITURI · 2 INJECTOARE ADBLUE · SENZORI NOx, TEMP., O2', C.yel, 'middle', 15);
    return s;
  }

  // Euro 7 "what's inside" kit (hook of the Euro 7 reel): 8 tiles (4 x 2) that fill in exactly when Sabin names each part.
  //   P.items = [[t, count, label, sub, icon, colour]], P.all = time when every tile pulses yellow ("asta ne așteaptă").
  function euro7Kit(tl, ph, pt, P, t) {
    let s = ''; const items = P.items || []; const TW = 214, TH = 120, GX = 10, GY = 12, X0 = 14, Y0 = 12;
    const eb = p => { const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
    const all = P.all != null && t >= P.all, pulse = .5 + .5 * Math.sin(tl * 6);
    const icon = (ic, x, y, c) => {
      if (ic === 'drop') return drop(x, y + 6, 11, c);
      if (ic === 'nox' || ic === 'temp') return `<line x1="${x}" y1="${y + 20}" x2="${x}" y2="${y + 2}" stroke="${C.steel}" stroke-width="4"/><circle cx="${x}" cy="${y - 6}" r="11" fill="${c}"/>`;
      if (ic === 'coil') { let d = `M ${x - 20} ${y}`; for (let i = 0; i < 6; i++) d += ` L ${f(x - 16 + i * 6.4)} ${y + (i % 2 ? -14 : 14)}`; return `<path d="${d} L ${x + 20} ${y}" fill="none" stroke="${c}" stroke-width="4.5" stroke-linejoin="round"/>`; }
      let g = `<rect x="${x - 20}" y="${y - 20}" width="40" height="40" rx="7" fill="${C.body2}" stroke="${c}" stroke-width="3"/>`;
      if (ic === 'dpf') { for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) if ((r + q) % 2) g += `<rect x="${x - 16 + q * 8}" y="${y - 16 + r * 8}" width="8" height="8" fill="${c}" opacity=".7"/>`; }
      else if (ic === 'mono') { for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) g += `<rect x="${x - 15 + q * 8}" y="${y - 15 + r * 8}" width="6" height="6" fill="${c}" opacity=".55"/>`; }
      else { const n = ic === 'doc' ? 4 : 6; for (let i = 1; i < n; i++) g += `<line x1="${f(x - 20 + i * 40 / n)}" y1="${y - 14}" x2="${f(x - 20 + i * 40 / n)}" y2="${y + 14}" stroke="${c}" stroke-width="2.5" opacity=".75"/>`; }
      return g; };
    items.forEach(([ti, cnt, lab, sub, ic, col], i) => {
      const x = X0 + (i % 4) * (TW + GX), y = Y0 + Math.floor(i / 4) * (TH + GY), cx = x + TW / 2, cy = y + TH / 2, k = t - ti;
      if (k < 0) { s += `<rect x="${x}" y="${y}" width="${TW}" height="${TH}" rx="14" fill="rgba(14,39,66,.55)" stroke="${C.cyD}" stroke-width="2" stroke-dasharray="7 6"/>` + T(cx, cy + 12, '?', { s: 34, c: 'rgba(98,216,255,.35)', a: 'middle' }); return; }
      const c = col || C.cy, sc = .45 + .55 * eb(cl(k / .28));
      let g = `<rect x="${x}" y="${y}" width="${TW}" height="${TH}" rx="14" fill="${C.body}" stroke="${all ? C.yel : c}" stroke-width="${f(all ? 3 + 2 * pulse : 3.5)}"/>`;
      if (k < .5) g += `<rect x="${x}" y="${y}" width="${TW}" height="${TH}" rx="14" fill="${c}" opacity="${f(.35 * (1 - k / .5))}"/>`;
      g += icon(ic, x + 34, y + 42, c) + T(x + 70, y + 60, cnt, { s: 46, c, ls: 1 }) + T(x + 12, y + 93, lab, { s: 18, c: C.w, ls: .8 }) + (sub ? T(x + 12, y + 112, sub, { s: 13.5, c: C.dim, ls: .4 }) : '');
      s += `<g transform="translate(${f(cx)} ${f(cy)}) scale(${f(sc)}) translate(${f(-cx)} ${f(-cy)})">${g}</g>`;
    });
    return s;
  }

  // ---------- clogged DPF -> back-pressure + overheating on the exhaust -> turbo and engine at risk (promo DPF, 28.10.2026) ----------
  // phases: 0 clogged DPF (gases can't get out), 1 back-pressure waves run back to the turbo and the engine,
  //         2 overheating on the exhaust side (manifold, turbo, engine glow), 3 turbo + engine in danger (pressure + heat, crack)
  function dpfBackpressure(tl, ph, pt, P) {
    let s = ''; const Y = 172, red = ph >= 1, hot = ph >= 2, dmg = ph >= 3;
    const hp = ph === 2 ? eo(pt / .8) : ph > 2 ? 1 : 0, pulse = .5 + .5 * Math.sin(tl * 8);
    const pipe = (x1, x2, hw, col) => `<rect x="${x1}" y="${Y - hw}" width="${x2 - x1}" height="${hw * 2}" fill="${C.body}" stroke="${col}" stroke-width="4"/>`;
    const pc = red ? C.red : C.cy;
    s += pipe(206, 300, 22, pc) + pipe(410, 534, 22, pc) + pipe(796, 904, 18, C.cyD);
    if (hot) s += `<rect x="206" y="${Y - 22}" width="94" height="44" fill="${C.org}" opacity="${f(.5 * hp * (.75 + .25 * pulse))}"/><rect x="410" y="${Y - 22}" width="124" height="44" fill="${C.org}" opacity="${f(.4 * hp * (.75 + .25 * pulse))}"/>`;
    // engine block, 4 cylinders
    s += `<rect x="24" y="78" width="190" height="196" rx="18" fill="${C.body2}" stroke="${dmg ? C.red : C.cy}" stroke-width="5"/>`;
    if (hot) s += `<rect x="28" y="82" width="182" height="188" rx="15" fill="${C.org}" opacity="${f(.24 * hp * (.7 + .3 * pulse))}"/>`;
    for (let i = 0; i < 4; i++) { const x = 44 + i * 40, py = 104 + 60 * (.5 + .5 * Math.sin(tl * (dmg ? 4 : 9) + i * Math.PI / 2)) + (dmg ? 3 * Math.sin(tl * 37 + i) : 0);
      s += `<rect x="${x}" y="96" width="30" height="104" rx="4" fill="${C.bg}" stroke="${C.cyD}" stroke-width="3"/><rect x="${x + 3}" y="${f(py)}" width="24" height="26" rx="3" fill="${C.steelD}" stroke="${C.steel}" stroke-width="2"/>`; }
    s += T(119, 248, 'MOTOR', { s: 24, a: 'middle', c: dmg ? C.red : C.w });
    if (dmg) s += `<path d="M 150 80 L 136 118 L 156 140 L 138 176 L 160 206" fill="none" stroke="${C.red}" stroke-width="6" stroke-linejoin="round" opacity="${f(.75 + .25 * pulse)}"/>`;
    // turbo (turbine side) with a spinning wheel that slows down as the pressure builds
    const TX = 355, spin = tl * (ph === 0 ? 9 : ph === 1 ? 5 : 3.2);
    s += `<circle cx="${TX}" cy="${Y}" r="64" fill="${C.body2}" stroke="${red ? C.red : C.cy}" stroke-width="5"/>`;
    if (hot) s += glowC(TX, Y, 60, C.org, .42 * hp * (.7 + .3 * pulse));
    for (let i = 0; i < 7; i++) { const a = spin + i * 2 * Math.PI / 7;
      s += `<path d="M ${TX} ${Y} Q ${f(TX + 30 * Math.cos(a + .5))} ${f(Y + 30 * Math.sin(a + .5))} ${f(TX + 42 * Math.cos(a))} ${f(Y + 42 * Math.sin(a))}" fill="none" stroke="${C.steel}" stroke-width="5" stroke-linecap="round"/>`; }
    s += `<circle cx="${TX}" cy="${Y}" r="10" fill="${C.steel}"/>` + T(TX, 270, 'TURBO', { s: 22, a: 'middle', c: red ? C.red : C.w });
    if (dmg) s += xmark(TX + 52, Y - 56, 13, C.red, 6);
    // DPF canister packed with soot, outlet blocked
    const DX0 = 534, DX1 = 796, DY0 = 104, DY1 = 240;
    s += `<rect x="${DX0}" y="${DY0}" width="${DX1 - DX0}" height="${DY1 - DY0}" rx="22" fill="#0B0B0B" stroke="${C.red}" stroke-width="6"/>`;
    for (let i = 1; i < 5; i++) { const y = DY0 + i * (DY1 - DY0) / 5; s += `<line x1="${DX0 + 12}" y1="${f(y)}" x2="${DX1 - 12}" y2="${f(y)}" stroke="#3A3A3A" stroke-width="3" stroke-dasharray="14 8"/>`; }
    for (let i = 0; i < 44; i++) s += `<circle cx="${f(DX0 + 18 + rnd(i) * (DX1 - DX0 - 36))}" cy="${f(DY0 + 14 + rnd(i + 50) * (DY1 - DY0 - 28))}" r="${f(3 + 3 * rnd(i + 99))}" fill="#2E2E2E"/>`;
    s += T((DX0 + DX1) / 2, 90, 'DPF', { s: 24, a: 'middle', c: C.red }) + xmark(850, Y, 17, C.red, 7);
    // exhaust gas: engine -> turbo -> DPF, it slows down and piles up in front of the DPF
    for (let j = 0; j < 16; j++) { const k = (tl * (ph === 0 ? .55 : .3) + rnd(j + 3)) % 1, x = lerp(214, 526, Math.pow(k, .8)), near = cl((x - 440) / 86);
      s += `<circle cx="${f(x)}" cy="${f(Y + 12 * Math.sin(j * 1.7))}" r="6" fill="${near > .5 ? C.smoke : C.cy}" opacity="${f(.9 - .3 * near)}"/>`; }
    // back-pressure waves running back from the DPF towards the turbo and the engine
    if (red) for (let j = 0; j < 4; j++) { const k = (tl * .9 + j / 4) % 1, x = lerp(DX0 - 8, 150, eo(k)), op = (1 - k) * (ph === 1 ? eo(pt / .4) : 1);
      s += `<path d="M ${f(x + 16)} ${Y - 56} Q ${f(x - 14)} ${Y} ${f(x + 16)} ${Y + 56}" fill="none" stroke="${C.red}" stroke-width="7" stroke-linecap="round" opacity="${f(op)}"/>`; }
    // heat shimmer above the manifold and the turbo
    if (hot) for (let j = 0; j < 5; j++) { const x0 = 232 + j * 38, k = (tl * .8 + j * .23) % 1; let d = `M ${x0} ${f(Y - 72 - k * 26)}`;
      for (let q = 1; q <= 6; q++) d += ` L ${f(x0 + 7 * Math.sin(tl * 6 + q + j))} ${f(Y - 72 - k * 26 - q * 9)}`;
      s += `<path d="${d}" fill="none" stroke="${C.org}" stroke-width="4" stroke-linecap="round" opacity="${f(hp * (1 - k))}"/>`; }
    if (hot) s += emoji(50, 40, 54, 'thermometer') + T(80, 52, '°C ↑', { s: 26, c: C.org });
    if (red) s += tag(665, 42, 'PRESIUNE ↑', C.red, 'middle', 17);
    const L = [['DPF ÎNFUNDAT: GAZELE NU MAI IES', C.red], ['CONTRAPRESIUNE: GAZELE APASĂ ÎNAPOI', C.red], ['SUPRAÎNCĂLZIRE PE EVACUARE', C.org], ['TURBO ȘI MOTOR ÎN PERICOL', C.red]][Math.min(3, ph)];
    s += tag(457, 322, L[0], L[1], 'middle', 19);
    s += T(457, 362, P.cap || 'DPF ÎNFUNDAT → CONTRAPRESIUNE → SUPRAÎNCĂLZIRE', { s: 15, c: C.dim, a: 'middle' });
    return s;
  }

  // 36) cause -> effect diagnostic map (free diagnostic reel, 28.10.2026): one symptom on top, several possible causes below,
  // arrows flow from the causes into the symptom. Phases: 0 = symptom + "?" on causes, 1 = scan beam checks each cause,
  // 2 = cause found: everything green. P: {sym: [emoji, label], causes: [[emoji, label], ...] (2-4), sweep: s (beam duration)}
  function causeEffect(tl, ph, pt, P) {
    const sym = P.sym || ['warning', 'EROARE PE TURBINĂ'], cs = P.causes || [['gear', 'ACȚIONARE'], ['droplet', 'INJECTOARE'], ['leaf', 'DPF']];
    const SW = P.sweep || 2.2, SX = 457, SY = 60, CY = 262, n = cs.length; let s = '';
    const xs = cs.map((c, i) => n === 1 ? 457 : 160 + i * (594 / (n - 1)));
    const sweepX = ph === 1 ? lerp(20, 894, cl(pt / SW)) : ph >= 2 ? 1e9 : -1e9;
    const chk = i => ph >= 2 || (ph === 1 && sweepX >= xs[i]);
    // arrows cause -> symptom with flowing particles (red while the fault spreads, cyan under diagnosis, green when solved)
    const pc = ph >= 2 ? C.grn : ph === 1 ? C.cy : C.red;
    cs.forEach((c, i) => { const x0 = xs[i], y0 = CY - 44, x1 = SX + (x0 - SX) * .34, y1 = SY + 46;
      s += ARW(x0, y0, x1, y1, ph >= 1 ? C.cyD : 'rgba(255,75,75,.45)', 5, 16);
      for (let k = 0; k < 3; k++) { const q = ((tl * .55 + k / 3 + i * .17) % 1); s += `<circle cx="${f(lerp(x0, x1, q))}" cy="${f(lerp(y0, y1, q))}" r="6" fill="${pc}" opacity=".85"/>`; } });
    // symptom box
    const bad = ph < 2, pulse = bad ? 1 + .035 * Math.sin(tl * 8) : 1 + .05 * Math.exp(-pt * 3) * Math.sin(pt * 30);
    s += `<g transform="translate(${SX} ${SY}) scale(${f(pulse)})"><rect x="-176" y="-44" width="352" height="88" rx="18" fill="${C.body}" stroke="${bad ? C.red : C.grn}" stroke-width="5"/>` + emoji(-132, 0, 52, sym[0]) + T(-98, 9, sym[1], { s: 22, c: C.w }) + '</g>';
    s += T(SX - 196, SY + 7, 'SIMPTOM', { s: 16, c: bad ? C.red : C.grn, a: 'end' });
    const bx = SX + 164, by = SY - 40;
    if (bad) s += `<circle cx="${bx}" cy="${by}" r="21" fill="${C.red}"/>` + T(bx, by + 9, '!', { s: 28, a: 'middle', c: '#fff' });
    else s += `<circle cx="${bx}" cy="${by}" r="21" fill="${C.grn}"/>` + check(bx, by, 10, '#fff', 5);
    // possible causes
    cs.forEach(([em, lab], i) => { const x = xs[i], on = chk(i); const col = on ? (ph >= 2 ? C.grn : C.cy) : C.cyD;
      const kin = ph === 1 && on ? 1 + .06 * Math.exp(-(sweepX - x) / 300) : 1;
      s += `<g transform="translate(${f(x)} ${CY}) scale(${f(kin)})"><rect x="-118" y="-44" width="236" height="88" rx="18" fill="${C.body}" stroke="${col}" stroke-width="${on ? 5 : 4}"${on ? '' : ' stroke-dasharray="10 7"'}/>` + emoji(-78, 0, 50, em) + T(-44, 9, lab, { s: 21, c: on ? C.w : C.dim }) + '</g>';
      const qx = x + 104, qy = CY - 40;
      if (!on) s += `<circle cx="${qx}" cy="${qy}" r="20" fill="${C.yel}"/>` + T(qx, qy + 8, '?', { s: 26, a: 'middle', c: '#000' });
      else if (ph >= 2) s += `<circle cx="${qx}" cy="${qy}" r="20" fill="${C.grn}"/>` + check(qx, qy, 10, '#fff', 5);
      else s += `<circle cx="${qx}" cy="${qy}" r="20" fill="${C.cy}"/>` + emoji(qx, qy, 26, 'magnifying_glass_tilted_left'); });
    s += T(457, 327, ph >= 2 ? 'CAUZE VERIFICATE' : 'CAUZE POSIBILE', { s: 15, c: ph >= 2 ? C.grn : C.yel, a: 'middle' });
    // scan beam (phase 1)
    if (ph === 1 && pt < SW + .3) { const x = cl(sweepX, 20, 894), op = pt < SW ? 1 : 1 - (pt - SW) / .3;
      s += `<rect x="${f(x - 26)}" y="${CY - 70}" width="52" height="140" fill="${C.cy}" opacity="${f(.18 * op)}"/><line x1="${f(x)}" y1="${CY - 72}" x2="${f(x)}" y2="${CY + 72}" stroke="${C.cy}" stroke-width="5" opacity="${f(op)}"/>`;
      s += tag(457, 160, P.l1 || 'DIAGNOZĂ: VERIFICĂM FIECARE CAUZĂ', C.cy, 'middle', 16, op); }
    if (ph >= 2) s += tag(457, 160, P.l2 || 'CAUZA GĂSITĂ → REPARAȚIE CU SUCCES', C.grn, 'middle', 16, cl(pt / .3));   // P.l0/l1/l2: the three captions, from what the speaker says
    if (ph === 0) s += tag(457, 160, P.l0 || 'EROAREA POATE VENI DIN MAI MULTE LOCURI', C.red, 'middle', 16, cl(pt / .3));
    return s;
  }

  // ---------- turbo vacuum actuator (capsula vacuumatică): diaphragm + rod + lever; torn diaphragm leaks, vacuum-gun test (Opel Astra J, 01.11.2026) ----------
  // phases (or P.modes): 'ok' vacuum pulls the diaphragm and the rod moves the turbo lever · 'torn' diaphragm cracked, air leaks through, rod stays put ·
  // 'test' vacuum gun: needle rises while pumping, then falls (leak) · 'fixed' reconditioned, holds vacuum
  function vacuumCapsule(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'torn', 'test', 'fixed'])[ph] || 'ok';
    let s = ''; const TX = 190, TY = 205, CX = 700, CY = 205;
    const good = mode === 'ok' || mode === 'fixed', leak = mode === 'torn' || mode === 'test';
    // vacuum level 0..1 (gauge) and diaphragm pull 0..1
    let v = .75 + .03 * Math.sin(tl * 3);
    if (mode === 'torn') v = .08 + .05 * Math.abs(Math.sin(tl * 7));
    if (mode === 'test') v = pt < 1.3 ? .72 * eo(pt / 1.3) : .72 * Math.exp(-(pt - 1.3) * 1.3);
    let pull = good ? (mode === 'ok' ? .5 + .5 * Math.sin(tl * 2.2 - 1.2) : .9) : (mode === 'test' ? .35 * v : .04);
    if (mode === 'ok') pull = .55 + .45 * Math.sin(tl * 2.2 - 1.2);
    const bul = 26 * pull;
    // ---- turbine (left): housing + spinning wheel
    s += `<circle cx="${TX}" cy="${TY}" r="118" fill="${C.body}" stroke="${C.cy}" stroke-width="6"/><circle cx="${TX}" cy="${TY}" r="78" fill="${C.body2}" stroke="${C.cyD}" stroke-width="3"/>`;
    const ang = tl * 520;
    for (let i = 0; i < 9; i++) { const a = rad(ang + i * 40); const [x0, y0] = P2(TX, TY, 16, a), [x1, y1] = P2(TX, TY, 70, a + .55);
      s += `<path d="M ${f(x0)} ${f(y0)} Q ${f(TX + Math.cos(a + .25) * 50)} ${f(TY + Math.sin(a + .25) * 50)} ${f(x1)} ${f(y1)}" fill="none" stroke="${C.cy}" stroke-width="5" stroke-linecap="round"/>`; }
    s += `<circle cx="${TX}" cy="${TY}" r="14" fill="${C.steel}"/>`;
    s += T(TX, 350, 'TURBINĂ', { s: 16, c: C.dim, a: 'middle' });
    // ---- lever on the turbine housing, driven by the rod
    const PX = 366, PY = 272, LL = 66; const d = bul; const sn = cl((14 + d) / LL, -1, 1); const th = Math.asin(sn);
    const LX = PX + LL * Math.sin(th), LY = PY - LL * Math.cos(th);
    s += `<path d="M 296 252 L ${PX + 10} 258 L ${PX + 10} 286 L 292 282 Z" fill="${C.body2}" stroke="${C.cyD}" stroke-width="3"/>`;
    s += `<line x1="${PX}" y1="${PY}" x2="${f(LX)}" y2="${f(LY)}" stroke="${leak ? C.red : C.yel}" stroke-width="12" stroke-linecap="round"/><circle cx="${PX}" cy="${PY}" r="9" fill="${C.w}"/>`;
    s += T(PX + 4, 318, 'COMANDA TURBINEI', { s: 13, c: leak ? C.red : C.dim, a: 'middle', ls: 1 });
    // ---- capsule (right): two shells, diaphragm, spring in the vacuum chamber, rod out on the left
    s += `<rect x="590" y="105" width="220" height="200" rx="64" fill="${C.body2}" stroke="${C.cy}" stroke-width="6"/>`;
    s += `<rect x="${CX + 4}" y="111" width="100" height="188" rx="58" fill="${good ? 'rgba(98,216,255,.07)' : 'rgba(255,75,75,.07)'}"/>`;
    // spring between the diaphragm plate and the right wall
    { const x0 = CX + 10 + bul, x1 = 796, n = 7; let pth = `M ${f(x0)} ${CY}`; for (let i = 1; i <= n; i++) { const x = lerp(x0, x1, i / n); pth += ` L ${f(x - (x1 - x0) / n / 2)} ${CY + (i % 2 ? -34 : 34)} L ${f(x)} ${CY}`; }
      s += `<path d="${pth}" fill="none" stroke="${C.steel}" stroke-width="5" stroke-linejoin="round"/>`; }
    // diaphragm (membrane), bulging toward the vacuum side
    const memCol = mode === 'fixed' ? C.grn : leak ? C.red : C.yel;
    s += `<path d="M ${CX} 112 Q ${f(CX + bul * 2.1)} ${CY} ${CX} 298" fill="none" stroke="${memCol}" stroke-width="8" stroke-linecap="round"/>`;
    s += `<rect x="${f(CX - 6 + bul)}" y="${CY - 46}" width="14" height="92" rx="5" fill="${C.steel}"/>`;
    // rod: diaphragm plate -> lever
    s += `<line x1="${f(LX)}" y1="${f(LY)}" x2="${f(CX + bul)}" y2="${CY}" stroke="${C.steel}" stroke-width="9" stroke-linecap="round"/>`;
    s += T(500, CY - 16, 'TIJĂ', { s: 14, c: C.dim, a: 'middle' });
    if (leak) { // crack across the membrane + air leaking through it
      const mx = CX + bul * 1.05; s += `<path d="M ${f(mx - 9)} 168 L ${f(mx + 8)} 182 L ${f(mx - 7)} 196 L ${f(mx + 9)} 212 L ${f(mx - 6)} 228 L ${f(mx + 7)} 242" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>`;
      for (let i = 0; i < 7; i++) { const k = ((tl * .9 + i / 7) % 1); const y = 175 + (i % 4) * 20; const x = lerp(CX - 70, CX + 70, k);
        s += `<circle cx="${f(x)}" cy="${f(y + 6 * Math.sin(k * 8 + i))}" r="6" fill="${C.org}" opacity="${f(.9 * Math.sin(k * Math.PI))}"/>`; }
      s += ARW(CX - 74, 150, CX - 18, 166, C.org, 4, 13);
      if (mode === 'torn') s += tag(CX - 10, 82, 'AER PRIN MEMBRANA SPARTĂ', C.red, 'middle', 14);
    } else {
      s += T(CX - 6, 92, 'MEMBRANĂ', { s: 14, c: mode === 'fixed' ? C.grn : C.dim, a: 'middle' });
    }
    s += T(CX, 345, 'CAPSULĂ VACUUMATICĂ', { s: 16, c: leak ? C.red : C.dim, a: 'middle' });
    // ---- vacuum hose (port on top-right) -> source (vacuum line or the vacuum gun in the test)
    s += `<path d="M 772 112 L 772 40 L 556 40" fill="none" stroke="${C.steelD}" stroke-width="12" stroke-linejoin="round"/>`;
    const nV = good ? 5 : mode === 'test' && pt < 1.3 ? 4 : 0;
    for (let i = 0; i < nV; i++) { const k = ((tl * .8 + i / nV) % 1); let x, y; if (k < .35) { x = 772; y = lerp(150, 40, k / .35); } else { x = lerp(772, 556, (k - .35) / .65); y = 40; }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.cy}"/>`; }
    // gauge (vacuum level)
    const gx = 470, gy = 52, gr = 36; s += `<circle cx="${gx}" cy="${gy}" r="${gr}" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    { const a0 = rad(150), a1 = rad(390); const [x0, y0] = P2(gx, gy, gr - 8, a0), [x1, y1] = P2(gx, gy, gr - 8, rad(270)), [x2, y2] = P2(gx, gy, gr - 8, a1);
      s += `<path d="M ${f(x0)} ${f(y0)} A ${gr - 8} ${gr - 8} 0 0 1 ${f(x1)} ${f(y1)}" fill="none" stroke="${C.red}" stroke-width="5"/><path d="M ${f(x1)} ${f(y1)} A ${gr - 8} ${gr - 8} 0 0 1 ${f(x2)} ${f(y2)}" fill="none" stroke="${C.grn}" stroke-width="5"/>`;
      const an = lerp(a0, a1, cl(v)); const [nx, ny] = P2(gx, gy, gr - 12, an); s += `<line x1="${gx}" y1="${gy}" x2="${f(nx)}" y2="${f(ny)}" stroke="${C.w}" stroke-width="4" stroke-linecap="round"/><circle cx="${gx}" cy="${gy}" r="5" fill="${C.w}"/>`; }
    if (mode === 'test') { // vacuum gun body under the gauge (grip + lever)
      s += `<path d="M ${gx + 34} 40 L 556 40" stroke="${C.steelD}" stroke-width="12"/><rect x="${gx - 26}" y="${gy + 30}" width="52" height="26" rx="8" fill="${C.steelD}"/>`;
      const sq = pt < 1.3 ? Math.abs(Math.sin(pt * 9)) : 0;
      s += `<path d="M ${gx - 18} ${gy + 56} L ${gx - 30} ${gy + 120} L ${gx - 6} ${gy + 120} L ${gx + 2} ${gy + 56} Z" fill="${C.steel}"/><path d="M ${gx + 10} ${gy + 56} L ${f(gx + 34 - 14 * sq)} ${gy + 112}" stroke="${C.yel}" stroke-width="9" stroke-linecap="round"/>`;
    } else s += T(gx - 48, gy + 6, 'VACUUM', { s: 15, c: C.dim, a: 'end' });
    // ---- verdict
    const L = Object.assign({ ok: ['VACUUMUL TRAGE MEMBRANA › TIJA COMANDĂ TURBINA', C.grn], torn: ['MEMBRANĂ SPARTĂ › NU ȚINE VACUUMUL', C.red],
      test: [pt < 1.3 ? 'TEST CU PISTOLUL DE VACUUM...' : 'VACUUMUL SCADE › CAPSULA E SPARTĂ', pt < 1.3 ? C.yel : C.red], fixed: ['RECONDIȚIONATĂ › ȚINE VACUUMUL', C.grn] }, P.labels || {})[mode];
    s += tag(457, 382, L[0], L[1], 'middle', 17);
    if (mode === 'fixed') s += check(CX + 120, 140, 18, C.grn, 7);
    if (leak && mode === 'torn') s += xmark(CX + 122, 140, 16, C.red, 7);
    return s;
  }

  // ---------- intake runner: deposits narrow the passage -> insufficient air flow (Ford Focus 2.0 diesel, 01.11.2026) ----------
  // phases (or P.modes): 'ok' free passage · 'clog' crust grows on the walls, little air gets through · 'clean' cleaned in the lab, flow restored
  function intakeFlow(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'clog', 'clean'])[ph] || 'ok';
    let s = ''; const X0 = 40, X1 = 760, YT = 128, YB = 292, MID = (YT + YB) / 2;
    const lev = mode === 'clog' ? lerp(.12, 1, eo(pt / 1.8)) : mode === 'clean' ? lerp(.35, 0, eo(pt / .9)) : .06;
    // runner walls + cylinder head port on the right
    s += `<rect x="${X0}" y="${YT - 14}" width="${X1 - X0}" height="${YB - YT + 28}" rx="10" fill="${C.body}" stroke="${C.cy}" stroke-width="6"/>`;
    s += `<rect x="${X1 - 6}" y="70" width="140" height="280" rx="16" fill="${C.body2}" stroke="${C.cy}" stroke-width="6"/>` + T(X1 + 64, 98, 'CILINDRI', { s: 15, c: C.dim, a: 'middle' });
    { const vy = MID + 8 * Math.sin(tl * 7); s += `<line x1="${X1 + 64}" y1="${f(vy - 70)}" x2="${X1 + 64}" y2="${f(vy + 20)}" stroke="${C.steel}" stroke-width="8"/><ellipse cx="${X1 + 64}" cy="${f(vy + 26)}" rx="34" ry="9" fill="${C.steel}"/>`; }
    // deposits (crust on both walls, irregular edge)
    const TH = 66 * lev;
    if (TH > 1) { const N = 36; let top = `M ${X0 + 4} ${YT - 8}`, bot = `M ${X0 + 4} ${YB + 8}`;
      for (let i = 0; i <= N; i++) { const x = lerp(X0 + 4, X1 - 4, i / N); const taper = .55 + .45 * Math.sin(Math.PI * cl((x - X0) / (X1 - X0)) * .9 + .25);
        const nT = 1 + .22 * Math.sin(i * 1.7) + .14 * Math.sin(i * 3.1 + 1), nB = 1 + .2 * Math.sin(i * 2.3 + 2) + .15 * Math.sin(i * 4.1);
        top += ` L ${f(x)} ${f(YT + TH * taper * nT)}`; bot += ` L ${f(x)} ${f(YB - TH * taper * nB)}`; }
      top += ` L ${X1 - 4} ${YT - 8} Z`; bot += ` L ${X1 - 4} ${YB + 8} Z`;
      s += `<path d="${top}" fill="#141414" stroke="#3A3A3A" stroke-width="2"/><path d="${bot}" fill="#141414" stroke="#3A3A3A" stroke-width="2"/>`;
      for (let i = 0; i < 26; i++) { const x = X0 + 30 + rnd(i) * (X1 - X0 - 60), up = i % 2; s += `<circle cx="${f(x)}" cy="${f(up ? YT + 6 + rnd(i + 5) * TH * .6 : YB - 6 - rnd(i + 5) * TH * .6)}" r="${f(3 + 3 * rnd(i + 9))}" fill="#2B2B2B"/>`; } }
    // air particles: fewer and slower when the passage narrows
    const free = 1 - lev * .8, n = Math.round(4 + 14 * free), sp = .25 + .5 * free;
    for (let i = 0; i < n; i++) { const k = ((tl * sp + i / n + rnd(i) * .05) % 1); const x = lerp(X0 + 10, X1 + 50, k);
      const half = (YB - YT) / 2 - TH * .8 - 10; const y = MID + (rnd(i + 3) * 2 - 1) * Math.max(8, half) * .85 + 4 * Math.sin(k * 12 + i);
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="7" fill="${C.cy}" opacity=".9"/>`; }
    s += ARW(X0 - 30, MID, X0 + 50, MID, C.cy, 6, 18) + T(X0, YT - 30, 'AER', { s: 17, c: C.cy });
    // flow meter (top)
    const fl = 1 - lev * .78; const bx = 250, bw = 420; s += T(bx - 14, 52, 'FLOW', { s: 17, c: C.dim, a: 'end' });
    s += `<rect x="${bx}" y="34" width="${bw}" height="24" rx="8" fill="${C.body2}" stroke="${C.cyD}" stroke-width="3"/><rect x="${bx + 3}" y="37" width="${f((bw - 6) * fl)}" height="18" rx="6" fill="${fl < .5 ? C.red : C.grn}"/>`;
    s += T(bx + bw + 14, 52, fl < .5 ? 'INSUFICIENT' : 'CORECT', { s: 16, c: fl < .5 ? C.red : C.grn });
    if (mode === 'clog' && lev > .6) s += tag(400, MID - TH - 26 > YT ? MID : MID, 'DEPUNERI MASIVE', C.red, 'middle', 16, cl((lev - .6) / .2));
    const L = Object.assign({ ok: ['FLOW CORECT: AERUL INTRĂ LIBER', C.grn], clog: ['FLOW INSUFICIENT: ADMISIE COLMATATĂ', C.red], clean: ['CURĂȚAT ÎN LABORATOR: FLOW REFĂCUT', C.grn] }, P.labels || {})[mode];
    s += tag(457, 372, L[0], L[1], 'middle', 18);
    s += T(457, 420, P.cap || 'GALERIA DE ADMISIE · SECȚIUNE', { s: 15, c: C.dim, a: 'middle' });
    return s;
  }

  // ---------- timing belt drive with the water pump on the belt: pump seal leaks coolant -> complete kit (belt + water pump + rollers) (Audi Q5 2.0 TDI, 01.11.2026) ----------
  // phases (or P.modes): 'drive' the belt also drives the water pump · 'leak' coolant leaks at the water pump · 'kit' complete kit replaced (new parts green)
  function timingKit(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['drive', 'leak', 'kit'])[ph] || 'drive';
    let s = ''; const kit = mode === 'kit', leak = mode === 'leak';
    const PU = [[230, 112, 64, 'cam'], [560, 98, 50, 'hp'], [722, 212, 44, 'wp'], [602, 330, 24, 'idl'], [420, 330, 44, 'crk'], [300, 258, 28, 'ten']];
    const isNew = k => kit && (k === 'wp' || k === 'idl' || k === 'ten');
    // belt path: outer tangents between consecutive pulleys (clockwise on screen)
    const n = PU.length, A = [], B = [];
    for (let i = 0; i < n; i++) { const [x1, y1, r1] = PU[i], [x2, y2, r2] = PU[(i + 1) % n]; const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L;
      const sf = (r1 - r2) / L, cf = Math.sqrt(1 - sf * sf); const nx = uy * cf + ux * sf, ny = -ux * cf + uy * sf;
      B[i] = [x1 + r1 * nx, y1 + r1 * ny]; A[(i + 1) % n] = [x2 + r2 * nx, y2 + r2 * ny]; }
    let d = `M ${f(B[0][0])} ${f(B[0][1])}`;
    for (let k = 1; k <= n; k++) { const i = k % n; const [cx, cy, r] = PU[i]; d += ` L ${f(A[i][0])} ${f(A[i][1])}`;
      const ta = Math.atan2(A[i][1] - cy, A[i][0] - cx), tb = Math.atan2(B[i][1] - cy, B[i][0] - cx); let dl = tb - ta; while (dl < 0) dl += 2 * Math.PI;
      d += ` A ${r} ${r} 0 ${dl > Math.PI ? 1 : 0} 1 ${f(B[i][0])} ${f(B[i][1])}`; }
    s += `<path d="${d} Z" fill="none" stroke="${kit ? 'rgba(74,222,128,.45)' : 'rgba(98,216,255,.45)'}" stroke-width="26" stroke-linejoin="round"/>`;
    s += `<path d="${d} Z" fill="none" stroke="${kit ? '#14532D' : '#1E2630'}" stroke-width="18" stroke-linejoin="round"/>`;
    s += `<path d="${d} Z" fill="none" stroke="${kit ? C.grn : '#8FA3B8'}" stroke-width="6" stroke-dasharray="8 8" stroke-dashoffset="${f(-tl * 90)}"/>`;
    // pulleys (spokes rotate with the belt)
    PU.forEach(([cx, cy, r, k]) => { const nw = isNew(k), bad = leak && k === 'wp'; const col = bad ? C.red : nw ? C.grn : C.cy;
      const pulse = bad ? 1 + .05 * Math.sin(tl * 8) : 1; const ang = tl * 9000 / r;
      s += `<g transform="translate(${cx} ${cy}) scale(${f(pulse)})"><circle r="${r - 6}" fill="${C.body}" stroke="${col}" stroke-width="5"/>`;
      for (let j = 0; j < 4; j++) { const a = rad(ang + j * 90); s += `<line x1="0" y1="0" x2="${f(Math.cos(a) * (r - 12))}" y2="${f(Math.sin(a) * (r - 12))}" stroke="${col}" stroke-width="4" opacity=".75"/>`; }
      s += `<circle r="7" fill="${C.steel}"/></g>`;
      if (nw) s += `<circle cx="${cx + r * .72}" cy="${cy - r * .72}" r="14" fill="${C.grn}"/>` + check(cx + r * .72, cy - r * .72, 7, '#fff', 4); });
    // labels
    s += T(144, 118, 'AX CU CAME', { s: 14, c: C.dim, a: 'end' }) + T(560, 34, 'POMPĂ INJECȚIE', { s: 14, c: C.dim, a: 'middle' });
    s += T(780, 206, 'POMPĂ', { s: 15, c: leak ? C.red : kit ? C.grn : C.w }) + T(780, 228, 'DE APĂ', { s: 15, c: leak ? C.red : kit ? C.grn : C.w });
    s += T(602, 380, 'ROLĂ', { s: 14, c: kit ? C.grn : C.dim, a: 'middle' }) + T(420, 394, 'ARBORE COTIT', { s: 14, c: C.dim, a: 'middle' }) + T(262, 306, 'ÎNTINZĂTOR', { s: 14, c: kit ? C.grn : C.dim, a: 'end' });
    s += T(110, 380, kit ? 'CUREA NOUĂ' : 'CUREA DE DISTRIBUȚIE', { s: 14, c: kit ? C.grn : C.dim });
    // coolant leak at the water pump (VAG coolant: pink)
    if (leak) { for (let i = 0; i < 4; i++) { const k = ((pt * .9 + i / 4) % 1); s += drop(706 + (i % 2) * 22, lerp(262, 392, k), 9, '#F472B6', 1 - k * .6); }
      s += glowC(722, 212, 58 + 6 * Math.sin(tl * 8), C.red, .16); }
    const L = Object.assign({ drive: ['CUREAUA ANTRENEAZĂ ȘI POMPA DE APĂ', C.cy], leak: ['PIERDERE DE ANTIGEL LA POMPA DE APĂ', C.red], kit: ['KIT COMPLET: CUREA · POMPĂ DE APĂ · ROLE', C.grn] }, P.labels || {})[mode];
    s += tag(470, 205, L[0], L[1], 'middle', 16, cl(pt / .25));
    return s;
  }

  // ---------- combustion-leak test on the cylinder head (substanță de contrast): exhaust gases in the coolant turn the fluid from blue to yellow (Mazda 2.2 diesel, 01.11.2026) ----------
  // phases (or P.modes): 'test' the pump draws the air above the coolant through the contrast fluid (blue) · 'positive' combustion gas leaks into the coolant, the fluid turns yellow
  function combustionTest(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['test', 'positive'])[ph] || 'test';
    const pos = mode === 'positive', k = pos ? eo(pt / .8) : 0; let s = '';
    const hx = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const B1 = hx('#3B82F6'), Y1 = hx('#FACC15');
    const fc = `rgb(${B1.map((v, i) => Math.round(lerp(v, Y1[i], k))).join(',')})`;
    // legend
    s += `<rect x="40" y="22" width="18" height="18" rx="4" fill="#3B82F6"/>` + T(66, 37, 'ALBASTRU: ANTIGEL CURAT', { s: 14, c: pos ? C.dim : C.w });
    s += `<rect x="40" y="48" width="18" height="18" rx="4" fill="#FACC15"/>` + T(66, 63, 'GALBEN: GAZE DE ARDERE', { s: 14, c: pos && k > .7 ? C.yel : C.dim });
    // cylinder head + block
    const HX0 = 90, HX1 = 420, HY0 = 96, HY1 = 196, BY1 = 362, cool = 'rgba(98,216,255,.30)';
    s += `<rect x="${HX0}" y="${HY0}" width="${HX1 - HX0}" height="${HY1 - HY0}" rx="12" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    s += `<rect x="${HX0}" y="${HY1 + 6}" width="${HX1 - HX0}" height="${BY1 - HY1 - 6}" rx="12" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    [[106, 110, 50, 74], [354, 110, 50, 74], [106, 216, 50, 132], [354, 216, 50, 132]].forEach(([x, y, w, h]) => { s += `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="10" fill="${cool}" stroke="${C.cyD}" stroke-width="2"/>`; });
    s += `<rect x="176" y="${HY1 + 8}" width="158" height="${BY1 - HY1 - 18}" fill="${C.bg}" stroke="${C.steelD}" stroke-width="3"/>`;
    const py = 250 + 30 * Math.sin(tl * 5); s += `<rect x="182" y="${f(py)}" width="146" height="58" rx="6" fill="${C.steelD}" stroke="${C.steel}" stroke-width="3"/>`;
    s += `<path d="M 186 ${HY1} Q 255 ${HY1 - 56} 324 ${HY1} Z" fill="${C.bg}" stroke="${C.steelD}" stroke-width="3"/>`;
    const fl = .6 + .4 * Math.sin(tl * 11); s += glowC(255, HY1 - 16, 26 * fl, C.org, .55) + glowC(255, HY1 - 16, 13 * fl, C.yel, .7);
    s += `<rect x="247" y="${HY0 - 24}" width="16" height="66" rx="5" fill="${C.steel}"/>`;
    s += `<line x1="${HX0}" y1="${HY1 + 3}" x2="${HX1}" y2="${HY1 + 3}" stroke="${pos ? C.red : C.yel}" stroke-width="5"/>`;
    s += T(170, 88, 'CHIULASĂ', { s: 14, c: C.dim, a: 'middle' }) + T(255, 386, 'BLOC MOTOR', { s: 14, c: C.dim, a: 'middle' }) + T(131, 386, 'ANTIGEL', { s: 13, c: C.cy, a: 'middle' });
    if (pos) { // combustion gas escapes from the chamber into the coolant jacket and rises
      for (let i = 0; i < 8; i++) { const q = ((tl * .8 + i / 8) % 1); let x, y;
        if (q < .3) { x = lerp(320, 362, q / .3); y = lerp(HY1 - 6, HY1 - 2, q / .3); } else { x = 364 + 32 * rnd(i) + 4 * Math.sin(q * 10 + i); y = lerp(HY1 - 8, HY0 + 18, (q - .3) / .7); }
        s += `<circle cx="${f(x)}" cy="${f(y)}" r="6" fill="${C.org}" opacity=".95"/>`; }
      s += `<circle cx="352" cy="${HY1 + 3}" r="14" fill="${C.red}"/>` + T(352, HY1 + 11, '!', { s: 22, a: 'middle', c: '#fff' }); }
    // hose: coolant jacket -> expansion tank
    s += `<path d="M 404 286 L 474 286 L 474 330 L 560 330" fill="none" stroke="${C.steelD}" stroke-width="12" stroke-linejoin="round"/>`;
    if (pos) for (let i = 0; i < 4; i++) { const q = ((tl * .7 + i / 4) % 1); let x, y; if (q < .35) { x = lerp(404, 474, q / .35); y = 286; } else if (q < .55) { x = 474; y = lerp(286, 330, (q - .35) / .2); } else { x = lerp(474, 560, (q - .55) / .45); y = 330; }
      s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.org}"/>`; }
    // expansion tank
    const TX0 = 560, TX1 = 780, TY0 = 246, TY1 = 362;
    s += `<rect x="${TX0}" y="${TY0}" width="${TX1 - TX0}" height="${TY1 - TY0}" rx="22" fill="${C.body}" stroke="${C.cy}" stroke-width="5"/><rect x="${TX0 + 5}" y="${TY0 + 46}" width="${TX1 - TX0 - 10}" height="${TY1 - TY0 - 51}" rx="16" fill="${cool}"/>`;
    s += T((TX0 + TX1) / 2, 386, 'VAS DE EXPANSIUNE', { s: 14, c: C.dim, a: 'middle' });
    // tester: glass tube with the contrast fluid, on the tank neck
    const GX0 = 640, GX1 = 700, GY0 = 74, GY1 = 246;
    s += `<rect x="${GX0}" y="${GY0}" width="${GX1 - GX0}" height="${GY1 - GY0}" rx="14" fill="rgba(234,246,255,.08)" stroke="${pos && k > .7 ? C.yel : C.w}" stroke-width="4"/>`;
    s += `<rect x="${GX0 + 6}" y="${GY0 + 50}" width="${GX1 - GX0 - 12}" height="${GY1 - GY0 - 56}" rx="10" fill="${fc}" opacity=".92"/>`;
    for (let i = 0; i < 6; i++) { const q = ((tl * .9 + i / 6) % 1); s += `<circle cx="${f(GX0 + 16 + (i % 3) * 14 + 3 * Math.sin(q * 9 + i))}" cy="${f(lerp(GY1 - 12, GY0 + 58, q))}" r="5" fill="#fff" opacity=".7"/>`; }
    s += `<path d="M ${GX1 - 12} ${GY0 + 6} L ${GX1 - 12} 50 L 756 50" fill="none" stroke="${C.steelD}" stroke-width="7" stroke-linejoin="round"/>`;
    const sq = 1 + .12 * Math.sin(tl * 6); s += `<ellipse cx="804" cy="50" rx="${f(40 * sq)}" ry="${f(25 / sq)}" fill="${C.steelD}" stroke="${C.steel}" stroke-width="3"/>` + T(804, 100, 'POMPĂ', { s: 13, c: C.dim, a: 'middle' });
    s += T(GX0 - 14, 136, 'SUBSTANȚĂ', { s: 15, c: C.w, a: 'end' }) + T(GX0 - 14, 158, 'DE CONTRAST', { s: 15, c: C.w, a: 'end' });
    if (pos && k > .7) s += `<rect x="${GX0 - 8}" y="${GY0 - 8}" width="${GX1 - GX0 + 16}" height="${GY1 - GY0 + 16}" rx="18" fill="none" stroke="${C.red}" stroke-width="4" opacity="${f(.6 + .4 * Math.sin(tl * 8))}"/>`;
    const L = pos ? (k > .7 ? ['REZULTAT POZITIV: GAZE DE ARDERE ÎN ANTIGEL', C.red] : ['SUBSTANȚA ÎȘI SCHIMBĂ CULOAREA...', C.yel]) : ['TEST: AERUL DIN VAS TRECE PRIN SUBSTANȚĂ', C.cy];
    s += tag(457, 418, L[0], L[1], 'middle', 16);
    return s;
  }


  // ---------- vlog „Pompa de înaltă a făcut pilitură” (08.11.2026) ----------
  // shared: polyline sampler + pipe + metal flake + status badges
  const PL = pts => { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
    return k => { let d = cl(k) * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const q = L[i] ? d / L[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)]; } d -= L[i]; } }; };
  const PIPE = (pts, edge, w = 12, core = C.body2) => { const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
    return `<path d="${d}" fill="none" stroke="${edge}" stroke-width="${w + 8}" stroke-linejoin="round" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${core}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`; };
  const FLAKE = (x, y, r, k, op = 1) => `<path d="M ${f(x)} ${f(y - r)} L ${f(x + r * .85)} ${f(y + r * .6)} L ${f(x - r * .7)} ${f(y + r * .75)} Z" fill="#E8EEF4" stroke="${C.red}" stroke-width="2" opacity="${f(op)}" transform="rotate(${f(k)} ${f(x)} ${f(y)})"/>`;
  const BADGE = (x, y, kind) => kind === 'bad' ? `<circle cx="${f(x)}" cy="${f(y)}" r="16" fill="${C.red}"/>` + T(x, y + 7, '!', { s: 22, a: 'middle', c: '#fff' })
    : kind === 'ok' ? `<circle cx="${f(x)}" cy="${f(y)}" r="16" fill="${C.grn}"/>` + check(x, y, 8, '#fff', 4)
    : kind === 'q' ? `<circle cx="${f(x)}" cy="${f(y)}" r="16" fill="${C.yel}"/>` + T(x, y + 7, '?', { s: 22, a: 'middle', c: '#0B0F14' }) : '';
  const stOf = (ph, P, def) => typeof ph === 'string' ? ph : ((P.states || [])[ph] || def);

  // 47) filingsSpread: the whole fuel system (tank + low-pressure pump, filter, HP pump, rail + regulator, injectors);
  // states: ok | pump (the HP pump makes filings) | rail | inj | hp (the whole HP system comes off) | reg (regulator: destroyed or saved?) |
  //         lp (filings in the low-pressure side too) | hpnew (HP reconditioned, LP not cleaned) | again (filings from the tank destroy it again) | clean
  function filingsSpread(tl, ph, pt, P, tA) {
    const st = stOf(ph, P, 'ok'); let s = '';
    const A = [[100, 292], [100, 214], [270, 214]], B = [[300, 140], [300, 104], [450, 104], [450, 172]], Cc = [[510, 172], [510, 72], [580, 72]], R = [[580, 72], [866, 72]];
    const pA = PL(A), pB = PL(B), pC = PL(Cc), pR = PL(R); const injX = [636, 706, 776, 846];
    const again = st === 'again';
    const pumpBad = ['pump', 'rail', 'inj', 'hp', 'reg', 'lp'].includes(st) || (again && pt > 1.5);
    const railBad = ['rail', 'inj', 'hp', 'reg', 'lp'].includes(st) || (again && pt > 2.1);
    const injBad = ['inj', 'hp', 'reg', 'lp'].includes(st) || (again && pt > 2.7);
    const lpBad = ['lp', 'hpnew', 'again'].includes(st);
    const fresh = st === 'clean' || st === 'hpnew' || again; const lpOk = st === 'clean';
    const cHP = bad => bad ? C.red : fresh ? C.grn : C.cy;
    const cLP = lpBad ? C.red : lpOk ? C.grn : C.cy;
    const edge = c => c === C.red ? 'rgba(255,75,75,.55)' : c === C.grn ? 'rgba(74,222,128,.5)' : C.cyD;
    const pulse = v => f(.55 + .45 * Math.sin(tl * 7 + v));
    // zones (dashed): high pressure / low pressure
    const zone = (x, y, w, h, col, op) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="22" fill="none" stroke="${col}" stroke-width="4" stroke-dasharray="14 10" opacity="${op}"/>`;
    const hpZ = st === 'hp' ? [C.red, pulse(0)] : st === 'lp' ? [C.red, .4] : st === 'clean' || st === 'hpnew' ? [C.grn, .9] : again && pt > 2.7 ? [C.red, pulse(0)] : again ? [C.grn, .8] : null;
    const lpZ = st === 'lp' || st === 'hpnew' || again ? [C.red, pulse(1)] : st === 'clean' ? [C.grn, .9] : null;
    if (hpZ) s += zone(404, 24, 506, 330, hpZ[0], hpZ[1]);
    if (lpZ) s += zone(16, 88, 336, 334, lpZ[0], lpZ[1]);
    // pipes
    s += PIPE(A, edge(cLP)) + PIPE(B, edge(cLP)) + PIPE(Cc, edge(cHP(pumpBad)));
    // tank with the low-pressure pump inside
    s += `<rect x="28" y="252" width="200" height="120" rx="16" fill="${C.body}" stroke="${cLP}" stroke-width="5"/><rect x="34" y="290" width="188" height="76" rx="11" fill="${C.oil}" opacity=".5"/>`;
    s += `<rect x="74" y="284" width="52" height="64" rx="10" fill="${C.body2}" stroke="${cLP}" stroke-width="4"/>`;
    for (let i = 0; i < 4; i++) { const a = tl * 7 + i * Math.PI / 2; const [x2, y2] = P2(100, 316, 17, a); s += `<line x1="100" y1="316" x2="${f(x2)}" y2="${f(y2)}" stroke="${cLP}" stroke-width="4" stroke-linecap="round"/>`; }
    s += T(128, 394, 'REZERVOR', { s: 15, c: lpBad ? C.red : C.dim, a: 'middle' }) + T(128, 413, 'POMPA DE JOASĂ', { s: 15, c: lpBad ? C.red : C.dim, a: 'middle' });
    // filter
    s += `<rect x="270" y="140" width="60" height="142" rx="14" fill="${C.body}" stroke="${cLP}" stroke-width="5"/>`;
    for (let i = 0; i < 5; i++) s += `<line x1="${282 + i * 9}" y1="158" x2="${282 + i * 9}" y2="264" stroke="${lpBad ? '#9A6B3A' : '#D9C79A'}" stroke-width="3"/>`;
    s += T(300, 304, 'FILTRU', { s: 15, c: lpBad ? C.red : C.dim, a: 'middle' });
    // HP pump (piston), shakes + sparks while it makes filings
    const pc = cHP(pumpBad); const sh = pumpBad && (st === 'pump' || again) ? (rnd(Math.floor(tl * 22)) - .5) * 5 : 0;
    s += `<g transform="translate(${f(sh)} 0)"><rect x="420" y="172" width="120" height="128" rx="14" fill="${C.body}" stroke="${pc}" stroke-width="5"/>`;
    const py = 214 + 20 * Math.sin(tl * 7); s += `<rect x="458" y="${f(py)}" width="44" height="58" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/><rect x="472" y="${f(py - 34)}" width="16" height="36" fill="${C.steelD}"/>`;
    if (pumpBad && (st === 'pump' || again)) for (let i = 0; i < 3; i++) s += spark(458 + rnd(i * 3 + Math.floor(tl * 9)) * 44, py + rnd(i * 5 + Math.floor(tl * 9)) * 56, tl * 6 + i, C.yel, 6, 14);
    s += '</g>' + T(480, 322, 'POMPA DE', { s: 15, c: pumpBad ? C.red : C.dim, a: 'middle' }) + T(480, 341, 'ÎNALTĂ PRESIUNE', { s: 15, c: pumpBad ? C.red : C.dim, a: 'middle' });
    // rail + regulator
    const rc = cHP(railBad); s += `<rect x="580" y="52" width="292" height="40" rx="20" fill="${C.body2}" stroke="${rc}" stroke-width="5"/>`;
    s += T(726, 38, 'RAMPA COMUNĂ', { s: 15, c: railBad ? C.red : C.dim, a: 'middle' });
    const regQ = st === 'reg'; const gc = regQ ? C.yel : rc;
    s += `<rect x="872" y="56" width="34" height="32" rx="6" fill="${regQ ? 'rgba(255,210,31,.25)' : C.body}" stroke="${gc}" stroke-width="${regQ ? 5 : 4}"/>` + (regQ ? '' : T(889, 44, 'REG.', { s: 12, c: C.dim, a: 'middle' }));
    // injectors (spray while healthy)
    const ic = cHP(injBad);
    injX.forEach((x, i) => { s += `<rect x="${x - 12}" y="92" width="24" height="84" rx="6" fill="${C.steelD}" stroke="${ic}" stroke-width="3"/><path d="M ${x - 7} 176 L ${x + 7} 176 L ${x} 192 Z" fill="${C.steel}"/>`;
      if (injBad) s += xmark(x, 206, 9, C.red, 5);
      else { const cyc = (tl * 2.4 + i * .25) % 1; if (cyc < .4) { const k = cyc / .4; for (let j = 0; j < 3; j++) s += `<circle cx="${f(x + (j - 1) * 9 * k)}" cy="${f(196 + 22 * k)}" r="${f(3.4 * (1 - k * .4))}" fill="#A5E9FF" opacity=".85"/>`; } } });
    s += T(741, 236, 'INJECTOARE', { s: 15, c: injBad ? C.red : C.dim, a: 'middle' });
    // fuel flow
    const sp = again ? .8 : 1;
    for (let i = 0; i < 5; i++) { const [x, y] = pA((tl * .55 * sp + i / 5) % 1); s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".8"/>`; }
    for (let i = 0; i < 6; i++) { const [x, y] = pB((tl * .5 * sp + i / 6) % 1); s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".8"/>`; }
    for (let i = 0; i < 6; i++) { const k = (tl * .7 * sp + i / 6) % 1; const [x, y] = k < .4 ? pC(k / .4) : pR((k - .4) / .6); s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".8"/>`; }
    // filings
    const inRail = n => { let o = ''; for (let i = 0; i < n; i++) o += FLAKE(596 + rnd(i + 40) * 262, 62 + rnd(i + 70) * 20, 6, rnd(i) * 360 + tl * 20 * (rnd(i + 5) - .5)); return o; };
    const inInj = () => { let o = ''; injX.forEach((x, j) => { for (let i = 0; i < 2; i++) o += FLAKE(x + (i ? 4 : -4), 118 + i * 30 + rnd(j * 3 + i) * 10, 5, rnd(j + i * 7) * 360); }); return o; };
    const inLP = () => { let o = ''; for (let i = 0; i < 9; i++) o += FLAKE(46 + rnd(i + 90) * 168, 352 + rnd(i + 120) * 12, 6, rnd(i + 3) * 360 + tl * 15);
      [[100, 250], [100, 228], [160, 214], [220, 214], [300, 120], [370, 104], [420, 104], [450, 140]].forEach(([x, y], i) => { o += FLAKE(x + Math.sin(tl * 2 + i) * 2, y, 5.5, rnd(i + 11) * 360 + tl * 30); }); return o; };
    if (st === 'pump') { for (let i = 0; i < 5; i++) s += FLAKE(452 + rnd(i * 7 + Math.floor(tl * 6)) * 56, 190 + rnd(i * 3 + Math.floor(tl * 6)) * 90, 6, tl * 200 + i * 60);
      for (let i = 0; i < 4; i++) { const k = (tl * .6 + i / 4) % 1; const [x, y] = pC(k); s += FLAKE(x, y, 6.5, k * 540); } }
    if (st === 'rail') { for (let i = 0; i < 6; i++) { const k = (tl * .6 + i / 6) % 1; const [x, y] = k < .4 ? pC(k / .4) : pR((k - .4) / .6 * (.3 + .7 * rnd(i))); s += FLAKE(x, y, 6.5, k * 540); }
      s += inRail(Math.min(14, Math.floor(pt * 6))); }
    if (st === 'inj') { s += inRail(14); for (let i = 0; i < 6; i++) { const k = (tl * .7 + i / 6) % 1; const x = injX[i % 4]; s += FLAKE(x, lerp(80, 186, k), 6, k * 400); } s += inInj(); }
    if (['hp', 'reg', 'lp'].includes(st)) s += inRail(14) + inInj();
    if (st === 'lp' || st === 'hpnew') s += inLP();
    if (again) { let o = ''; for (let i = 0; i < 7; i++) { const k = (tl * .5 + i / 7) % 1; const [x, y] = k < .3 ? pA(k / .3) : k < .65 ? pB((k - .3) / .35) : (pt > 1.5 ? (k < .8 ? pC((k - .65) / .15) : pR((k - .8) / .2)) : pB(1)); o += FLAKE(x, y, 6.5, k * 600); }
      s += o + inLP(); if (pt > 2.1) s += inRail(Math.min(14, Math.floor((pt - 2.1) * 8))); if (pt > 2.7) s += inInj(); }
    // badges
    if (st === 'clean') [[208, 262], [318, 150], [528, 182], [860, 52], [884, 142]].forEach(([x, y]) => { s += BADGE(x, y, 'ok'); });
    if (st === 'hpnew' || (again && pt <= 1.5)) [[528, 182], [860, 52], [884, 142]].forEach(([x, y]) => { s += BADGE(x, y, 'ok'); });
    if (pumpBad) s += BADGE(528, 182, 'bad'); if (railBad) s += BADGE(860, 52, 'bad'); if (injBad) s += BADGE(884, 142, 'bad');
    if (lpBad) s += BADGE(208, 262, 'bad') + BADGE(318, 150, 'bad');
    if (regQ) s += BADGE(889, 32, 'q') + tag(741, 270, P.regTxt || 'DISTRUS SAU SALVAT?', C.yel, 'middle', 16);
    // zone tags + headline
    if (hpZ) s += tag(657, 380, st === 'clean' || st === 'hpnew' || (again && pt <= 2.7) ? (P.hpOkTxt || 'ÎNALTĂ PRESIUNE · RECONDIȚIONAT') : (again ? (P.againTxt || 'DISTRUS DIN NOU!') : (P.hpTxt || 'TOT SISTEMUL DE ÎNALTĂ PRESIUNE')), hpZ[0], 'middle', 16);
    if (lpZ) s += tag(184, 70, st === 'clean' ? (P.lpOkTxt || 'JOASĂ PRESIUNE · CURĂȚAT') : (P.lpTxt || 'JOASĂ PRESIUNE · PILITURĂ'), lpZ[0], 'middle', 16);
    if (!P.noHead) { const H = Object.assign({ ok: ['CIRCUITUL DE MOTORINĂ', C.cy], pump: ['POMPA FACE PILITURĂ', C.red], rail: ['PILITURA PLEACĂ ÎN RAMPĂ', C.red], inj: ['PILITURA AJUNGE ÎN INJECTOARE', C.red],
      hp: ['SE DEMONTEAZĂ TOT SISTEMUL', C.red], reg: ['REGULATORUL: DE VERIFICAT', C.yel], lp: ['PILITURĂ ȘI ÎN JOASĂ PRESIUNE', C.red], hpnew: ['JOASĂ PRESIUNE NECURĂȚATĂ', C.org],
      again: [pt > 2.7 ? 'SISTEMUL, DISTRUS DIN NOU' : 'PILITURA PLEACĂ DIN REZERVOR', C.red], clean: ['TOT SISTEMUL CURĂȚAT', C.grn] }, P.heads || {})[st];
      if (H && !lpZ) s += tag(16, 22, H[0], H[1], 'start', 17); }
    // focus (12.12.2026, pilot „Ai schimbat pompa. Pilitura a rămas”): P.focus = [[t, 'tank'|'pipes'|'filter'|'pump'|'rail'|'inj'|'all', dur?]] (absolute seconds):
    // the part he names gets a pulsing yellow frame, so the list „rezervor, conducte, injectoare” lights up on his words
    if (P.focus && tA != null) { let F = null; for (const q of P.focus) if (tA >= q[0] && tA < q[0] + (q[2] ?? .9)) F = q;
      if (F) { const k = tA - F[0], pop = 1 + .16 * Math.exp(-k * 14), pu = f(.75 + .25 * Math.sin(k * 16));
        const BX = { tank: [18, 242, 220, 184], filter: [256, 128, 88, 186], pump: [408, 160, 144, 190], rail: [570, 22, 344, 78], inj: [614, 84, 254, 162] };
        const box = ([x, y, w, h]) => { const cx = x + w / 2, cy = y + h / 2, W = w * pop, Hh = h * pop;
          return `<rect x="${f(cx - W / 2)}" y="${f(cy - Hh / 2)}" width="${f(W)}" height="${f(Hh)}" rx="18" fill="rgba(255,210,31,.14)" stroke="rgba(255,210,31,.35)" stroke-width="14"/>` +
            `<rect x="${f(cx - W / 2)}" y="${f(cy - Hh / 2)}" width="${f(W)}" height="${f(Hh)}" rx="18" fill="none" stroke="${C.yel}" stroke-width="5" opacity="${pu}"/>`; };
        const pipes = () => [A, B, Cc].map(pts => { const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
          return `<path d="${d}" fill="none" stroke="rgba(255,210,31,.4)" stroke-width="${f(30 * pop)}" stroke-linejoin="round" stroke-linecap="round"/><path d="${d}" fill="none" stroke="${C.yel}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" opacity="${pu}"/>`; }).join('');
        const keys = F[1] === 'all' ? ['tank', 'filter', 'pump', 'rail', 'inj', 'pipes'] : [F[1]];
        keys.forEach(kk => { s += kk === 'pipes' ? pipes() : (BX[kk] ? box(BX[kk]) : ''); }); } }
    return s;
  }

  // 48) pumpLube: HP pump element in section (piston in its barrel, fuel film between them) + zoom on the contact surface;
  // states: ok | dry (insufficient lubrication) | air (no priming: seconds without fuel) | water (water in the fuel) | metal (metal on metal) | flakes | spread (filings to rail + injectors)
  function pumpLube(tl, ph, pt, P) {
    const st = stOf(ph, P, 'ok'); let s = '';
    const metal = ['metal', 'flakes', 'spread'].includes(st);
    const col = st === 'ok' ? C.grn : metal ? C.red : C.org;
    const film = st === 'ok' ? 1 : st === 'dry' ? lerp(1, .32, eo(pt / 1.0)) : st === 'air' ? .55 : st === 'water' ? .75 : 0;
    // inlet pipe (fuel + air / water) and outlet to the rail
    const IN = [[30, 232], [392, 232]], OUT = [[460, 96], [460, 56], [662, 56]]; const pIn = PL(IN), pOut = PL(OUT);
    s += PIPE(IN, C.cyD) + PIPE(OUT, metal ? 'rgba(255,75,75,.5)' : C.cyD);
    s += T(120, 210, st === 'water' ? 'MOTORINĂ + APĂ' : st === 'air' ? 'AER, NU MOTORINĂ' : 'MOTORINĂ', { s: 15, c: st === 'water' ? '#62D8FF' : st === 'air' ? C.org : C.dim, a: 'middle' });
    for (let i = 0; i < 7; i++) { const k = (tl * .5 + i / 7) % 1; const [x, y] = pIn(k);
      if (st === 'air' && i % 3 !== 0) s += `<circle cx="${f(x)}" cy="${f(y)}" r="5.5" fill="none" stroke="#fff" stroke-width="2.5" opacity=".9"/>`;
      else if (st === 'water' && i % 2 === 0) s += drop(x, y + 3, 6.5, '#3FA9F5', 1);
      else s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".85"/>`; }
    // housing + bore
    s += `<rect x="300" y="72" width="300" height="290" rx="20" fill="${C.body}" stroke="${col}" stroke-width="5"/><rect x="392" y="96" width="136" height="256" rx="6" fill="#06101E" stroke="${C.steelD}" stroke-width="3"/>`;
    // film in the two gaps (exaggerated)
    const gap = (x0) => { let o = ''; const n = 16; for (let i = 0; i < n; i++) { const y0 = 100 + i * 15.6; const keep = film >= 1 || rnd(i + x0) < film; if (!keep) continue;
        o += `<rect x="${x0}" y="${f(y0)}" width="14" height="14.6" fill="#7FD3FF" opacity="${f(.25 + .55 * film)}"/>`; }
      if (st === 'air') for (let i = 0; i < 5; i++) { const y = 346 - ((tl * 60 + rnd(i + x0) * 250) % 248); o += `<circle cx="${x0 + 7}" cy="${f(y)}" r="${f(3 + rnd(i) * 2.5)}" fill="none" stroke="#fff" stroke-width="2"/>`; }
      if (st === 'water') for (let i = 0; i < 4; i++) { const y = 110 + ((tl * 40 + rnd(i + x0 * 3) * 230) % 230); o += drop(x0 + 7, y, 5, '#3FA9F5', .95); }
      return o; };
    s += gap(394) + gap(512);
    // piston (shakes when it runs dry)
    const yt = 128 + 36 * (1 - Math.cos(tl * 5.5)) / 2; const sh = metal ? (rnd(Math.floor(tl * 24)) - .5) * 4 : 0;
    s += `<g transform="translate(${f(sh)} 0)"><rect x="408" y="${f(yt)}" width="104" height="238" rx="6" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/>`;
    if (metal) for (let i = 0; i < 6; i++) { const y = yt + 18 + i * 34; s += `<line x1="${414 + (i % 2) * 40}" y1="${f(y)}" x2="${454 + (i % 2) * 40}" y2="${f(y + 10)}" stroke="#6B7C8F" stroke-width="2"/>`; }
    s += '</g>';
    // cam + roller under the piston
    s += `<circle cx="460" cy="${f(yt + 246)}" r="11" fill="${C.steelD}"/>`;
    const ca = tl * 5.5; s += `<ellipse cx="460" cy="404" rx="30" ry="22" fill="${C.body2}" stroke="${C.steelD}" stroke-width="3" transform="rotate(${f(ca * 57.3)} 460 404)"/>`;
    s += T(250, 300, 'PISTON', { s: 14, c: C.dim, a: 'end' }) + `<line x1="256" y1="295" x2="404" y2="${f(yt + 60)}" stroke="${C.dim}" stroke-width="2"/>`;
    s += T(250, 340, 'CILINDRU', { s: 14, c: C.dim, a: 'end' }) + `<line x1="256" y1="335" x2="392" y2="335" stroke="${C.dim}" stroke-width="2"/>`;
    // contact sparks + flakes
    if (metal) for (let i = 0; i < 3; i++) { const side = rnd(i + Math.floor(tl * 7)) < .5 ? 402 : 518; const y = 120 + rnd(i * 5 + Math.floor(tl * 7)) * 220; s += spark(side, y, tl * 6 + i, i % 2 ? C.yel : C.org, 6, 14); }
    if (st === 'flakes' || st === 'spread') for (let i = 0; i < 6; i++) { const k = (tl * .45 + i / 6) % 1; const x = (i % 2 ? 401 : 519) + Math.sin(k * 9 + i) * 3; const y = lerp(330, 100, k);
      s += FLAKE(x, y, 6, k * 500); if (k > .9 && st === 'spread') { /* leaving */ } }
    // rail + injectors boxes (spread)
    const sprd = st === 'spread'; const railRed = sprd && pt > .9, injRed = sprd && pt > 1.6;
    s += `<rect x="662" y="34" width="150" height="44" rx="12" fill="${C.body2}" stroke="${railRed ? C.red : C.cy}" stroke-width="4"/>` + T(737, 63, 'RAMPĂ', { s: 17, c: railRed ? C.red : C.w, a: 'middle' });
    s += PIPE([[737, 78], [737, 100]], railRed ? 'rgba(255,75,75,.5)' : C.cyD, 8);
    s += `<rect x="662" y="100" width="150" height="44" rx="12" fill="${C.body2}" stroke="${injRed ? C.red : C.cy}" stroke-width="4"/>` + T(737, 129, 'INJECTOARE', { s: 17, c: injRed ? C.red : C.w, a: 'middle' });
    if (railRed) s += BADGE(812, 34, 'bad'); if (injRed) s += BADGE(812, 100, 'bad');
    if (sprd) for (let i = 0; i < 5; i++) { const k = (tl * .55 + i / 5) % 1; const [x, y] = k < .75 ? pOut(k / .75) : [737, lerp(78, 112, (k - .75) / .25)]; s += FLAKE(x, y, 6, k * 600); }
    else for (let i = 0; i < 4; i++) { const [x, y] = pOut((tl * .5 + i / 4) % 1); s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".8"/>`; }
    // zoom on the contact surface
    const zx = 770, zy = 292, zr = 108;
    s += `<defs><clipPath id="pzc"><circle cx="${zx}" cy="${zy}" r="${zr}"/></clipPath></defs><g clip-path="url(#pzc)"><rect x="${zx - zr}" y="${zy - zr}" width="${2 * zr}" height="${2 * zr}" fill="#06101E"/>`;
    const g = metal ? 0 : 6 + 22 * film; // half gap
    const surf = (up) => { let d = `M ${zx - zr} ${up ? zy - zr : zy + zr}`; for (let i = 0; i <= 24; i++) { const x = zx - zr + i * (2 * zr / 24); const asp = (rnd(i + (up ? 3 : 9)) - .5) * (metal ? 14 : 8); const y = up ? zy - g - (metal ? -2 : 0) + asp * (up ? -1 : 1) : zy + g + (metal ? -2 : 0) + asp * (up ? -1 : 1); d += ` L ${f(x)} ${f(up ? Math.min(y, zy + (metal ? 4 : 0)) : Math.max(y, zy - (metal ? 4 : 0)))}`; }
      d += ` L ${zx + zr} ${up ? zy - zr : zy + zr} Z`; return `<path d="${d}" fill="${up ? '#B7C6D6' : '#8EA2B8'}" stroke="${C.steelD}" stroke-width="2"/>`; };
    if (!metal) { s += `<rect x="${zx - zr}" y="${zy - g - 4}" width="${2 * zr}" height="${2 * g + 8}" fill="#7FD3FF" opacity="${f(.3 + .5 * film)}"/>`;
      for (let i = 0; i < 5; i++) { const x = zx - zr + ((tl * 70 + i * 47) % (2 * zr)); s += `<line x1="${f(x)}" y1="${f(zy - g * .4 + (i % 3 - 1) * g * .4)}" x2="${f(x + 22)}" y2="${f(zy - g * .4 + (i % 3 - 1) * g * .4)}" stroke="#E6F7FF" stroke-width="2" opacity=".7"/>`; }
      if (st === 'air') for (let i = 0; i < 6; i++) { const x = zx - zr + ((tl * 50 + i * 41) % (2 * zr)); s += `<circle cx="${f(x)}" cy="${f(zy + (rnd(i) - .5) * g)}" r="${f(4 + rnd(i + 2) * 5)}" fill="#06101E" stroke="#fff" stroke-width="2"/>`; }
      if (st === 'water') for (let i = 0; i < 5; i++) { const x = zx - zr + ((tl * 45 + i * 53) % (2 * zr)); s += drop(x, zy + (rnd(i) - .5) * g * .8, 7, '#3FA9F5', 1); } }
    s += surf(true) + surf(false);
    if (metal) { for (let i = 0; i < 3; i++) { const x = zx - 70 + rnd(i + Math.floor(tl * 8)) * 140; s += glowC(x, zy, 18, C.red, .5) + spark(x, zy, tl * 7 + i, C.yel, 7, 18); }
      if (st !== 'metal') for (let i = 0; i < 4; i++) { const k = (tl * .6 + i / 4) % 1; s += FLAKE(zx - 60 + i * 40, zy - k * 70, 7, k * 500, 1 - k * .5); } }
    s += `</g><circle cx="${zx}" cy="${zy}" r="${zr}" fill="none" stroke="${col}" stroke-width="5"/>`;
    s += T(zx, zy - zr - 12, 'ZOOM · PISTON / CILINDRU', { s: 14, c: C.dim, a: 'middle' });
    if (!P.noHead) { const H = Object.assign({ ok: ['MOTORINA UNGE POMPA', C.grn], dry: ['LUBRIFIERE INSUFICIENTĂ', C.org], air: ['FĂRĂ AMORSARE: SECUNDE FĂRĂ UNGERE', C.org], water: ['APĂ ÎN MOTORINĂ: UNGERE INCORECTĂ', C.org],
      metal: ['METAL PE METAL', C.red], flakes: ['BUCĂȚI DE METAL SE DESPRIND', C.red], spread: ['PILITURA AJUNGE ÎN TOT SISTEMUL', C.red] }, P.heads || {})[st];
      if (H) s += tag(16, 22, H[0], H[1], 'start', 17); }
    return s;
  }

  // 49) decanterFilter: tank -> diesel filter with water-separator bowl -> HP pump; states: ok | theory (the bowl keeps the water) |
  //     practice (water + dirt get past the filter) | pump (they reach the pump) | condens (water that forms in the tank)
  function decanterFilter(tl, ph, pt, P) {
    const st = stOf(ph, P, 'ok'); let s = '';
    const pass = ['practice', 'pump', 'condens'].includes(st); const theory = st === 'theory';
    const A = [[190, 340], [190, 172], [372, 172]], B = [[432, 60], [432, 34], [700, 34], [700, 150]]; const pA = PL(A), pB = PL(B);
    s += PIPE(A, C.cyD) + PIPE(B, pass ? 'rgba(255,75,75,.5)' : C.cyD);
    // tank (+ condensation and water layer)
    const cond = st === 'condens'; const water = cond ? lerp(.15, .5, eo(pt / 2.5)) : .12;
    s += `<rect x="24" y="210" width="220" height="160" rx="18" fill="${C.body}" stroke="${cond ? C.org : C.cy}" stroke-width="5"/><rect x="30" y="250" width="208" height="114" rx="12" fill="${C.oil}" opacity=".5"/>`;
    const wh = 46 * water; s += `<rect x="30" y="${f(364 - wh)}" width="208" height="${f(wh)}" rx="8" fill="#3FA9F5" opacity=".85"/>`;
    if (cond) for (let i = 0; i < 8; i++) { const side = i % 2 ? 236 : 32; const k = (tl * .45 + rnd(i)) % 1; s += drop(side + (i % 2 ? -4 : 4), lerp(222, 250, k) + (i > 3 ? 0 : 0), 6, '#A5E9FF', .9); }
    s += T(134, 394, 'REZERVOR', { s: 15, c: cond ? C.org : C.dim, a: 'middle' });
    if (cond) s += tag(134, 364 - wh / 2 - 4, 'APĂ', '#62D8FF', 'middle', 15);
    // filter housing + pleats + decanter bowl
    const fcol = pass ? C.red : theory ? C.grn : C.cy;
    s += `<rect x="372" y="60" width="120" height="190" rx="16" fill="${C.body}" stroke="${fcol}" stroke-width="5"/>`;
    for (let i = 0; i < 9; i++) s += `<line x1="${386 + i * 11.5}" y1="80" x2="${386 + i * 11.5}" y2="232" stroke="#D9C79A" stroke-width="3"/>`;
    s += `<path d="M 382 250 L 482 250 L 482 318 Q 482 352 432 352 Q 382 352 382 318 Z" fill="rgba(165,233,255,.12)" stroke="${fcol}" stroke-width="4"/>`;
    const bowl = theory ? lerp(.15, .7, eo(pt / 2.5)) : pass ? .7 : .15; const by = 350 - 92 * bowl;
    s += `<path d="M 384 ${f(by)} L 480 ${f(by)} L 480 318 Q 480 350 432 350 Q 384 350 384 318 Z" fill="#3FA9F5" opacity=".85"/>`;
    s += `<rect x="426" y="352" width="12" height="12" rx="3" fill="${C.steelD}"/>`;
    s += T(432, 386, 'FILTRU CU DECANTARE', { s: 15, c: pass ? C.red : C.dim, a: 'middle' });
    // HP pump
    const pumpRed = (st === 'practice' && pt > 1.2) || st === 'pump' || (cond && pt > 1.5); const sh = st === 'pump' ? (rnd(Math.floor(tl * 22)) - .5) * 5 : 0;
    s += `<g transform="translate(${f(sh)} 0)"><rect x="640" y="150" width="120" height="140" rx="14" fill="${C.body}" stroke="${pumpRed ? C.red : theory ? C.grn : C.cy}" stroke-width="5"/>`;
    const py = 196 + 20 * Math.sin(tl * 7); s += `<rect x="678" y="${f(py)}" width="44" height="60" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/>`;
    if (st === 'pump') for (let i = 0; i < 3; i++) s += spark(678 + rnd(i * 3 + Math.floor(tl * 9)) * 44, py + rnd(i * 5 + Math.floor(tl * 9)) * 56, tl * 6 + i, C.yel, 6, 14);
    s += '</g>' + T(700, 314, 'POMPA DE', { s: 15, c: pumpRed ? C.red : C.dim, a: 'middle' }) + T(700, 333, 'ÎNALTĂ PRESIUNE', { s: 15, c: pumpRed ? C.red : C.dim, a: 'middle' });
    if (pumpRed) s += BADGE(756, 150, 'bad'); if (theory && pt > 1.2) s += BADGE(756, 150, 'ok');
    // particles: fuel (light), water (blue drops), dirt (brown squares)
    const dirt = (x, y, k) => `<rect x="${f(x - 6)}" y="${f(y - 6)}" width="12" height="12" fill="#7A4A12" stroke="${C.org}" stroke-width="2" transform="rotate(${f(k * 360)} ${f(x)} ${f(y)})"/>`;
    for (let i = 0; i < 8; i++) { const k = (tl * .45 + i / 8) % 1; const [x, y] = pA(k); const kind = i % 4 === 1 ? 'w' : i % 4 === 3 ? 'd' : 'f';
      if (kind === 'f' || st === 'ok') s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".85"/>`;
      else if (kind === 'w') s += drop(x, y + 3, 6.5, '#3FA9F5', 1); else s += dirt(x, y, k); }
    for (let i = 0; i < 8; i++) { const k = (tl * .45 + i / 8) % 1; const [x, y] = pB(k); const kind = i % 4 === 1 ? 'w' : i % 4 === 3 ? 'd' : 'f';
      if (kind === 'f' || !pass) s += `<circle cx="${f(x)}" cy="${f(y)}" r="4.5" fill="#A5E9FF" opacity=".85"/>`;
      else if (kind === 'w') s += drop(x, y + 3, 6.5, '#3FA9F5', 1); else s += dirt(x, y, k); }
    if (theory) for (let i = 0; i < 4; i++) { const k = (tl * .5 + i / 4) % 1; s += drop(404 + i * 18, lerp(176, by - 4, k), 6, '#3FA9F5', 1 - k * .3); }
    if (st !== 'ok') for (let i = 0; i < 5; i++) s += dirt(386 + rnd(i + 3) * 90, 100 + rnd(i + 8) * 120, rnd(i));
    if (!P.noHead) { const H = Object.assign({ ok: ['FILTRU DE MOTORINĂ CU DECANTARE', C.cy], theory: ['TEORIA: FILTRUL REȚINE APA', C.grn], practice: ['ÎN PRACTICĂ: POT TRECE DE FILTRU', C.red],
      pump: ['APĂ ȘI IMPURITĂȚI LA POMPĂ', C.red], condens: ['APA CARE APARE ÎN REZERVOR', C.org] }, P.heads || {})[st];
      if (H) s += tag(16, 22, H[0], H[1], 'start', 17); }
    return s;
  }

  // 41) (injector series, 08.11.2026) two diesel injection systems: ph 0 = unit injector (pompă-duză: the cam drives a plunger inside the injector);
  //     ph 1..6 = common rail: overview, high-pressure pump, rail under pressure (2000+ bar), one line per injector, ECU commands the injectors, injector types
  function commonRail(tl, ph, pt, P) {
    let s = '';
    const line = (pts, col, w, extra = '') => `<path d="${pts.map((q, i) => (i ? 'L' : 'M') + q[0] + ' ' + q[1]).join(' ')}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`;
    if (ph === 0) {
      const cx = 457, cy = 70, a = tl * 4.2, lift = 22 * Math.pow(Math.max(0, Math.cos(a)), 3);
      let d = ''; for (let i = 0; i <= 48; i++) { const th = i / 48 * Math.PI * 2; const r = 44 + 22 * Math.pow(Math.max(0, Math.cos(th)), 3); const [x, y] = P2(cx, cy, r, th + a + Math.PI / 2); d += (i ? 'L' : 'M') + f(x) + ' ' + f(y) + ' '; }
      s += `<path d="${d}Z" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/><circle cx="${cx}" cy="${cy}" r="10" fill="${C.cy}"/>`;
      s += T(cx - 90, cy + 8, 'ARBORE CU CAME', { s: 17, c: C.dim, a: 'end' });
      const fy = cy + 44 + lift;  // follower / plunger top
      s += `<rect x="${cx - 40}" y="140" width="80" height="196" rx="12" fill="${C.body}" stroke="${C.yel}" stroke-width="5"/>`;
      s += `<rect x="${cx - 26}" y="${f(fy)}" width="52" height="16" rx="5" fill="${C.steel}"/><rect x="${cx - 12}" y="${f(fy + 16)}" width="24" height="${f(170 - fy + 40)}" fill="${C.steelD}"/>`;
      for (let i = 0; i < 5; i++) { const y0 = fy + 18 + i * (150 - fy) / 5; s += `<line x1="${cx - 30}" y1="${f(y0)}" x2="${cx + 30}" y2="${f(y0 + (150 - fy) / 10)}" stroke="${C.dim}" stroke-width="3"/>`; }
      const chamberTop = 226 + lift * 1.4; const pr = lift / 22;
      s += `<rect x="${cx - 28}" y="${f(chamberTop)}" width="56" height="${f(300 - chamberTop)}" rx="6" fill="${C.yel}" opacity="${f(.15 + .5 * pr)}"/>`;
      s += `<path d="M ${cx - 16} 336 L ${cx + 16} 336 L ${cx} 362 Z" fill="${C.steel}"/>`;
      if (pr > .55) for (let j = -2; j <= 2; j++) for (let k = 1; k <= 3; k++) { const ang = rad(90 + j * 16); s += `<circle cx="${f(cx + Math.cos(ang) * 14 * k)}" cy="${f(362 + Math.sin(ang) * 12 * k)}" r="${f(4 - k * .7)}" fill="#A5E9FF"/>`; }
      s += line([[cx + 52, 150], [cx + 66, 150], [cx + 66, 252], [cx + 52, 252]], C.yel, 4) + tag(cx + 82, 201, 'POMPĂ', C.yel, 'start', 19);
      s += line([[cx + 52, 262], [cx + 66, 262], [cx + 66, 356], [cx + 52, 356]], C.cy, 4) + tag(cx + 82, 309, 'INJECTOR', C.cy, 'start', 19);
      s += T(cx - 70, 250, 'O SINGURĂ', { s: 17, c: C.dim, a: 'end' }) + T(cx - 70, 272, 'PIESĂ', { s: 17, c: C.dim, a: 'end' });
      return s;
    }
    const cur = k => ph === k;
    const colP = cur(2) ? C.yel : C.cy, colR = cur(3) ? C.yel : C.cy, colE = cur(5) ? C.yel : C.cy, colI = cur(6) ? C.yel : C.cy;
    const press = ph >= 3 ? (ph === 3 ? eo(pt / 1.6) : 1) : .3;
    const IX = [290, 410, 530, 650], ex0 = 760, ey0 = 196, ex1 = 896, ey1 = 276;
    // ECU wires (behind everything), pulses travel to the injector that fires
    const bez = (p0, p1, p2, p3, k) => { const u = 1 - k; return [u * u * u * p0[0] + 3 * u * u * k * p1[0] + 3 * u * k * k * p2[0] + k * k * k * p3[0], u * u * u * p0[1] + 3 * u * u * k * p1[1] + 3 * u * k * k * p2[1] + k * k * k * p3[1]]; };
    IX.forEach((x, i) => {
      const p0 = [ex0, ey0 + 18 + i * 14], p1 = [ex0 - 60, ey0 + 18 + i * 14], p2 = [x + 70, 172], p3 = [x + 16, 172];
      const wc = ph >= 5 ? (cur(5) ? C.yel : C.cy) : 'rgba(234,246,255,.22)';
      s += `<path d="M ${p0[0]} ${p0[1]} C ${p1[0]} ${p1[1]} ${p2[0]} ${p2[1]} ${p3[0]} ${p3[1]}" fill="none" stroke="${wc}" stroke-width="${ph >= 5 ? 4 : 3}" stroke-dasharray="10 8"/>`;
      if (ph >= 5) { const cyc = (tl * 1.4 + i * .25) % 1; if (cyc < .3) { const [x2, y2] = bez(p0, p1, p2, p3, cyc / .3); s += `<circle cx="${f(x2)}" cy="${f(y2)}" r="7" fill="${C.yel}"/><circle cx="${f(x2)}" cy="${f(y2)}" r="14" fill="${C.yel}" opacity=".25"/>`; } }
    });
    // high-pressure pump
    s += `<rect x="40" y="196" width="132" height="134" rx="14" fill="${C.body}" stroke="${colP}" stroke-width="${cur(2) ? 6 : 5}"/>`;
    const pst = 250 + 22 * Math.sin(tl * 7); s += `<rect x="84" y="${f(pst)}" width="44" height="58" rx="5" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/><rect x="98" y="${f(pst - 40)}" width="16" height="42" fill="${C.steelD}"/>`;
    s += T(106, 356, 'POMPA DE', { s: 16, c: cur(2) ? C.yel : C.dim, a: 'middle' }) + T(106, 376, 'ÎNALTĂ PRESIUNE', { s: 16, c: cur(2) ? C.yel : C.dim, a: 'middle' });
    const PL = [[106, 196], [106, 82], [214, 82]];
    s += line(PL, C.cyD, 20) + line(PL, C.body2, 11);
    // rail + pressure
    s += `<rect x="214" y="58" width="500" height="48" rx="24" fill="${C.body2}" stroke="${colR}" stroke-width="${cur(3) ? 6 : 5}"/>`;
    s += `<rect x="222" y="66" width="${f(484 * press)}" height="32" rx="16" fill="${C.yel}" opacity="${f(.12 + .3 * press)}"/>`;
    s += T(464, 42, 'RAMPA COMUNĂ', { s: 17, c: cur(3) ? C.yel : C.dim, a: 'middle' });
    const gx = 828, gy = 82, gr = 48; s += `<line x1="714" y1="82" x2="${gx - gr}" y2="82" stroke="${C.cy}" stroke-width="6"/><circle cx="${gx}" cy="${gy}" r="${gr}" fill="${C.body}" stroke="${ph >= 3 ? C.yel : C.cy}" stroke-width="5"/>`;
    for (let i = 0; i <= 8; i++) { const a = rad(150 + i * 30); const [x1, y1] = P2(gx, gy, gr - 6, a), [x2, y2] = P2(gx, gy, gr - 15, a); s += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C.dim}" stroke-width="3"/>`; }
    const [nx, ny] = P2(gx, gy, gr - 12, rad(150 + 240 * (press * .92 + .008 * Math.sin(tl * 6)))); s += `<line x1="${gx}" y1="${gy}" x2="${f(nx)}" y2="${f(ny)}" stroke="${C.yel}" stroke-width="6" stroke-linecap="round"/><circle cx="${gx}" cy="${gy}" r="7" fill="${C.yel}"/>`;
    s += T(gx, gy + gr + 26, ph >= 3 ? '2000+ BAR' : 'PRESIUNE', { s: 17, c: ph >= 3 ? C.yel : C.dim, a: 'middle' });
    // fuel flow: pump -> rail, rail -> each injector
    const plf = pts => { const L = []; let tot = 0; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push(d); tot += d; }
      return k => { let d = cl(k) * tot; for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const q = L[i] ? d / L[i] : 0; return [lerp(pts[i][0], pts[i + 1][0], q), lerp(pts[i][1], pts[i + 1][1], q)]; } d -= L[i]; } }; };
    const pP = plf(PL); for (let i = 0; i < 5; i++) { const k = (tl * .6 + i / 5) % 1; const [x, y] = pP(k); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="#A5E9FF" opacity=".85"/>`; }
    IX.forEach((x, i) => {
      const lc = ph >= 4 ? (cur(4) ? C.yel : C.cy) : C.cyD;
      s += line([[x, 106], [x, 150]], lc, cur(4) ? 9 : 7);
      if (ph >= 4) { const k = (tl * 1.2 + i * .3) % 1; s += `<circle cx="${x}" cy="${f(108 + 40 * k)}" r="4.5" fill="${cur(4) ? C.yel : '#A5E9FF'}"/>`; }
      s += `<rect x="${x - 15}" y="150" width="30" height="104" rx="7" fill="${C.steelD}" stroke="${colI}" stroke-width="${cur(6) ? 4 : 3}"/><rect x="${x + 10}" y="164" width="12" height="16" rx="3" fill="${C.body2}" stroke="${colI}" stroke-width="2"/><path d="M ${x - 8} 254 L ${x + 8} 254 L ${x} 272 Z" fill="${C.steel}"/>`;
      const cyc = (tl * 1.4 + i * .25) % 1;
      if (cyc > .3 && cyc < .5) { const q = (cyc - .3) / .2; for (let j = -2; j <= 2; j++) for (let k = 1; k <= 3; k++) { const ang = rad(90 + j * 15); s += `<circle cx="${f(x + Math.cos(ang) * 12 * k * (.4 + q))}" cy="${f(272 + Math.sin(ang) * 11 * k * (.4 + q))}" r="${f(3.6 - k * .7)}" fill="#A5E9FF" opacity="${f(1 - q * .6)}"/>`; } }
    });
    // ECU
    s += `<rect x="${ex0}" y="${ey0}" width="${ex1 - ex0}" height="${ey1 - ey0}" rx="12" fill="${C.body}" stroke="${colE}" stroke-width="${cur(5) ? 6 : 5}"/>`;
    for (let i = 0; i < 4; i++) s += `<rect x="${ex0 + 14 + i * 30}" y="${ey1 - 18}" width="16" height="8" rx="2" fill="${C.cyD}"/>`;
    s += T((ex0 + ex1) / 2, ey0 + 40, 'ECU', { s: 24, c: cur(5) ? C.yel : C.w, a: 'middle' }) + T((ex0 + ex1) / 2, ey1 + 24, 'CALCULATOR', { s: 15, c: cur(5) ? C.yel : C.dim, a: 'middle' });
    if (ph >= 6) { s += tag((IX[0] + IX[1]) / 2, 330, 'MAGNETICE', C.yel, 'middle', 18) + tag((IX[2] + IX[3]) / 2, 330, 'PIEZOELECTRICE', C.yel, 'middle', 18); }
    else s += T((IX[0] + IX[3]) / 2, 336, 'INJECTOARE', { s: 16, c: cur(4) ? C.yel : C.dim, a: 'middle' });
    return s;
  }


  // 42) (injector series, 08.11.2026) inside a common-rail injector, horizontal cut: connector, magnet coil (or piezo stack), control/return valve, needle, nozzle.
  //     ph 0 overview, 1 control valve, 2 nozzle sprays into the chamber, 3 magnet (rarely faulty), 4 return valve + nozzle (most often faulty),
  //     5 impurities + water in the fuel, 6 piezo injector (same valve + nozzle faults), 7 piezo element faulty too
  function injectorParts(tl, ph, pt, P) {
    let s = ''; const cy = 160, bh = 46; const piezo = ph >= 6;
    const valveBad = ph >= 4, nozBad = valveBad, magHL = ph === 3, piezoBad = ph >= 7;
    const vx = piezo ? 330 : 296, LS = 19, LY1 = cy + bh + 34, LY2 = cy + bh + 62;
    const bang = (x, y) => `<circle cx="${x}" cy="${y}" r="19" fill="${C.red}"/>` + T(x, y + 9, '!', { s: 26, a: 'middle', c: '#fff' });
    const pipe = (x, y0, y1, w) => `<path d="M ${x} ${y0} L ${x} ${y1}" stroke="${C.cyD}" stroke-width="${w + 10}" fill="none"/><path d="M ${x} ${y0} L ${x} ${y1}" stroke="${C.body2}" stroke-width="${w}" fill="none"/>`;
    s += pipe(470, 40, cy - bh, 14) + T(470, 26, 'INTRARE MOTORINĂ', { s: 18, c: C.dim, a: 'middle' });
    s += pipe(vx, cy - bh, 76, 10) + T(vx, 62, 'RETUR', { s: 18, c: valveBad ? C.red : C.dim, a: 'middle' });
    s += `<rect x="122" y="${cy - bh}" width="652" height="${bh * 2}" rx="16" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    s += `<rect x="30" y="${cy - bh - 12}" width="96" height="${bh * 2 + 24}" rx="12" fill="${C.body2}" stroke="${C.cy}" stroke-width="4"/><rect x="52" y="${cy - 28}" width="16" height="56" rx="3" fill="${C.steel}"/><rect x="88" y="${cy - 28}" width="16" height="56" rx="3" fill="${C.steel}"/>`;
    if (!piezo) {
      const col = magHL ? C.org : C.cy;
      s += `<rect x="136" y="${cy - 36}" width="128" height="72" rx="9" fill="${C.body2}" stroke="${col}" stroke-width="${magHL ? 6 : 3}"/>`;
      for (let i = 0; i < 9; i++) s += `<line x1="${148 + i * 13.2}" y1="${cy - 30}" x2="${148 + i * 13.2}" y2="${cy + 30}" stroke="#C97B2E" stroke-width="6"/>`;
      s += T(186, LY1, 'MAGNET (BOBINĂ)', { s: LS, c: magHL ? C.org : C.dim, a: 'middle' });
      if (magHL) s += tag(200, cy - bh - 30, 'FOARTE RAR', C.org, 'middle', 20);
    } else {
      const col = piezoBad ? C.red : C.yel; const ex = 1 + .025 * Math.sin(tl * 9);
      s += `<rect x="136" y="${cy - 36}" width="162" height="72" rx="9" fill="${C.body2}" stroke="${col}" stroke-width="5"/>`;
      for (let i = 0; i < 14; i++) s += `<rect x="${f(143 + i * 10.8 * ex)}" y="${cy - 30}" width="6" height="60" rx="1" fill="${piezoBad ? '#FF8A8A' : '#9FE3FF'}"/>`;
      s += T(136, LY2, 'ELEMENT PIEZOELECTRIC', { s: LS, c: col, a: 'start' });
      if (piezoBad) s += bang(268, cy - bh - 14);
    }
    // control / return valve (ball on a seat), opens with each injection
    const cyc = (tl * 1.5) % 1; const open = cyc < .28; const vcol = valveBad ? C.red : ph === 1 ? C.yel : C.cy;
    s += `<rect x="${vx - 28}" y="${cy - 34}" width="56" height="68" rx="9" fill="${C.body2}" stroke="${vcol}" stroke-width="${ph === 1 || valveBad ? 6 : 3}"/>`;
    s += `<path d="M ${vx - 17} ${cy - 16} L ${vx + 17} ${cy - 16} L ${vx + 7} ${cy - 3} L ${vx - 7} ${cy - 3} Z" fill="${C.steelD}"/><circle cx="${vx}" cy="${f(cy + 10 + (open ? 8 : 0))}" r="11" fill="${C.steel}"/>`;
    const VY = piezo ? LY1 : LY2; s += T(vx + (piezo ? 70 : 10), VY, ph >= 4 ? 'SUPAPA DE RETUR' : 'SUPAPA DE CONTROL', { s: LS, c: vcol === C.cy ? C.dim : vcol, a: 'middle' });
    s += `<line x1="${vx}" y1="${cy + 38}" x2="${vx}" y2="${VY - 22}" stroke="${vcol === C.cy ? C.cyD : vcol}" stroke-width="2" stroke-dasharray="4 4"/>`;
    if (valveBad) s += bang(vx + 30, cy - bh - 14);
    if (open && !valveBad) for (let i = 0; i < 3; i++) { const k = (cyc / .28 + i / 3) % 1; s += `<circle cx="${vx}" cy="${f(cy - bh - k * 60)}" r="5" fill="#A5E9FF" opacity="${f(1 - k)}"/>`; }
    // needle (lifts = moves left while injecting)
    const lift = open ? 7 : 0; s += `<rect x="${f(vx + 38 - lift)}" y="${cy - 6}" width="${f(806 - vx - 38)}" height="12" rx="6" fill="${C.steel}"/>`;
    // nozzle
    const ncol = nozBad ? C.red : ph === 2 ? C.yel : C.cy;
    s += `<path d="M 774 ${cy - 34} L 842 ${cy - 15} L 872 ${cy - 8} L 872 ${cy + 8} L 842 ${cy + 15} L 774 ${cy + 34} Z" fill="${C.body2}" stroke="${ncol}" stroke-width="${ph === 2 || nozBad ? 6 : 3}"/>`;
    s += T(904, LY1, 'PULVERIZATOR', { s: LS, c: ncol === C.cy ? C.dim : ncol, a: 'end' });
    if (nozBad) s += bang(852, cy - bh - 14);
    if (open || ph === 2) { const q = ph === 2 && !open ? .6 : cyc / .28;
      if (!nozBad) for (let j = -2; j <= 2; j++) for (let k = 1; k <= 3; k++) { const a = rad(j * 14); s += `<circle cx="${f(872 + Math.cos(a) * 13 * k * (.5 + q * .6))}" cy="${f(cy + Math.sin(a) * 13 * k * (.5 + q * .6))}" r="${f(4.2 - k * .9)}" fill="#A5E9FF"/>`; }
      else s += drop(880, cy + 12 + q * 24, 8, '#A5E9FF', .9) + drop(874, cy + 5 + q * 10, 6, '#A5E9FF', .7); }
    if (ph === 2) s += T(904, cy - bh - 20, 'ARDERE', { s: 18, c: C.yel, a: 'end' });
    // impurities + water travelling in with the fuel
    if (ph === 5) { for (let i = 0; i < 8; i++) { const k = (tl * .5 + i / 8) % 1; const water = i % 2 === 1; let x, y;
        if (k < .3) { x = 470; y = lerp(44, cy - 24, k / .3); } else { const q = (k - .3) / .7; x = i % 4 < 2 ? lerp(470, vx + 12, q) : lerp(470, 826, q); y = cy - 20 + (i % 3) * 18; }
        s += water ? drop(x, y + 4, 7, '#38BDF8', .95) : `<rect x="${f(x - 7)}" y="${f(y - 7)}" width="14" height="14" fill="#7A4A12" stroke="${C.org}" stroke-width="2" transform="rotate(${f(k * 360)} ${f(x)} ${f(y)})"/>`; }
      s += tag(660, 40, 'IMPURITĂȚI', C.org, 'middle', 19) + tag(660, 84, 'APĂ', '#38BDF8', 'middle', 19); }
    return s;
  }

  // ---------- photo panel overlays (14.11.2026, „Produs în România”: motorul 4.4 BMW M pus deasupra exact când îl pomenește) ----------
  // The schem item carries `img` (a real photo with a free licence, as a persistent <img> under this SVG - see the compositor); this function
  // draws only the vector layer: the photo "develops" behind a scan bar, corner brackets, a big spec that slams in, a typed code plate and a
  // bracket on the zone the parts come from. All times are absolute reel seconds.
  // P = { big: [t, '4.4', 'LITRI · V8 BITURBO'], code: [t, 'COD MOTOR', 'S63'], zone: [t, x, y, w, h, 'DE AICI VIN TURBINELE', 'r'|'l'] }
  function photoId(tl, ph, pt, P, t, o) {
    const W = 914, H = (o && o.h) || 430; let s = '';
    s += `<defs><linearGradient id="pidV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071425" stop-opacity=".5"/><stop offset=".2" stop-color="#071425" stop-opacity="0"/><stop offset=".58" stop-color="#071425" stop-opacity="0"/><stop offset="1" stop-color="#071425" stop-opacity=".82"/></linearGradient>` +
      `<linearGradient id="pidS" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#62D8FF" stop-opacity="0"/><stop offset="1" stop-color="#62D8FF" stop-opacity=".6"/></linearGradient></defs>`;
    s += `<rect x="0" y="0" width="${W}" height="${H}" fill="url(#pidV)"/>`;  // seats the photo into the dark panel and keeps the labels readable
    // 1) reveal, left to right
    const rv = eio(tl / .62), sx = W * rv;
    if (rv < 1) { s += `<rect x="${f(sx)}" y="0" width="${f(W - sx)}" height="${H}" fill="${C.bg}"/>`;
      for (let x = Math.ceil(sx / 40) * 40; x < W; x += 40) s += `<line x1="${x}" y1="0" x2="${x}" y2="${H}" stroke="${C.cy}" stroke-width="1" opacity=".12"/>`;
      for (let y = 40; y < H; y += 40) s += `<line x1="${f(sx)}" y1="${y}" x2="${W}" y2="${y}" stroke="${C.cy}" stroke-width="1" opacity=".12"/>`;
      s += `<rect x="${f(sx - 110)}" y="0" width="110" height="${H}" fill="url(#pidS)"/><rect x="${f(sx - 4)}" y="0" width="8" height="${H}" fill="#E6FAFF"/>`; }
    // 2) corner brackets
    const bk = eo((tl - .4) / .3), a = 36, m = 16 + 22 * (1 - bk);
    if (bk > 0) s += `<path d="M ${f(m)} ${f(m + a)} V ${f(m)} H ${f(m + a)} M ${f(W - m - a)} ${f(m)} H ${f(W - m)} V ${f(m + a)} M ${f(W - m)} ${f(H - m - a)} V ${f(H - m)} H ${f(W - m - a)} M ${f(m + a)} ${f(H - m)} H ${f(m)} V ${f(H - m - a)}" fill="none" stroke="${C.cy}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="${f(bk * .95)}"/>`;
    // 3) zone the parts come from (bracket + soft fill + label with a leader)
    if (P.zone && t >= P.zone[0]) { const [tz, zx, zy, zw, zh, zl, side] = P.zone; const k = t - tz, ap = eo(k / .3), pu = .5 + .5 * Math.sin(k * 6.5), g = 26 * (1 - ap);
      const x0 = zx - g, y0 = zy - g, x1 = zx + zw + g, y1 = zy + zh + g, L = 28;
      s += `<rect x="${f(zx)}" y="${f(zy)}" width="${f(zw)}" height="${f(zh)}" rx="10" fill="${C.yel}" opacity="${f((.02 + .04 * pu) * ap)}"/>`;
      s += `<path d="M ${f(x0)} ${f(y0 + L)} V ${f(y0)} H ${f(x0 + L)} M ${f(x1 - L)} ${f(y0)} H ${f(x1)} V ${f(y0 + L)} M ${f(x1)} ${f(y1 - L)} V ${f(y1)} H ${f(x1 - L)} M ${f(x0 + L)} ${f(y1)} H ${f(x0)} V ${f(y1 - L)}" fill="none" stroke="#000" stroke-opacity=".55" stroke-width="11" stroke-linecap="round" stroke-linejoin="round" opacity="${f(ap)}"/>` +
        `<path d="M ${f(x0)} ${f(y0 + L)} V ${f(y0)} H ${f(x0 + L)} M ${f(x1 - L)} ${f(y0)} H ${f(x1)} V ${f(y0 + L)} M ${f(x1)} ${f(y1 - L)} V ${f(y1)} H ${f(x1 - L)} M ${f(x0 + L)} ${f(y1)} H ${f(x0)} V ${f(y1 - L)}" fill="none" stroke="${C.yel}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="${f(ap)}"/>`;
      if (zl) { const lp = eo((k - .18) / .28), right = side !== 'l', lx = right ? zx + zw + 34 : zx - 34, ly = zy + 34;
        if (lp > 0) s += `<line x1="${f(right ? zx + zw + 4 : zx - 4)}" y1="${f(ly)}" x2="${f(right ? lx + 2 : lx - 2)}" y2="${f(ly)}" stroke="${C.yel}" stroke-width="4" opacity="${f(lp)}"/>` +
          `<g transform="translate(${f((1 - lp) * (right ? -18 : 18))} 0)">${tag(lx, ly, zl, C.yel, right ? 'start' : 'end', 23, f(lp))}</g>`; } }
    // 4) big spec, bottom left: slams in on the word
    if (P.big && t >= P.big[0] - .02) { const k = t - P.big[0], p = cl(k / .13), sc = k < .13 ? lerp(2.5, 1, p * p * p) : 1 + .07 * Math.exp(-(k - .13) * 9) * Math.sin((k - .13) * 36);
      const cx = P.bigX || 146, cy = H - (P.bigDy || 108), fs = P.bigSize || 160;
      s += `<g transform="translate(${cx} ${cy}) scale(${sc.toFixed(4)})" opacity="${f(cl(p * 3))}"><text x="0" y="${f(fs * .37)}" font-family="Anton" font-size="${fs}" text-anchor="middle" fill="${C.yel}" stroke="#000" stroke-width="16" stroke-linejoin="round" paint-order="stroke" letter-spacing="3">${P.big[1]}</text></g>`;
      const q = eo((k - .2) / .26); if (q > 0 && P.big[2]) s += `<g transform="translate(${f((1 - q) * -16)} 0)">${tag(cx + (P.bigTagDx ?? 142), cy + (P.bigTagDy ?? 10), P.big[2], C.w, 'start', 25, f(q))}</g>`; }
    // 5) code plate, bottom right: typed
    if (P.code && t >= P.code[0]) { const k = t - P.code[0], lab = P.code[1] + ' · ', full = lab + P.code[2], n = Math.min(full.length, Math.floor(k * 30)), size = 25;
      const w = full.length * (size * .6 + 1.5) + 30, h = size * 1.7, x0 = W - 30 - w, yc = H - 46, ap = eo(k / .2);
      s += `<g opacity="${f(ap)}"><rect x="${f(x0)}" y="${f(yc - h / 2)}" width="${f(w)}" height="${f(h)}" rx="9" fill="rgba(7,20,37,.95)" stroke="${C.cy}" stroke-width="2.5"/>` +
        `<text x="${f(x0 + 15)}" y="${f(yc + size * .36)}" font-family="JB" font-weight="800" font-size="${size}" letter-spacing="1.5" fill="${C.cy}">${full.slice(0, Math.min(n, lab.length))}<tspan fill="${C.yel}">${n > lab.length ? full.slice(lab.length, n) : ''}</tspan>${n < full.length && Math.floor(t * 6) % 2 ? '▌' : ''}</text></g>`; }
    return s;
  }

  // ---------- pops & bangs -> probleme pe zona de wastegate (14.11.2026, turbine BMW M 4.4) ----------
  // Compact panel (914 x 330, so the real wastegate he films below stays visible): exhaust gas from the engine drives the turbine; with a
  // pops & bangs map the mixture also fires in the exhaust (bursts along the gas path), and the hits land on the wastegate flap and its linkage.
  // states: 'flow' = normal gas flow · 'pops' = bursts in the exhaust · 'wg' = wastegate zone marked as the place where problems appear
  function popsBangs(tl, ph, pt, P) {
    const st = stOf(ph, P, ['pops', 'wg'][ph] || 'pops'); const pops = st !== 'flow', wg = st === 'wg'; let s = '';
    const wc = [255, 152], R = 104;
    // turbine housing + inlet duct from the engine
    s += `<path d="M 255 48 A ${R} ${R} 0 1 1 175.3 218.8" fill="none" stroke="${C.cy}" stroke-width="7" stroke-linecap="round"/>`;
    s += `<path d="M 24 270 L 175.3 218.8 M 24 320 L 211 246.3" stroke="${C.cy}" stroke-width="7" stroke-linecap="round"/>`;
    const kick = pops ? 1 + .5 * Math.max(0, Math.sin(tl * 9.7)) : 1, ang = tl * 380 * kick;
    s += `<circle cx="${wc[0]}" cy="${wc[1]}" r="60" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    for (let i = 0; i < 9; i++) { const a = rad(ang + i * 40); const [x0, y0] = P2(wc[0], wc[1], 16, a), [x1, y1] = P2(wc[0], wc[1], 55, a + .5);
      s += `<path d="M ${f(x0)} ${f(y0)} Q ${f(wc[0] + Math.cos(a + .2) * 41)} ${f(wc[1] + Math.sin(a + .2) * 41)} ${f(x1)} ${f(y1)}" fill="none" stroke="${C.cy}" stroke-width="4"/>`; }
    s += T(wc[0], 30, 'TURBINĂ', { s: 19, c: C.dim, a: 'middle' }) + T(24, 252, 'DE LA MOTOR', { s: 17, c: C.dim });
    // outlet pipe, with the wastegate port in its lower wall
    s += `<path d="M 356 114 L 890 114 M 356 190 L 470 190 M 536 190 L 890 190" stroke="${C.cy}" stroke-width="7" stroke-linecap="round"/>`;
    s += T(888, 100, 'SPRE EVACUARE', { s: 17, c: C.dim, a: 'end' });
    const open = !pops ? 0 : (wg ? 7 + 9 * Math.abs(Math.sin(tl * 27)) : 3 + 5 * Math.abs(Math.sin(tl * 24)));
    const wcol = wg ? C.red : C.steel;
    s += `<rect x="470" y="190" width="66" height="13" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/>`;
    s += `<line x1="548" y1="212" x2="662" y2="268" stroke="${wcol}" stroke-width="6" stroke-linecap="round"/>`;
    s += `<rect x="652" y="246" width="130" height="62" rx="14" fill="${C.body}" stroke="${wg ? C.red : C.cyD}" stroke-width="3"/>` + T(717, 284, 'ACTUATOR', { s: 17, c: wg ? '#FF8A8A' : C.dim, a: 'middle' });
    s += `<g transform="rotate(${f(-open)} 468 197)"><rect x="468" y="183" width="78" height="13" rx="5" fill="${wg ? C.red : (pops ? C.org : C.steel)}"/><circle cx="468" cy="197" r="7" fill="${C.w}"/></g>`;
    // exhaust gas
    const path = k => { if (k < .4) { const q = k / .4; return [lerp(40, 190, q), lerp(296, 234, q)]; }
      if (k < .7) { const a = rad(lerp(150, 330, (k - .4) / .3)); return [wc[0] + Math.cos(a) * 82, wc[1] + Math.sin(a) * 82]; }
      const q = (k - .7) / .3; return [lerp(352, 884, q), 152]; };
    for (let i = 0; i < 14; i++) { const k = (tl * (.7 + .1 * (i % 3)) + i / 14) % 1; const [x, y] = path(k);
      s += `<circle cx="${f(x)}" cy="${f(y + (k >= .7 ? (rnd(i) - .5) * 44 : 0))}" r="6.5" fill="${pops && i % 3 === 0 ? C.org : C.smoke}" opacity=".85"/>`; }
    // pops & bangs: the mixture fires in the exhaust; one burst in three lands at the wastegate
    if (pops) { const SPOTS = [[118, 268], [222, 86], [498, 172], [330, 150], [160, 252], [508, 168]];
      for (let j = 0; j < 3; j++) { const u = tl * 1.75 + j / 3, ci = Math.floor(u), q = u - ci; if (q > .62) continue;
        const sp = SPOTS[(ci * 2 + j * 3 + (wg && j === 0 ? 2 : 0)) % SPOTS.length], [bx, by] = (wg && j === 0) ? SPOTS[2 + 3 * (ci % 2)] : sp;
        const sc = eo(q / .1) * (1 - cl((q - .34) / .28)), rr = 16 + 86 * eo(q / .6);
        s += `<circle cx="${bx}" cy="${by}" r="${f(rr)}" fill="none" stroke="${C.org}" stroke-width="${f(7 * (1 - q / .62) + 1)}" opacity="${f(.85 * (1 - q / .62))}"/>`;
        s += glowC(bx, by, 30 * sc, '#FFE08A', .5 * sc) + emoji(bx, by, 78 * sc, 'collision'); } }
    // labels
    if (wg) { const pu = .5 + .5 * Math.sin(pt * 8), ap = eo(pt / .3);
      s += `<circle cx="506" cy="197" r="${f(64 + 6 * pu + 30 * (1 - ap))}" fill="none" stroke="${C.red}" stroke-width="5" stroke-dasharray="14 10" opacity="${f(ap * (.65 + .35 * pu))}" transform="rotate(${f(pt * 40)} 506 197)"/>`;
      s += `<g transform="translate(0 ${f((1 - ap) * 10)})">${tag(630, 58, 'APAR PROBLEME · ZONA DE WASTEGATE', C.red, 'middle', 21, f(ap))}</g>`; }
    else if (pops) { const ap = eo(tl / .3); s += tag(630, 58, 'POPS &amp; BANGS · POCNITURI PE EVACUARE', C.org, 'middle', 19, f(ap)); }
    else s += tag(630, 58, 'GAZELE ROTESC TURBINA', C.grn, 'middle', 19);
    s += tag(452, 242, 'WASTEGATE', wg ? C.red : C.cy, 'middle', 20);
    return s;
  }

  // ---------- „ingineria din spatele motorizărilor M are o rădăcină și în România” (14.11.2026) ----------
  // Left: a V8 seen from above (two banks, the two turbos in the V), cylinders firing in order. Right: the map of Romania (TL.map, the same
  // outline as the end card) in the flag colours. A root grows from the turbos in the V to the pin; then turbos travel along it to the engine.
  // P = { m: t (the label switches to P.mLab), root: t (the root starts growing, the map appears), pin: t (the pin drops), pinLab, go: t (turbos travel) }; canvas 914 x 360
  function madeInRo(tl, ph, pt, P, t) {
    let s = ''; const M = (window.TL || {}).map, ms = .5, mx = 474, my = 44;
    const vx = 180, T1 = [vx, 138], T2 = [vx, 226];
    const kR = P.root != null ? t - P.root : -1, kP = P.pin != null ? t - P.pin : -1, kG = P.go != null ? t - P.go : -1;
    // the engine starts large in the middle of the panel and moves to the left when the root starts
    const q = kR < 0 ? 0 : eio(kR / .45), sc = lerp(1.15, 1, q), ecx = lerp(457, 180, q), ecy = lerp(200, 182, q);
    // ---- engine, top view
    let e = `<rect x="70" y="64" width="220" height="236" rx="22" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    e += `<rect x="160" y="78" width="40" height="208" rx="8" fill="#06101E" stroke="${C.cyD}" stroke-width="2"/>`;
    const ORDER = [0, 4, 3, 7, 5, 2, 6, 1], beat = (tl * 9) % 8;
    for (let b = 0; b < 2; b++) { const cx = b ? 241 : 119;
      e += `<rect x="${cx - 35}" y="78" width="70" height="208" rx="12" fill="${C.body2}" stroke="${C.cyD}" stroke-width="3"/>`;
      for (let i = 0; i < 4; i++) { const idx = b * 4 + i, d = (beat - ORDER.indexOf(idx) + 8) % 8, fire = d < 1.6 ? 1 - d / 1.6 : 0;
        e += `<circle cx="${cx}" cy="${108 + i * 50}" r="17" fill="${C.org}" fill-opacity="${f(.12 + .7 * fire)}" stroke="${fire > .05 ? C.org : C.cy}" stroke-width="3.5"/>`; } }
    const hot = kG >= 0 ? C.grn : C.yel, pul = .5 + .5 * Math.sin(tl * 6);
    [T1, T2].forEach(([x, y], i) => { e += glowC(x, y, 24 + 5 * pul, hot, .18 + .14 * pul) + `<circle cx="${x}" cy="${y}" r="15" fill="${C.bg}" stroke="${hot}" stroke-width="4"/>`;
      for (let j = 0; j < 3; j++) { const a = rad(tl * 420 + j * 120 + i * 40), [x1, y1] = P2(x, y, 11, a); e += `<line x1="${x}" y1="${y}" x2="${f(x1)}" y2="${f(y1)}" stroke="${hot}" stroke-width="3" stroke-linecap="round"/>`; } });
    const sw = P.m != null ? t - P.m : -1, lab = sw >= 0 ? (P.mLab || 'MOTORIZĂRILE M') : (P.lab || 'INGINERIE COMPLEXĂ'), pop = sw >= 0 && sw < .3 ? 1 + .22 * Math.sin(cl(sw / .3) * Math.PI) : 1;
    e += `<g transform="translate(180 34) scale(${pop.toFixed(3)}) translate(-180 -34)">${tag(180, 34, lab, sw >= 0 ? C.yel : C.cy, 'middle', 21, f(eo(tl / .3)))}</g>`;
    if (q > 0) e += T(180, 332, 'V8 · 2 TURBINE ÎN V', { s: 17, c: C.dim, a: 'middle', op: f(q) });
    s += `<g transform="translate(${f(ecx - 180 * sc)} ${f(ecy - 182 * sc)}) scale(${sc.toFixed(4)})">${e}</g>`;
    // side labels while the engine is alone on the panel
    if (q < 1) { const o1 = eo((tl - .55) / .3) * (1 - q), o2 = eo((tl - 1.5) / .3) * (1 - q);
      if (o1 > 0) s += `<line x1="306" y1="150" x2="352" y2="150" stroke="${C.cy}" stroke-width="3" opacity="${f(o1)}"/>` + tag(300, 150, 'MOTOR V8', C.cy, 'end', 22, f(o1));
      if (o2 > 0) s += `<line x1="476" y1="200" x2="608" y2="200" stroke="${C.yel}" stroke-width="3" opacity="${f(o2)}"/>` + tag(614, 200, '2 TURBINE ÎN V', C.yel, 'start', 22, f(o2)); }
    // ---- Romania
    const mp = eo((kR - .2) / .6);
    if (M && mp > 0) { const tr = `transform="translate(${mx} ${my}) scale(${ms})"`, W3 = M.w * ms / 3;
      s += `<defs><clipPath id="mroC"><path d="${M.path}" ${tr}/></clipPath></defs>`;
      s += `<g clip-path="url(#mroC)" opacity="${f(.42 * mp)}"><rect x="${mx}" y="${my}" width="${f(W3)}" height="${f(M.h * ms)}" fill="#2F6BFF"/><rect x="${f(mx + W3)}" y="${my}" width="${f(W3)}" height="${f(M.h * ms)}" fill="${C.yel}"/><rect x="${f(mx + 2 * W3)}" y="${my}" width="${f(W3 + 2)}" height="${f(M.h * ms)}" fill="#FF3B30"/></g>`;
      s += `<path d="${M.path}" ${tr} fill="none" stroke="#EAF6FF" stroke-width="5" stroke-linejoin="round" opacity="${f(mp)}"/>`;
      s += T(mx + M.w * ms * .47, my + M.h * ms * .46, 'ROMÂNIA', { s: 36, c: '#fff', a: 'middle', ls: 4, op: f(.95 * mp) }); }
    const buc = M ? (M.cities.find(c => c.name === 'BUCUREȘTI') || M.cities[0]) : { x: 508, y: 478 }, PX = mx + buc.x * ms, PY = my + buc.y * ms;
    // ---- the root: from the turbos in the V to the pin (starts once the engine has moved over)
    const A0 = [202, 222], A1 = [300, 222], A2 = [326, 322], A3 = [446, 322], B1 = [566, 322], B2 = [640, PY + 16], B3 = [PX, PY];
    const bz = (p0, c1, c2, p1, u) => { const v = 1 - u; return [v * v * v * p0[0] + 3 * v * v * u * c1[0] + 3 * v * u * u * c2[0] + u * u * u * p1[0], v * v * v * p0[1] + 3 * v * v * u * c1[1] + 3 * v * u * u * c2[1] + u * u * u * p1[1]]; };
    const rootPt = u => u < .5 ? bz(A0, A1, A2, A3, u * 2) : bz(A3, B1, B2, B3, (u - .5) * 2);
    if (kR >= .4) { const g = eio((kR - .4) / 1.0), d = `M ${A0} C ${A1} ${A2} ${A3} C ${B1} ${B2} ${f(PX)} ${f(PY)}`, rc = kG >= 0 ? C.grn : C.yel;
      s += `<path d="${d}" fill="none" stroke="#000" stroke-opacity=".5" stroke-width="13" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - g).toFixed(4)}"/>` +
        `<path d="${d}" fill="none" stroke="${rc}" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="${(1 - g).toFixed(4)}"/>`;
      [[.2, -26, 34], [.42, 30, 30], [.63, -24, 32], [.8, 22, 26]].forEach(([u, dx, dy]) => { const r = eo((g - u) / .22); if (r <= 0) return; const [x, y] = rootPt(u);
        s += `<path d="M ${f(x)} ${f(y)} q ${f(dx * .2)} ${f(dy * .7)} ${f(dx * r)} ${f(dy * r)}" fill="none" stroke="${rc}" stroke-width="4" stroke-linecap="round" opacity=".85"/>`; }); }
    // ---- the pin
    if (kP >= 0) { const pp = eo(kP / .32), hk = (kP % 1.4) / 1.4, dy = -(1 - pp) * 70;
      s += `<circle cx="${f(PX)}" cy="${f(PY)}" r="${f(8 + hk * 40)}" fill="none" stroke="${C.yel}" stroke-width="4" opacity="${f(pp * (.9 - .9 * hk))}"/>`;
      s += `<g transform="translate(${f(PX)} ${f(PY + dy)}) scale(.62)" opacity="${f(cl(pp * 3))}"><path d="M 0 0 C -7 -16 -26 -28 -26 -46 A 26 26 0 1 1 26 -46 C 26 -28 7 -16 0 0 Z" fill="#E11D2E" stroke="#fff" stroke-width="5"/><circle cx="0" cy="-46" r="9" fill="#fff"/></g>`;
      if (P.pinLab) s += tag(PX, PY + 34, P.pinLab, C.yel, 'middle', 21, f(eo((kP - .15) / .3))); }
    // ---- turbos made here travel along the root to the engine
    if (kG >= 0) for (let j = 0; j < 3; j++) { const u = 1 - ((kG * .42 + j / 3) % 1), [x, y] = rootPt(u), op = cl(u / .08) * cl((1 - u) / .08);
      s += `<g opacity="${f(op)}"><circle cx="${f(x)}" cy="${f(y)}" r="15" fill="${C.bg}" stroke="${C.grn}" stroke-width="4"/><circle cx="${f(x)}" cy="${f(y)}" r="5.5" fill="${C.grn}"/></g>`; }
    return s;
  }

  // ---------- VAG 2.0 Euro 6 (150 CP): exhaust-gas treatment with the low-pressure EGR loop taken after the DPF (14.11.2026) ----------
  // 914 x 360. states: 'ok' gases flow engine -> turbo -> DPF, part of them return through the EGR cooler + EGR valve to the intake ·
  // 'dpfErr' DPF efficiency fault · 'egr' cause: EGR valve · 'cooler' cause: EGR valve + EGR cooler · 'engine' ignored -> destroyed engine ·
  // 'ignore' the whole recirculation loop pulses · 'swap' DPF replaced · 'swapErr' because of the efficiency fault · 'real' the real cause was the gas cooler
  function vagEgrDpf(tl, ph, pt, P) {
    const st = typeof ph === 'string' ? ph : (P.states || ['ok', 'dpfErr', 'egr', 'cooler', 'engine', 'ignore'])[ph] || 'ok';
    const errDpf = st !== 'ok', egrBad = ['egr', 'cooler', 'engine', 'ignore'].includes(st), coolBad = ['cooler', 'engine', 'ignore', 'real'].includes(st);
    const engBad = st === 'engine' || st === 'ignore', swap = st === 'swap' || st === 'swapErr' || st === 'real', loopHot = st === 'ignore';
    const pulse = .5 + .5 * Math.sin(tl * 8), inP = eo(pt / .45); let s = '';
    const EY = 250, LY = 62, IX = 70, TX = 740;
    // ---- pipes (drawn first)
    const loopCol = loopHot ? C.red : (egrBad || coolBad) ? 'rgba(255,75,75,.55)' : C.cyD;
    s += `<path d="M 204 ${EY} L 420 ${EY}" stroke="${C.steelD}" stroke-width="34" opacity=".55"/><path d="M 650 ${EY} L 900 ${EY}" stroke="${C.steelD}" stroke-width="30" opacity=".55"/>`;
    s += `<path d="M ${TX} ${EY} L ${TX} ${LY} L ${IX} ${LY} L ${IX} 152" fill="none" stroke="${loopCol}" stroke-width="${loopHot ? f(22 + 4 * pulse) : 22}" stroke-linejoin="round" opacity="${loopHot ? f(.55 + .35 * pulse) : .8}"/>`;
    s += `<path d="M 0 112 L ${IX - 12} 112" stroke="${C.cy}" stroke-width="16" opacity=".3"/>` + T(6, 96, 'AER', { s: 14, c: C.cy });
    s += T(888, EY - 26, 'EȘAPAMENT', { s: 14, c: C.dim, a: 'end' }) + ARW(846, EY, 902, EY, C.dim, 4, 12);
    // ---- engine block (4 cylinders)
    s += `<rect x="24" y="152" width="180" height="164" rx="16" fill="${C.body2}" stroke="${engBad ? C.red : C.cy}" stroke-width="5"/>`;
    for (let i = 0; i < 4; i++) { const x = 40 + i * 38, py = 176 + 46 * (.5 + .5 * Math.sin(tl * (engBad ? 3 : 9) + i * Math.PI / 2)) + (engBad ? 3 * Math.sin(tl * 37 + i) : 0);
      s += `<rect x="${x}" y="168" width="30" height="92" rx="4" fill="${C.bg}" stroke="${C.cyD}" stroke-width="3"/><rect x="${x + 3}" y="${f(py)}" width="24" height="24" rx="3" fill="${C.steelD}" stroke="${C.steel}" stroke-width="2"/>`; }
    s += T(114, 300, 'MOTOR', { s: 22, a: 'middle', c: engBad ? C.red : C.w });
    if (engBad) { const k = st === 'engine' ? inP : 1;
      s += `<rect x="28" y="156" width="172" height="156" rx="13" fill="${C.red}" opacity="${f(.2 * k * (.6 + .4 * pulse))}"/>`;
      s += `<path d="M 138 154 L 124 190 L 146 212 L 126 246 L 150 276 L 136 314" fill="none" stroke="${C.red}" stroke-width="6" stroke-linejoin="round" stroke-dasharray="220" stroke-dashoffset="${f(220 * (1 - k))}"/>`;
      s += `<g transform="translate(114 222) rotate(-8) scale(${f(.6 + .4 * k)})" opacity="${f(k)}"><rect x="-92" y="-22" width="184" height="44" rx="8" fill="rgba(7,20,37,.92)" stroke="${C.red}" stroke-width="4"/>` + T(0, 8, 'DISTRUS', { s: 25, a: 'middle', c: C.red, ls: 3 }) + '</g>'; }
    // ---- turbo on the exhaust side
    const UX = 300, spin = tl * (st === 'ok' ? 9 : 5);
    s += `<circle cx="${UX}" cy="${EY}" r="44" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    for (let i = 0; i < 7; i++) { const a = spin + i * 2 * Math.PI / 7;
      s += `<path d="M ${UX} ${EY} Q ${f(UX + 20 * Math.cos(a + .5))} ${f(EY + 20 * Math.sin(a + .5))} ${f(UX + 30 * Math.cos(a))} ${f(EY + 30 * Math.sin(a))}" fill="none" stroke="${C.steel}" stroke-width="4" stroke-linecap="round"/>`; }
    s += `<circle cx="${UX}" cy="${EY}" r="7" fill="${C.steel}"/>` + T(UX, 318, 'TURBO', { s: 15, a: 'middle', c: C.dim });
    // ---- DPF canister
    const DX0 = 420, DX1 = 650, DY0 = 196, DY1 = 304, dCol = swap ? C.grn : st === 'dpfErr' ? C.red : errDpf ? C.yel : C.cy;
    const drp = st === 'swap' ? eo(pt / .5) : 1;
    s += `<g transform="translate(0 ${f(-70 * (1 - drp))})" opacity="${f(drp)}"><rect x="${DX0}" y="${DY0}" width="${DX1 - DX0}" height="${DY1 - DY0}" rx="20" fill="${swap ? '#0F2A1B' : '#0B0F16'}" stroke="${dCol}" stroke-width="${st === 'dpfErr' ? f(5 + 3 * pulse) : 5}"/>`;
    for (let i = 1; i < 5; i++) { const y = DY0 + i * (DY1 - DY0) / 5; s += `<line x1="${DX0 + 14}" y1="${f(y)}" x2="${DX1 - 14}" y2="${f(y)}" stroke="${swap ? 'rgba(74,222,128,.4)' : '#34404F'}" stroke-width="3" stroke-dasharray="14 8"/>`; }
    s += T((DX0 + DX1) / 2, EY + 12, 'DPF', { s: 34, a: 'middle', c: swap ? C.grn : C.w, ls: 4 }) + '</g>';
    if (swap) { const k = st === 'swap' ? cl((pt - .35) / .3) : 1;
      s += `<g opacity="${f(k)}">` + tag(DX0 + 58, DY1 + 2, st === 'real' ? 'SCHIMBAT DE POMANĂ' : 'DPF NOU', st === 'real' ? C.red : C.grn, 'start', 15) + emoji(DX0 + 28, DY1 + 2, 40, 'wrench') + '</g>'; }
    // fault badge on the DPF
    if (errDpf) { const bx = DX1 - 6, by = DY0 + 2, sc = st === 'dpfErr' ? 1 + .14 * pulse : st === 'swapErr' ? 1.25 + .2 * pulse : swap ? 1 + .1 * pulse : 1;
      s += `<g transform="translate(${bx} ${by}) scale(${f(sc)})"><circle r="23" fill="${C.red}"/>` + T(0, 10, '!', { s: 32, a: 'middle', c: '#fff' }) + '</g>';
      s += tag((DX0 + DX1) / 2 - 14, DY0 - 24, 'EROARE: EFICIENȚĂ DPF', C.red, 'middle', 15, st === 'dpfErr' ? cl(pt / .25) : 1); }
    // ---- EGR cooler (on the loop, right after the take-off) and EGR valve
    const CX0 = 548, CX1 = 700, CY0 = 26, CY1 = 98, cCol = coolBad ? C.red : C.cy;
    s += `<rect x="${CX0}" y="${CY0}" width="${CX1 - CX0}" height="${CY1 - CY0}" rx="12" fill="${C.body}" stroke="${cCol}" stroke-width="${coolBad ? f(5 + 2.5 * pulse) : 5}"/>`;
    for (let i = 0; i < 5; i++) { const y = CY0 + 12 + i * 12; s += `<line x1="${CX0 + 10}" y1="${y}" x2="${CX1 - 10}" y2="${y}" stroke="${coolBad ? 'rgba(255,75,75,.55)' : C.cyD}" stroke-width="5" stroke-linecap="round"/>`; }
    if (coolBad) for (let i = 0; i < 26; i++) { const k = st === 'cooler' ? cl((pt - i * .03) / .3) : 1; s += `<circle cx="${f(CX0 + 14 + rnd(i) * (CX1 - CX0 - 28))}" cy="${f(CY0 + 10 + rnd(i + 40) * (CY1 - CY0 - 20))}" r="${f((4 + 4 * rnd(i + 9)) * k)}" fill="#0A0A0A" stroke="#555" stroke-width="1.2"/>`; }
    s += T((CX0 + CX1) / 2, CY1 + 25, 'RĂCITOR EGR', { s: 18, a: 'middle', c: coolBad ? C.red : C.cy });
    const VX = 330, vCol = egrBad ? C.red : C.cy, open = egrBad ? .9 : .35 + .3 * Math.sin(tl * 1.4);
    s += `<circle cx="${VX}" cy="${LY}" r="34" fill="${C.body}" stroke="${vCol}" stroke-width="${egrBad ? f(5 + 2.5 * pulse) : 5}"/>`;
    s += `<line x1="${f(VX - 25 * Math.cos(open * 1.4))}" y1="${f(LY - 25 * Math.sin(open * 1.4))}" x2="${f(VX + 25 * Math.cos(open * 1.4))}" y2="${f(LY + 25 * Math.sin(open * 1.4))}" stroke="${C.w}" stroke-width="7" stroke-linecap="round"/>`;
    if (egrBad) for (let i = 0; i < 9; i++) { const a = rad(i * 40 + 10), k = st === 'egr' ? cl((pt - i * .04) / .3) : 1; s += `<circle cx="${f(VX + Math.cos(a) * 25)}" cy="${f(LY + Math.sin(a) * 25)}" r="${f(6.5 * k)}" fill="#0A0A0A" stroke="#555" stroke-width="1.2"/>`; }
    s += T(VX, CY1 + 25, 'SUPAPĂ EGR', { s: 18, a: 'middle', c: egrBad ? C.red : C.cy });
    s += T(IX + 20, 140, 'ADMISIE', { s: 14, c: C.dim });
    // ---- particles: soot before the DPF, clean gas after it, recirculated gas on the loop, fresh air into the intake
    for (let j = 0; j < 9; j++) { const k = (tl * .5 + j / 9) % 1, x = lerp(206, DX0 - 6, k); if (Math.abs(x - UX) < 46) continue;
      s += `<circle cx="${f(x)}" cy="${f(EY + 9 * Math.sin(j * 1.9))}" r="6" fill="#0A0A0A" stroke="#aaa" stroke-width="1.5"/>`; }
    for (let j = 0; j < 6; j++) { const k = (tl * .5 + j / 6) % 1; s += `<circle cx="${f(lerp(DX1 + 6, 898, k))}" cy="${f(EY + 8 * Math.sin(j * 2.3))}" r="5" fill="${C.smoke}" opacity="${f(.85 * (1 - .5 * k))}"/>`; }
    const slow = coolBad ? .16 : egrBad ? .3 : .42, nL = 11;
    for (let j = 0; j < nL; j++) { let k = (tl * slow + j / nL) % 1; if (coolBad) k = Math.pow(k, 1.9);   // gas piles up in front of the clogged cooler
      const L1 = EY - LY, L2 = TX - IX, L3 = 152 - LY, d = k * (L1 + L2 + L3); let x, y;
      if (d < L1) { x = TX; y = EY - d; } else if (d < L1 + L2) { x = TX - (d - L1); y = LY; } else { x = IX; y = LY + (d - L1 - L2); }
      if (x > CX0 && x < CX1 && y === LY) continue;
      const cooled = x < CX0 || x === IX; s += `<circle cx="${f(x)}" cy="${f(y)}" r="6" fill="${cooled ? C.cy : C.org}" opacity=".9"/>`; }
    for (let j = 0; j < 3; j++) { const k = (tl * .6 + j / 3) % 1; s += `<circle cx="${f(lerp(4, IX - 14, k))}" cy="112" r="5" fill="${C.cy}"/>`; }
    // ---- cause arrows: valve / cooler -> the DPF fault badge
    const cause = (x0, y0, on) => { if (!on) return ''; const x1 = DX1 - 12, y1 = DY0 - 46, k = eo(on);
      return `<path d="M ${x0} ${y0} L ${f(lerp(x0, x1, k))} ${f(lerp(y0, y1, k))}" stroke="${C.red}" stroke-width="5" stroke-dasharray="12 8" stroke-dashoffset="${f(-tl * 60)}" stroke-linecap="round"/>`; };
    if (st === 'egr' || st === 'cooler') s += cause(VX + 34, LY + 26, st === 'egr' ? cl(pt / .5) : 1);
    if (st === 'cooler' || st === 'real') s += cause((CX0 + CX1) / 2 - 20, CY1 + 34, cl(pt / .5));
    if (egrBad && !loopHot && st !== 'engine') s += tag(VX, LY - 50 + 3, 'CAUZA', C.red, 'middle', 14, st === 'egr' ? cl(pt / .25) : 1);
    if (coolBad && !loopHot && st !== 'engine') s += tag(CX1 + 62, LY, st === 'real' ? 'CAUZA REALĂ' : 'CAUZA', C.red, 'middle', 14, (st === 'cooler' || st === 'real') ? cl(pt / .25) : 1);
    const L = Object.assign({ ok: ['O PARTE DIN GAZE SE ÎNTORC, RĂCITE, ÎN ADMISIE', C.cy], dpfErr: ['EROARE DE EFICIENȚĂ PE DPF', C.red], egr: ['CAUZA: EGR-UL', C.red],
      cooler: ['CAUZA: EGR-UL + RĂCITORUL DE EGR', C.red], engine: ['IGNORATE › MOTOR DISTRUS', C.red], ignore: ['NU IGNORA PARTEA DE RECIRCULARE', C.yel],
      swap: ['DPF-UL A FOST SCHIMBAT', C.yel], swapErr: ['PENTRU CĂ AVEA EROARE PE EFICIENȚĂ', C.red], real: ['PROBLEMA ERA PE RĂCITORUL DE GAZE', C.yel] }, P.labels || {})[st];
    s += tag(560, 340, L[0], L[1], 'middle', 17, cl(pt / .25));
    return s;
  }

  // ---------- "watercooler" = charge-air cooler cooled with coolant (VAG 2.0 Euro 6, 14.11.2026) ----------
  // 914 x 360. states: 'ok' hot air from the turbo is cooled with coolant · 'crack' the cooler cracks, coolant gets into the intake air ·
  // 'consume' the engine burns coolant, the level in the tank falls (P.fall = seconds) · 'recon' engines were reconditioned ·
  // 'where' because coolant was found in various places · 'trace' where did it come from · 'source' from the cracked watercooler
  function waterCooler(tl, ph, pt, P) {
    const st = typeof ph === 'string' ? ph : (P.states || ['ok', 'crack', 'consume'])[ph] || 'ok';
    const late = ['recon', 'where', 'trace', 'source'].includes(st), src = st === 'source', crack = st === 'crack' || st === 'consume' || src;
    const pulse = .5 + .5 * Math.sin(tl * 8); let s = '';
    const AY = 208, UX = 104, WX0 = 292, WX1 = 548, WY0 = 128, WY1 = 288, EX0 = 690, EX1 = 892, EY0 = 118, EY1 = 306;
    // ---- air pipes
    s += `<path d="M ${UX + 60} ${AY} L ${WX0} ${AY}" stroke="${C.org}" stroke-width="34" opacity=".28"/><path d="M ${WX1} ${AY} L ${EX0} ${AY}" stroke="${C.cy}" stroke-width="34" opacity=".28"/>`;
    s += T((UX + 60 + WX0) / 2, AY - 28, 'AER CALD', { s: 14, a: 'middle', c: C.org }) + T((WX1 + EX0) / 2, AY - 28, 'ADMISIE', { s: 14, a: 'middle', c: C.cy });
    // ---- turbo (compressor)
    s += `<circle cx="${UX}" cy="${AY}" r="72" fill="${C.body2}" stroke="${C.cy}" stroke-width="5"/>`;
    for (let i = 0; i < 9; i++) { const a = tl * 9 + i * 2 * Math.PI / 9;
      s += `<path d="M ${UX} ${AY} Q ${f(UX + 34 * Math.cos(a + .5))} ${f(AY + 34 * Math.sin(a + .5))} ${f(UX + 52 * Math.cos(a))} ${f(AY + 52 * Math.sin(a))}" fill="none" stroke="${C.steel}" stroke-width="5" stroke-linecap="round"/>`; }
    s += `<circle cx="${UX}" cy="${AY}" r="10" fill="${C.steel}"/>` + T(UX, 312, 'TURBO', { s: 17, a: 'middle', c: C.dim });
    // ---- coolant tank + hose to the cooler
    const KX = 600, KY = 22, KW = 76, KH = 86;
    let lvl = .8; if (st === 'consume') lvl = lerp(.8, .2, eio(pt / (P.fall || 2.6))); else if (late) lvl = .2; else if (st === 'crack') lvl = lerp(.8, .72, cl(pt / 1.5));
    const low = lvl < .34;
    s += `<path d="M ${KX + 10} ${KY + KH} L ${KX + 10} ${KY + KH + 14} L ${WX1 - 24} ${KY + KH + 14} L ${WX1 - 24} ${WY0}" fill="none" stroke="${C.grn}" stroke-width="9" stroke-linejoin="round" opacity=".55"/>`;
    s += `<rect x="${KX}" y="${KY}" width="${KW}" height="${KH}" rx="12" fill="${C.body}" stroke="${low ? C.red : C.grn}" stroke-width="${low ? f(4 + 2 * pulse) : 4}"/>`;
    s += `<rect x="${KX + 5}" y="${f(KY + 5 + (KH - 10) * (1 - lvl))}" width="${KW - 10}" height="${f((KH - 10) * lvl)}" rx="7" fill="${C.grn}" opacity=".8"/>`;
    s += `<line x1="${KX + KW}" y1="${KY + 18}" x2="${KX + KW + 12}" y2="${KY + 18}" stroke="${C.dim}" stroke-width="3"/><line x1="${KX + KW}" y1="${KY + 66}" x2="${KX + KW + 12}" y2="${KY + 66}" stroke="${low ? C.red : C.dim}" stroke-width="3"/>`;
    s += T(KX + KW + 18, KY + 23, 'MAX', { s: 13, c: C.dim }) + T(KX + KW + 18, KY + 71, 'MIN', { s: 13, c: low ? C.red : C.dim });
    s += T(KX + KW + 18, KY + 47, 'ANTIGEL', { s: 15, c: low ? C.red : C.grn });
    if (st === 'consume' || late) s += ARW(KX - 18, KY + 20, KX - 18, KY + 66, C.red, 5, 14);
    // ---- watercooler core: vertical coolant tubes, air passes between them
    s += `<rect x="${WX0}" y="${WY0}" width="${WX1 - WX0}" height="${WY1 - WY0}" rx="16" fill="${C.body}" stroke="${src ? C.red : crack ? C.org : C.cy}" stroke-width="${src ? f(6 + 4 * pulse) : 6}"/>`;
    for (let i = 0; i < 7; i++) { const x = WX0 + 28 + i * 33.5;
      s += `<rect x="${f(x - 8)}" y="${WY0 + 12}" width="16" height="${WY1 - WY0 - 24}" rx="7" fill="rgba(74,222,128,.22)" stroke="${C.grn}" stroke-width="2.5"/>`;
      for (let j = 0; j < 3; j++) { const k = (tl * .5 + j / 3 + i * .13) % 1; s += `<circle cx="${f(x)}" cy="${f(lerp(WY0 + 20, WY1 - 20, i % 2 ? 1 - k : k))}" r="4.5" fill="${C.grn}"/>`; } }
    s += T((WX0 + WX1) / 2, WY0 - 14, 'WATERCOOLER', { s: 20, a: 'middle', c: src ? C.red : C.w, ls: 2 });
    s += T((WX0 + WX1) / 2, WY1 + 24, 'RĂCITOR DE AER CU ANTIGEL', { s: 14, a: 'middle', c: C.dim });
    // ---- air particles: hot (orange) in, cooled (cyan) out
    for (let j = 0; j < 7; j++) { const k = (tl * .6 + j / 7) % 1; s += `<circle cx="${f(lerp(UX + 66, WX0 - 4, k))}" cy="${f(AY + 9 * Math.sin(j * 2.1))}" r="6" fill="${C.org}"/>`; }
    for (let j = 0; j < 6; j++) { const k = (tl * .6 + j / 6) % 1; s += `<circle cx="${f(lerp(WX1 + 4, EX0 - 4, k))}" cy="${f(AY + 9 * Math.sin(j * 1.7))}" r="6" fill="${C.cy}"/>`; }
    // ---- engine block
    s += `<rect x="${EX0}" y="${EY0}" width="${EX1 - EX0}" height="${EY1 - EY0}" rx="16" fill="${C.body2}" stroke="${late && !src ? C.yel : C.cy}" stroke-width="5"/>`;
    for (let i = 0; i < 4; i++) { const x = EX0 + 18 + i * 43, py = EY0 + 26 + 56 * (.5 + .5 * Math.sin(tl * 9 + i * Math.PI / 2));
      s += `<rect x="${x}" y="${EY0 + 18}" width="34" height="108" rx="4" fill="${C.bg}" stroke="${C.cyD}" stroke-width="3"/><rect x="${x + 3}" y="${f(py)}" width="28" height="26" rx="3" fill="${C.steelD}" stroke="${C.steel}" stroke-width="2"/>`; }
    s += T((EX0 + EX1) / 2, EY1 - 18, 'MOTOR', { s: 22, a: 'middle', c: C.w });
    // ---- crack on the cooler + coolant drops carried by the intake air into the engine
    const KRX = WX1 - 30, KRY = AY + 6;
    if (crack) { const k = st === 'crack' ? eo(pt / .35) : 1;
      s += `<path d="M ${KRX - 12} ${KRY - 46} L ${KRX + 6} ${KRY - 24} L ${KRX - 9} ${KRY - 4} L ${KRX + 9} ${KRY + 18} L ${KRX - 6} ${KRY + 42}" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" stroke-dasharray="130" stroke-dashoffset="${f(130 * (1 - k))}"/>`;
      if (st === 'crack' && pt < .6) s += spark(KRX, KRY, pt * 3, C.yel, 7, 16 + 30 * pt);
      const nD = st === 'crack' ? 5 : 8;
      for (let j = 0; j < nD; j++) { const q = (tl * .45 + j / nD) % 1; if (st === 'crack' && q > cl(pt / 1.4)) continue;
        const x = lerp(KRX + 6, EX0 + 30 + (j % 4) * 43, q), y = lerp(KRY, EY0 + 60, Math.pow(q, 2)) + 10 * Math.sin(j * 2.4) * (1 - q);
        s += drop(x, y, 7, C.grn, .95); } }
    // ---- late states: engine reconditioned ('recon'), coolant spotted in several places ('where'), traced back ('trace') to the crack ('source')
    if (late) { const spots = [[EX0 + 24, EY1 - 30], [EX1 - 24, EY1 - 30], [EX0 - 34, AY + 34], [EX0 + 101, EY0 - 14]];
      const kS = st === 'recon' ? eo(pt / .35) : 1;
      s += `<g transform="translate(${(EX0 + EX1) / 2} ${EY0 + 74}) rotate(-7) scale(${f(.6 + .4 * kS)})" opacity="${f(kS * (src ? .45 : 1))}"><rect x="-97" y="-21" width="194" height="42" rx="8" fill="rgba(7,20,37,.94)" stroke="${C.yel}" stroke-width="4"/>` + T(0, 7, 'RECONDIȚIONAT', { s: 18, a: 'middle', c: C.yel, ls: 1.5 }) + '</g>';
      s += `<g opacity="${f(kS)}">` + emoji(EX0 + 4, EY0 + 40, 46, 'wrench') + '</g>';
      if (st !== 'recon') spots.forEach(([x, y], i) => { const k = st === 'where' ? cl((pt - i * .3) / .3) : 1; if (k <= 0) return;
        if (st === 'trace' || src) { const d = src ? 1 : cl((pt - i * .12) / 1.9);
          s += `<path d="M ${x} ${y - 16} L ${f(lerp(x, KRX + 10, eio(d)))} ${f(lerp(y - 16, KRY, eio(d)))}" stroke="${src ? C.red : C.yel}" stroke-width="4" stroke-dasharray="10 8" stroke-dashoffset="${f(tl * 50)}" stroke-linecap="round" opacity=".9"/>`; }
        s += drop(x, y, 11 * eo(k), C.grn, 1);
        if (!src) s += `<circle cx="${x + 20}" cy="${y - 22}" r="${f(13 * eo(k))}" fill="${C.yel}"/>` + T(x + 20, y - 16, '?', { s: 19, a: 'middle', c: '#000', op: f(k) }); });
      if (st === 'trace') s += `<circle cx="${KRX}" cy="${KRY}" r="${f(30 + 6 * pulse)}" fill="${C.yel}" opacity="${f(.9 * cl((pt - 1.2) / .4))}"/>` + T(KRX, KRY + 15, '?', { s: 42, a: 'middle', c: '#000', op: f(cl((pt - 1.2) / .4)) });
      if (src) s += `<circle cx="${KRX}" cy="${KRY}" r="${f(58 + 8 * pulse)}" fill="none" stroke="${C.red}" stroke-width="6" opacity="${f(cl(pt / .3))}"/>` + tag(KRX - 96, WY0 + 28, 'SPART', C.red, 'middle', 17, cl(pt / .3)); }
    const L = Object.assign({ ok: ['RĂCEȘTE AERUL DE LA TURBO CU ANTIGEL', C.cy], crack: ['SE CRAPĂ › ANTIGELUL INTRĂ ÎN ADMISIE', C.red], consume: ['MOTORUL ÎNCEPE SĂ CONSUME ANTIGEL', C.red],
      recon: ['MOTOARE RECONDIȚIONATE...', C.yel], where: ['...PENTRU CĂ EXISTA ANTIGEL PRIN DIFERITE LOCURI', C.yel], trace: ['DE UNDE VENEA ANTIGELUL?', C.yel],
      source: ['DIN WATERCOOLERUL SPART', C.red] }, P.labels || {})[st];
    s += tag(457, 340, L[0], L[1], 'middle', 17, cl(pt / .25));
    return s;
  }

  // ---------- DPF reconditioning: the whole ceramic monolith is replaced inside the original canister (17.11.2026) ----------
  // 914 x 360. states: 'swap' the canister is opened, the old monolith comes out, a new one goes in, the canister is welded back ·
  // 'upgrade' the new monolith is also an upgrade. P (absolute reel seconds, all optional): open, out, in, close, weld, up (the UPGRADE badge).
  // P.labels overrides the bottom tag per phase (out / in / done / upgrade); P.shell = the tag above the canister.
  const HCP = (id, base, dark, n = 15) => `<pattern id="${id}" width="${n}" height="${n}" patternUnits="userSpaceOnUse"><rect width="${n}" height="${n}" fill="${base}"/><rect x="${f(n * .22)}" y="${f(n * .22)}" width="${f(n * .56)}" height="${f(n * .56)}" rx="2" fill="${dark}"/></pattern>`;  // filter face: a grid of channel openings
  function dpfRecon(tl, ph, pt, P, t) {
    const st = typeof ph === 'string' ? ph : (P.states || ['swap', 'upgrade'])[ph] || 'swap';
    const up = st === 'upgrade', T0 = t - tl, tm = (k, d) => P[k] != null ? P[k] : T0 + d;
    const kOpen = up ? 1 : eio((t - tm('open', .15)) / .36), kOut = up ? 1 : eio((t - tm('out', .55)) / .8), kIn = up ? 1 : eio((t - tm('in', 1.5)) / .7),
      kClose = up ? 1 : eio((t - tm('close', 2.25)) / .36), kW = up ? 1 : cl((t - tm('weld', 2.65)) / .5);
    const X0 = 150, X1 = 560, Y0 = 96, Y1 = 250, YM = (Y0 + Y1) / 2, CX = X0 + 18, CW = X1 - X0 - 36, CY0 = Y0 + 12, CH = Y1 - Y0 - 24, pulse = .5 + .5 * Math.sin(tl * 8);
    const open = kOpen * (1 - kClose); let s = '';
    // inlet pipe + cone (fixed) and the shell walls
    s += `<path d="M 14 ${YM - 23} L 96 ${YM - 23} L ${X0} ${Y0} L ${X0} ${Y1} L 96 ${YM + 23} L 14 ${YM + 23}" fill="${C.body}" stroke="${C.cy}" stroke-width="5" stroke-linejoin="round"/>`;
    s += `<rect x="${X0}" y="${Y0}" width="${X1 - X0}" height="${Y1 - Y0}" fill="${C.bg}" opacity=".9"/>`;
    s += `<path d="M ${X0} ${Y0} L ${X1} ${Y0} M ${X0} ${Y1} L ${X1} ${Y1}" stroke="${C.cy}" stroke-width="7" stroke-linecap="round"/>`;
    // the monolith, side section: 'old' = cracked + melted, 'new' = clean
    const core = (dx, op, kind) => { if (op <= .01) return ''; const x = CX + dx, old = kind === 'old'; let g = `<g opacity="${f(op)}">`;
      g += `<rect x="${f(x)}" y="${CY0}" width="${CW}" height="${CH}" rx="9" fill="${old ? '#B4574F' : '#D5DEE8'}" stroke="${old ? C.red : C.grn}" stroke-width="5"/>`;
      for (let i = 1; i < 9; i++) g += `<line x1="${f(x + 6)}" y1="${f(CY0 + i * CH / 9)}" x2="${f(x + CW - 6)}" y2="${f(CY0 + i * CH / 9)}" stroke="${old ? '#6E2C27' : '#8FA2B5'}" stroke-width="2.5"/>`;
      if (old) { g += `<path d="M ${f(x + CW * .28)} ${CY0 + 3} l 14 20 l -16 20 l 20 22 l -12 22 l 16 22 l -9 18" fill="none" stroke="#12080A" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>`;
        g += `<path d="M ${f(x + CW * .60)} ${f(CY0 + CH * .30)} c 22 -16 54 -10 62 12 c 10 24 -8 48 -36 48 c -30 2 -48 -36 -26 -60 Z" fill="#160A08" stroke="${C.org}" stroke-width="4"/>`; }
      else g += `<rect x="${f(x + 3)}" y="${CY0 + 3}" width="${CW - 6}" height="${CH - 6}" rx="7" fill="${C.grn}" opacity="${f(.08 + .08 * pulse)}"/>`;
      return g + '</g>'; };
    const dxO = 470 * kOut, opO = 1 - cl((kOut - .4) / .5), dxN = 470 * (1 - kIn), opN = kOut >= 1 || kIn > 0 ? cl(kIn / .25) : 0;
    s += core(dxO, opO, 'old') + core(dxN, opN, 'new');
    if (opO > .01) s += tag(CX + CW / 2 + dxO, Y1 + 34, P.oldName || 'MONOLIT VECHI', C.red, 'middle', 16, opO) + (kOut > .25 ? `<g opacity="${f(opO)}">` + xmark(CX + CW * .5 + dxO, YM, 26, C.red, 9) + '</g>' : '');
    if (opN > .01) s += tag(CX + CW / 2 + dxN, Y1 + 34, P.newName || 'MONOLIT NOU', C.grn, 'middle', 16, opN);
    // outlet cap: comes off, then goes back on and is welded
    s += `<g transform="translate(${f(250 * open)} 0)" opacity="${f(1 - .92 * open)}"><path d="M ${X1} ${Y0} L ${X1 + 54} ${YM - 23} L ${X1 + 140} ${YM - 23} L ${X1 + 140} ${YM + 23} L ${X1 + 54} ${YM + 23} L ${X1} ${Y1} Z" fill="${C.body}" stroke="${C.cy}" stroke-width="5" stroke-linejoin="round"/></g>`;
    if (kW > 0) { const yw = lerp(Y0, Y1, kW);
      s += `<line x1="${X1}" y1="${Y0}" x2="${X1}" y2="${f(yw)}" stroke="#F4F8FC" stroke-width="8" stroke-dasharray="6 5"/>`;
      if (kW < 1) s += glowC(X1, yw, 26, C.yel, .35) + spark(X1, yw, tl * 11, C.yel, 7, 26) + spark(X1, yw, -tl * 7, '#fff', 5, 14); }
    // gas through the filter while it is closed
    if (open < .03 && (kOpen < .03 || kW >= 1)) for (let j = 0; j < 8; j++) { const k = (tl * .45 + j / 8) % 1, x = lerp(18, X1 + 136, k); if (x > X0 - 30 && x < X1 + 40) continue;
      s += `<circle cx="${f(x)}" cy="${f(YM + 9 * Math.sin(j * 2.1))}" r="5" fill="${C.cy}" opacity=".85"/>`; }
    s += tag((X0 + X1) / 2, 50, P.shell || 'FILTRU ORIGINAL', C.cy, 'middle', 17);
    // right side: done / upgrade
    const BX = 794;
    if (!up && kW >= 1) { const k = eo((t - tm('weld', 2.65) - .5) / .3); s += `<g transform="translate(${BX} ${YM}) scale(${f(.5 + .5 * k)})" opacity="${f(k)}"><circle r="40" fill="rgba(7,20,37,.94)" stroke="${C.grn}" stroke-width="5"/>` + check(0, 2, 20, C.grn, 9) + '</g>'; }
    if (up) { const ku = eo((t - (P.up != null ? P.up : t - pt + .2)) / .32);
      if (ku > 0) { s += `<g transform="translate(${BX} ${YM}) scale(${f(.55 + .45 * ku)})" opacity="${f(ku)}"><rect x="-104" y="-34" width="208" height="68" rx="14" fill="rgba(7,20,37,.94)" stroke="${C.grn}" stroke-width="5"/>` + T(0, 13, P.badge || 'UPGRADE', { s: 36, a: 'middle', c: C.grn, ls: 3 }) + '</g>';
        for (let i = 0; i < 3; i++) { const k = (tl * .9 + i / 3) % 1; s += `<path d="M ${BX - 22} ${f(YM - 50 - k * 36)} l 22 -18 l 22 18" fill="none" stroke="${C.grn}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" opacity="${f(ku * (1 - k))}"/>`; } }
      else s += `<g transform="translate(${BX} ${YM})"><circle r="40" fill="rgba(7,20,37,.94)" stroke="${C.grn}" stroke-width="5"/>` + check(0, 2, 20, C.grn, 9) + '</g>'; }
    const phs = up ? 'upgrade' : t < tm('in', 1.5) ? 'out' : kW < 1 ? 'in' : 'done';
    const L = Object.assign({ out: ['SE SCOATE MONOLITUL VECHI', C.red], in: ['INTRĂ MONOLITUL CERAMIC NOU', C.grn], done: ['RECONDIȚIONAT COMPLET', C.grn], upgrade: ['PE LÂNGĂ ASTA: UN UPGRADE', C.grn] }, P.labels || {})[phs];
    s += tag(457, 336, L[0], L[1], 'middle', 17);
    return s;
  }

  // ---------- DPF core material: the old core (cordierite) vs the new core (silicon carbide) (17.11.2026) ----------
  // 914 x 360. states: 'old' the old core · 'new' the new core appears next to it · 'retro' "the way it used to be made" ·
  // 'melt' both are heated: the old material melts, the new one holds · 'crack' the old material cracks, the new one holds.
  // P.names = [[tag, material], [tag, material]] · P.retro = the small tag of the 'retro' state · P.melt / P.crack = absolute reel seconds of the two damages ·
  // P.labels = { melt: [old, new], crack: [old, new] } overrides the result tags under the cores.
  function coreMaterial(tl, ph, pt, P, t) {
    const st = typeof ph === 'string' ? ph : (P.states || ['old', 'new', 'retro', 'melt', 'crack'])[ph] || 'old';
    const hasNew = st !== 'old', heat = st === 'melt' || st === 'crack', crk = st === 'crack';
    const kOld = st === 'old' ? eo(pt / .4) : 1, kNew = st === 'new' ? eo(pt / .4) : hasNew ? 1 : 0;
    const tM = P.melt != null ? t - P.melt : pt - .3, tC = P.crack != null ? t - P.crack : pt - .15;  // P.melt / P.crack: absolute reel seconds at which the old core starts to melt / to crack
    const kHeat = st === 'melt' ? cl(pt / .7) : crk ? 1 : 0, kMelt = st === 'melt' ? cl(tM / 1.3) : crk ? 1 : 0, kCr = crk ? cl(tC / 1.3) : 0;
    const LX = 208, RX = 706, CY = 180, R = 100, pulse = .5 + .5 * Math.sin(tl * 8); let s = '';
    const N = P.names || [['MIEZ VECHI', 'CORDIERITĂ'], ['MIEZ NOU', 'CARBURĂ DE SILICIU']];
    s += `<defs>${HCP('cmA', '#C96F64', '#7E342F')}${HCP('cmB', '#E6EDF4', '#8C9FB3')}<clipPath id="cmCA"><circle cx="${LX}" cy="${CY}" r="${R - 3}"/></clipPath><clipPath id="cmCB"><circle cx="${RX}" cy="${CY}" r="${R - 3}"/></clipPath></defs>`;
    const pop = (cx, k) => `<g transform="translate(${cx} ${CY}) scale(${f(.4 + .6 * k)}) translate(${-cx} ${-CY})" opacity="${f(cl(k * 2.5))}">`;
    const badge = (cx, good, k) => k <= 0 ? '' : `<g transform="translate(${cx + 74} ${CY - 74}) scale(${f(.4 + .6 * eo(k))})" opacity="${f(cl(k * 3))}"><circle r="25" fill="${good ? '#16A34A' : '#E11D2E'}" stroke="#fff" stroke-width="3"/>` + (good ? check(0, 1, 12, '#fff', 6) : xmark(0, 0, 10, '#fff', 6)) + '</g>';
    // ---- old core (left)
    s += pop(LX, kOld) + `<circle cx="${LX}" cy="${CY}" r="${R}" fill="url(#cmA)" stroke="${heat ? C.red : '#E79A90'}" stroke-width="${heat ? f(6 + 3 * pulse) : 7}"/><g clip-path="url(#cmCA)">`;
    if (kHeat > 0) s += `<circle cx="${LX}" cy="${CY}" r="${R}" fill="${C.org}" opacity="${f(.42 * kHeat * (.8 + .2 * pulse))}"/>`;
    if (kMelt > 0) { const mx = LX - 34, my = CY + 34, mr = 38 * eo(kMelt);
      s += `<path d="M ${f(mx - mr)} ${f(my)} C ${f(mx - mr)} ${f(my - mr * .9)} ${f(mx + mr * .7)} ${f(my - mr * 1.1)} ${f(mx + mr)} ${f(my - mr * .1)} C ${f(mx + mr * 1.2)} ${f(my + mr * .8)} ${f(mx - mr * .3)} ${f(my + mr * 1.1)} ${f(mx - mr)} ${f(my)} Z" fill="#170A07" stroke="${C.yel}" stroke-width="${f(3 + 2 * pulse)}"/>`;
      s += `<circle cx="${f(mx + 62)}" cy="${f(my + 18)}" r="${f(13 * eo(kMelt))}" fill="#170A07" stroke="${C.org}" stroke-width="3"/>`;
      for (let i = 0; i < 3; i++) { const k = (tl * .8 + i / 3) % 1; s += drop(mx - 20 + i * 20, my + mr * .9 + k * 40, 6, C.org, kMelt * (1 - k)); } }
    if (kCr > 0) { const D = 260;
      const CRK = 'fill="none" stroke-linejoin="round" stroke-linecap="round"', c1 = `M ${LX - 62} ${CY - 80} l 30 18 l 6 -22 l 34 30 l 18 -16 l 26 36 l 22 -8 l 28 34`, c2 = `M ${LX + 22} ${CY - 44} l -4 30 l 22 16 l -10 26`;
      [[c1, D, 0], [c2, 110, .55]].forEach(([d, len, dl]) => { const kk = cl((kCr - dl) / (1 - dl));
        s += `<path d="${d}" ${CRK} stroke="#FFE7D6" stroke-width="11" opacity=".5" stroke-dasharray="${len}" stroke-dashoffset="${f(len * (1 - kk))}"/><path d="${d}" ${CRK} stroke="#0B0506" stroke-width="6.5" stroke-dasharray="${len}" stroke-dashoffset="${f(len * (1 - kk))}"/>`; }); }
    s += '</g></g>';
    // ---- new core (right)
    if (!hasNew) s += `<circle cx="${RX}" cy="${CY}" r="${R}" fill="none" stroke="${C.cyD}" stroke-width="4" stroke-dasharray="12 9"/>` + T(RX, CY + 20, '?', { s: 60, a: 'middle', c: C.cyD });
    else { s += pop(RX, kNew) + `<circle cx="${RX}" cy="${CY}" r="${R}" fill="url(#cmB)" stroke="${C.grn}" stroke-width="7"/>`;
      if (kHeat > 0) s += `<circle cx="${RX}" cy="${CY}" r="${R - 3}" fill="${C.org}" opacity="${f(.16 * kHeat * (.8 + .2 * pulse))}"/>`;
      if (heat) s += `<circle cx="${RX}" cy="${CY}" r="${f(R + 9 + 3 * pulse)}" fill="none" stroke="${C.grn}" stroke-width="4" opacity="${f(.55 * kHeat)}"/>`;
      s += '</g>'; }
    // ---- heat: flames under both cores + a thermometer between them
    if (kHeat > 0) { [LX, RX].forEach((cx, q) => { for (let i = 0; i < 9; i++) { const x = cx - 92 + i * 23, h = (30 + 30 * Math.abs(Math.sin(tl * 7 + i * 1.7 + q))) * kHeat, w = 13;
          s += `<path d="M ${f(x - w)} 312 Q ${f(x - w)} ${f(312 - h * .5)} ${f(x)} ${f(312 - h)} Q ${f(x + w)} ${f(312 - h * .5)} ${f(x + w)} 312 Z" fill="${i % 2 ? C.org : C.yel}" opacity="${f(.92 * kHeat)}"/>`; } });
      const TX = 457, TY0 = 92, TY1 = 250, lv = kHeat * (.86 + .04 * pulse);
      s += `<rect x="${TX - 13}" y="${TY0}" width="26" height="${TY1 - TY0 + 14}" rx="13" fill="${C.bg}" stroke="${C.w}" stroke-width="4" opacity="${f(kHeat)}"/><circle cx="${TX}" cy="${TY1 + 22}" r="24" fill="${C.red}" stroke="${C.w}" stroke-width="4" opacity="${f(kHeat)}"/>`;
      s += `<rect x="${TX - 6}" y="${f(TY1 - (TY1 - TY0 - 10) * lv)}" width="12" height="${f((TY1 - TY0 - 10) * lv + 14)}" rx="6" fill="${C.red}"/>`;
      for (let i = 0; i < 5; i++) s += `<line x1="${TX + 18}" y1="${TY0 + 14 + i * 34}" x2="${TX + 30}" y2="${TY0 + 14 + i * 34}" stroke="${C.dim}" stroke-width="3" opacity="${f(kHeat)}"/>`;
      s += T(TX, 74, P.heat || 'CĂLDURĂ', { s: 16, a: 'middle', c: C.org, op: f(kHeat) });
      s += badge(LX, false, st === 'melt' ? (tM - .55) / .3 : 1) + badge(RX, true, st === 'melt' ? (tM - .95) / .3 : 1); }
    else if (hasNew) { const k = st === 'new' ? eo((pt - .25) / .35) : 1;
      s += `<g opacity="${f(k)}">` + ARW(336, CY, lerp(336, 578, k), CY, C.grn, 7, 20) + '</g>' + tag(457, CY - 34, P.arrow || 'UPGRADE', C.grn, 'middle', 19, k);
      if (st === 'retro') s += tag(457, CY + 40, P.retro || 'CA PE VREMURI', C.yel, 'middle', 17, cl(pt / .25)); }
    // ---- names + bottom tag
    s += tag(LX, 38, N[0][0] + ' · ' + N[0][1], heat ? C.red : C.yel, 'middle', 18, cl(kOld * 2));
    if (hasNew) s += tag(RX, 38, N[1][0] + ' · ' + N[1][1], C.grn, 'middle', 18, cl(kNew * 2));
    const L = Object.assign({ melt: ['SE TOPEȘTE MAI UȘOR', 'SE TOPEȘTE MULT MAI GREU'], crack: ['SE CRAPĂ MAI UȘOR', 'SE CRAPĂ MULT MAI GREU'] }, P.labels || {})[st];
    if (L) { const k1 = st === 'melt' ? cl((tM - .55) / .25) : cl((tC - .5) / .25), k2 = st === 'melt' ? cl((tM - .95) / .25) : cl((tC - .9) / .25);
      s += tag(LX, 340, L[0], C.red, 'middle', 17, k1) + tag(RX, 340, L[1], C.grn, 'middle', 17, k2); }
    return s;
  }

  // ---------- aftermarket DPF with no precious-metal loading -> efficiency fault (17.11.2026) ----------
  // 914 x 360. states: 'virgin' a blank ("virgin") aftermarket filter · 'metals' no rhodium / palladium / platinum loading
  // (P.rh, P.pd, P.pt = absolute reel seconds at which each tile is crossed out) · 'error' efficiency fault · 'ok' good aftermarket filters do exist (loaded) ·
  // 'price' ...but their price gets close to the price of reconditioning. P.name = the tag above the canister · P.labels overrides the bottom tag per state.
  function dpfCoating(tl, ph, pt, P, t) {
    const st = typeof ph === 'string' ? ph : (P.states || ['virgin', 'metals', 'error', 'ok', 'price'])[ph] || 'virgin';
    const ok = st === 'ok' || st === 'price', err = st === 'error', price = st === 'price', T0 = t - tl, pulse = .5 + .5 * Math.sin(tl * 8); let s = '';
    // ---- the aftermarket filter (left)
    const X0 = 64, X1 = 268, Y0 = 118, Y1 = 232, YM = (Y0 + Y1) / 2, col = ok ? C.grn : err ? C.red : C.yel;
    s += `<path d="M 6 ${YM - 17} L 28 ${YM - 17} L ${X0} ${Y0 + 12} L ${X0} ${Y1 - 12} L 28 ${YM + 17} L 6 ${YM + 17} Z" fill="${C.body}" stroke="${C.steel}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<path d="M ${X1 + 58} ${YM - 17} L ${X1 + 36} ${YM - 17} L ${X1} ${Y0 + 12} L ${X1} ${Y1 - 12} L ${X1 + 36} ${YM + 17} L ${X1 + 58} ${YM + 17} Z" fill="${C.body}" stroke="${C.steel}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<rect x="${X0}" y="${Y0}" width="${X1 - X0}" height="${Y1 - Y0}" rx="18" fill="${ok ? '#0F2A1B' : C.body2}" stroke="${col}" stroke-width="${err ? f(5 + 3 * pulse) : 5}"/>`;
    for (let i = 1; i < 5; i++) { const y = Y0 + i * (Y1 - Y0) / 5; s += `<line x1="${X0 + 14}" y1="${f(y)}" x2="${X1 - 14}" y2="${f(y)}" stroke="${ok ? 'rgba(74,222,128,.4)' : '#34404F'}" stroke-width="3" stroke-dasharray="14 8"/>`; }
    s += T((X0 + X1) / 2, YM + 12, 'DPF', { s: 34, a: 'middle', c: ok ? C.grn : C.w, ls: 4 });
    s += tag((X0 + X1) / 2, 74, P.name || 'AFTERMARKET', C.yel, 'middle', 18);
    { const bx = X1 - 4, by = Y0 + 2, sc = err ? 1.1 + .16 * pulse : 1; s += `<g transform="translate(${bx} ${by}) scale(${f(sc)})"><circle r="23" fill="${ok ? '#16A34A' : err ? C.red : C.yel}"/>`
        + (ok ? check(0, 1, 11, '#fff', 6) : T(0, 11, err ? '!' : '?', { s: 32, a: 'middle', c: err ? '#fff' : '#000', ls: 0 })) + '</g>'; }
    if (err) s += tag((X0 + X1) / 2, Y1 + 36, P.fault || 'EROARE: EFICIENȚĂ DPF', C.red, 'middle', 15, cl(pt / .25));
    if (ok) s += tag((X0 + X1) / 2, Y1 + 36, P.good || 'AFTERMARKET OK', C.grn, 'middle', 15, st === 'ok' ? cl(pt / .25) : 1);
    // ---- price: the good aftermarket filter gets close to the price of reconditioning
    const kp = price ? eo(pt / .35) : 0;
    if (price) { const kb = eio((pt - .3) / 1.2), BXp = 372, BW = 500, tip = BXp + BW * .9 * kb;
      s += `<g opacity="${f(kp)}">` + T(BXp, 104, P.priceA || 'PREȚ RECONDIȚIONARE', { s: 19, c: C.grn }) + `<rect x="${BXp}" y="116" width="${BW}" height="34" rx="17" fill="${C.grn}"/>`;
      s += T(BXp, 200, P.priceB || 'PREȚ AFTERMARKET OK', { s: 19, c: C.yel }) + `<rect x="${BXp}" y="212" width="${BW}" height="34" rx="17" fill="rgba(255,255,255,.12)"/><rect x="${BXp}" y="212" width="${f(Math.max(34, BW * .9 * kb))}" height="34" rx="17" fill="${C.yel}"/>`;
      s += `<line x1="${BXp + BW}" y1="108" x2="${BXp + BW}" y2="256" stroke="${C.w}" stroke-width="3" stroke-dasharray="7 6" opacity=".75"/>`;
      if (kb > .05 && kb < 1) s += ARW(tip + 8, 229, tip + 38, 229, C.yel, 5, 13);
      s += '</g>'; }
    // ---- magnifier on the channel wall + the three precious metals
    const ko = 1 - kp; if (ko > .01) { s += `<g opacity="${f(ko)}">`;
      const MX = 466, MY = 172, MR = 90;
      s += `<path d="M ${X1 - 46} ${YM - 26} L ${MX - MR + 12} ${MY - 44} M ${X1 - 46} ${YM + 26} L ${MX - MR + 12} ${MY + 44}" stroke="${C.cyD}" stroke-width="3" stroke-dasharray="6 6"/>`;
      s += `<line x1="${MX + 64}" y1="${MY + 64}" x2="${MX + 104}" y2="${MY + 104}" stroke="${C.steel}" stroke-width="13" stroke-linecap="round"/>`;
      s += `<defs><clipPath id="dcM"><circle cx="${MX}" cy="${MY}" r="${MR - 3}"/></clipPath></defs><circle cx="${MX}" cy="${MY}" r="${MR}" fill="${C.bg}" stroke="${C.cy}" stroke-width="6"/><g clip-path="url(#dcM)">`;
      [-66, 0, 66].forEach((dy, q) => { const y = MY + dy; s += `<rect x="${MX - MR}" y="${y - 13}" width="${2 * MR}" height="26" fill="#56657A"/>`;
        for (let i = 0; i < 12; i++) s += `<circle cx="${f(MX - MR + 8 + i * 16 + 6 * rnd(i + q * 20))}" cy="${f(y - 6 + 12 * rnd(i + 50 + q * 20))}" r="${f(2.2 + 2 * rnd(i + 90 + q * 9))}" fill="${C.bg}"/>`;
        if (ok) for (let i = 0; i < 16; i++) { const up2 = i % 2 ? -1 : 1, tw = .55 + .45 * Math.sin(tl * 5 + i * 1.3 + q), k = st === 'ok' ? cl((pt - i * .03) / .3) : 1;
          s += `<circle cx="${f(MX - MR + 10 + i * 11.5)}" cy="${f(y + up2 * 15)}" r="${f(4.6 * k)}" fill="${['#7FD4FF', C.yel, '#F4F8FC'][i % 3]}" opacity="${f(tw)}"/>`; } });
      s += '</g>' + tag(MX, MY + MR + 2, ok ? (P.loaded || 'CU ÎNCĂRCĂTURĂ') : (P.blank || 'VIRGIN'), ok ? C.grn : C.yel, 'middle', 16, st === 'virgin' || st === 'ok' ? cl((pt - .2) / .25) : 1);
      s += T(MX, MY - MR - 12, P.wall || 'PERETELE FILTRULUI', { s: 14, a: 'middle', c: C.dim });
      const EL = [['45', 'Rh', 'RODIU', P.rh], ['46', 'Pd', 'PALADIU', P.pd], ['78', 'Pt', 'PLATINĂ', P.pt]];
      s += T(746, 96, P.load || 'ÎNCĂRCĂTURĂ', { s: 15, a: 'middle', c: C.dim });
      EL.forEach(([z, sym, name, at], i) => { const x = 598 + i * 102, y = 110, w = 92, h = 108; let k = 1, kx = 0;
        if (st === 'virgin') k = .32;
        else if (st === 'metals') { const a = at != null ? at : T0 + .3 + i * .45; k = .32 + .68 * eo((t - a + .12) / .2); kx = cl((t - a) / .22); }
        else if (err) kx = 1;
        const cc = ok ? C.grn : kx > 0 ? C.red : C.w;
        s += `<g opacity="${f(k)}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="12" fill="${ok ? '#0F2A1B' : kx > 0 ? '#2A0F14' : C.body}" stroke="${cc}" stroke-width="4"/>`;
        if (kx > 0) s += `<line x1="${x + 10}" y1="${y + h - 10}" x2="${f(x + 10 + (w - 20) * cl(kx * 1.6))}" y2="${f(y + h - 10 - (h - 20) * cl(kx * 1.6))}" stroke="${C.red}" stroke-width="7" stroke-linecap="round" opacity=".7"/>`;
        s += T(x + 9, y + 23, z, { s: 15, c: C.dim, ls: 0 }) + T(x + w / 2, y + 70, sym, { s: 44, a: 'middle', c: kx > 0 ? '#FFB4B4' : cc, ls: 0 }) + T(x + w / 2, y + 96, name, { s: 13, a: 'middle', c: C.dim, ls: .5 }) + '</g>';
        if (kx > .35) { const kb = eo((kx - .35) / .65); s += `<g transform="translate(${x + w - 6} ${y + 6}) scale(${f(.4 + .6 * kb)})" opacity="${f(cl(kb * 3))}"><circle r="17" fill="#E11D2E" stroke="#fff" stroke-width="2.5"/>` + xmark(0, 0, 7, '#fff', 5) + '</g>'; }
        if (ok) { const kk = st === 'ok' ? eo((pt - .15 - i * .12) / .3) : 1; s += `<g transform="translate(${x + w - 6} ${y + 6}) scale(${f(kk)})"><circle r="17" fill="#16A34A" stroke="#fff" stroke-width="2.5"/>` + check(0, 1, 8, '#fff', 5) + '</g>'; } });
      if (st === 'metals' || err) s += tag(746, 246, P.none || 'LIPSEȘTE', C.red, 'middle', 15, st === 'metals' ? cl((t - (P.pt != null ? P.pt : T0 + 1.2) - .25) / .25) : 1);
      s += '</g>'; }
    const L = Object.assign({ virgin: ['UNELE SUNT VIRGINE', C.yel], metals: ['FĂRĂ ÎNCĂRCĂTURĂ DE RODIU, PALADIU, PLATINĂ', C.red], error: ['PE MAJORITATEA CELOR AFTERMARKET', C.red],
      ok: ['EXISTĂ ȘI FILTRE AFTERMARKET OK', C.grn], price: ['SE APROPIE DE PREȚUL RECONDIȚIONĂRII', C.yel] }, P.labels || {})[st];
    s += tag(457, 340, L[0], L[1], 'middle', 17, cl(pt / .25));
    return s;
  }

  // ---------- „Ne puneți la investiții în cât mai multe rafturi” (mulțumirea către clienți, Iași, 18.11.2026) ----------
  // Rafturile atelierului (montanți albaștri, grinzi portocalii, lăzi albastre numerotate) care se umplu pe ce enumeră Sabin.
  // P: { racks: [t1, t2, t3] = momentele în care intră rafturile (absolut), items: [[t, kind, n, eticheta]], pil: t (pilitura pe sistemele de injecție),
  //      clean: t (curățare profesională: DPF / catalizator / admisie se aprind verde) }. kind: turbo | injector | pump | rail | dpf | cat | intake.
  function shelfFill(tl, ph, pt, P, t) {
    let s = ''; const RW = 270, RX = [22, 322, 622], TOP = 16, FLOOR = 296, BEAM = [102, 194, 286], BW = 74, BH = 58;
    const BLUE = '#2F7BFF', ORG = '#FF6A2A', CRATE = '#1D4C9E', CRATE2 = '#163A7A';
    const eb = p => { const c1 = 1.9, c3 = c1 + 1; p = cl(p); return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); };
    const racks = P.racks || [0]; const vis = racks.map(rt => t - rt);
    const nVis = vis.filter(k => k >= 0).length;
    const COL = { turbo: C.cy, injector: C.yel, pump: C.org, rail: '#FF9F5A', dpf: '#C9D6E4', cat: C.oil, intake: C.grn };
    const icon = (kind, x, y, c) => {
      const st = `stroke="${c}" stroke-width="3.6" fill="${C.body2}" stroke-linejoin="round"`;
      if (kind === 'turbo') { let g = `<path d="M ${x} ${y - 17} H ${x + 22} V ${y - 7} H ${x + 13}" ${st}/><circle cx="${x}" cy="${y}" r="17" ${st}/><circle cx="${x}" cy="${y}" r="9" fill="none" stroke="${c}" stroke-width="2.6"/>`;
        for (let i = 0; i < 6; i++) { const a = rad(i * 60 + tl * 220); g += `<line x1="${f(x + Math.cos(a) * 3)}" y1="${f(y + Math.sin(a) * 3)}" x2="${f(x + Math.cos(a) * 8.5)}" y2="${f(y + Math.sin(a) * 8.5)}" stroke="${c}" stroke-width="2.4" stroke-linecap="round"/>`; }
        return g; }
      if (kind === 'injector') return `<rect x="${x - 6}" y="${y - 24}" width="12" height="9" rx="2" ${st}/><rect x="${x - 8}" y="${y - 15}" width="16" height="22" rx="3" ${st}/><path d="M ${x - 8} ${y - 8} H ${x - 16}" stroke="${c}" stroke-width="3.4" stroke-linecap="round"/><path d="M ${x - 6} ${y + 7} L ${x - 3} ${y + 20} H ${x + 3} L ${x + 6} ${y + 7}" ${st}/>`;
      if (kind === 'pump') return `<rect x="${x - 20}" y="${y - 9}" width="40" height="22" rx="6" ${st}/><rect x="${x - 12}" y="${y - 21}" width="11" height="12" rx="2" ${st}/><rect x="${x + 2}" y="${y - 21}" width="11" height="12" rx="2" ${st}/><path d="M ${x - 20} ${y + 2} H ${x - 27}" stroke="${c}" stroke-width="4" stroke-linecap="round"/><circle cx="${x + 9}" cy="${y + 2}" r="4" fill="${c}"/>`;
      if (kind === 'rail') { let g = `<rect x="${x - 25}" y="${y - 16}" width="50" height="11" rx="5.5" ${st}/>`; for (let i = 0; i < 4; i++) { const xx = x - 18 + i * 12; g += `<path d="M ${xx} ${y - 5} V ${y + 10} L ${xx - 2.5} ${y + 17} H ${xx + 2.5} L ${xx} ${y + 10}" stroke="${c}" stroke-width="3.2" fill="none" stroke-linejoin="round"/>`; } return g; }
      if (kind === 'dpf' || kind === 'cat') { const w = kind === 'dpf' ? 46 : 36, h = kind === 'dpf' ? 22 : 24; let g = `<path d="M ${x - w / 2 - 8} ${y - 4} L ${x - w / 2} ${y - h / 2} V ${y + h / 2} L ${x - w / 2 - 8} ${y + 4} Z M ${x + w / 2 + 8} ${y - 4} L ${x + w / 2} ${y - h / 2} V ${y + h / 2} L ${x + w / 2 + 8} ${y + 4} Z" ${st}/><rect x="${x - w / 2}" y="${y - h / 2}" width="${w}" height="${h}" rx="4" ${st}/>`;
        for (let i = 0; i < (kind === 'dpf' ? 5 : 4); i++) for (let j = 0; j < 2; j++) g += kind === 'dpf' ? `<rect x="${f(x - w / 2 + 5 + i * 8)}" y="${f(y - 7 + j * 8)}" width="5" height="5" fill="${c}" opacity=".7"/>` : `<circle cx="${f(x - w / 2 + 7 + i * 7.5)}" cy="${f(y - 4 + j * 8)}" r="2.6" fill="${c}" opacity=".8"/>`;
        return g; }
      if (kind === 'intake') { let g = `<rect x="${x - 24}" y="${y - 18}" width="48" height="12" rx="5" ${st}/>`; for (let i = 0; i < 4; i++) g += `<path d="M ${x - 18 + i * 12} ${y - 6} V ${y + 14}" stroke="${c}" stroke-width="6" stroke-linecap="round"/>`; return g + `<circle cx="${x + 24}" cy="${y - 12}" r="6" ${st}/>`; }
      return '';
    };
    // floor + racks
    s += `<line x1="8" y1="${FLOOR + 6}" x2="906" y2="${FLOOR + 6}" stroke="${C.cyD}" stroke-width="2" stroke-dasharray="10 8"/>`;
    const bins = []; // in fill order: rack -> level -> slot
    RX.forEach((x0, r) => {
      const k = vis[r] != null ? vis[r] : -1;
      if (k < 0) { s += `<rect x="${x0}" y="${TOP}" width="${RW}" height="${FLOOR - TOP}" rx="10" fill="rgba(14,39,66,.35)" stroke="${C.cyD}" stroke-width="2" stroke-dasharray="8 7"/>` + T(x0 + RW / 2, (TOP + FLOOR) / 2 + 12, '?', { s: 40, c: 'rgba(98,216,255,.3)', a: 'middle' }); }
      const dx = k < 0 ? 0 : (r === 0 && racks[0] <= t - tl ? 0 : (1 - eb(k / .5)) * 320); const op = k < 0 ? 0 : cl(k / .2);
      let g = '';
      [x0, x0 + RW - 10].forEach(ux => { g += `<rect x="${ux}" y="${TOP}" width="10" height="${FLOOR - TOP + 6}" fill="${BLUE}"/>`; for (let y = TOP + 10; y < FLOOR; y += 15) g += `<rect x="${ux + 3}" y="${y}" width="4" height="7" fill="#0B2A66"/>`; });
      BEAM.forEach(by => { g += `<rect x="${x0}" y="${by}" width="${RW}" height="10" fill="${ORG}"/>`; });
      for (let lv = 0; lv < 3; lv++) for (let j = 0; j < 3; j++) {
        const bx = x0 + 16 + j * (BW + 11), by = BEAM[lv] - BH - 1;
        g += `<path d="M ${bx} ${by + 10} L ${bx + 6} ${by + BH} H ${bx + BW - 6} L ${bx + BW} ${by + 10} Z" fill="${CRATE}" stroke="#0B2A66" stroke-width="2"/><rect x="${bx}" y="${by + 6}" width="${BW}" height="9" rx="2" fill="${CRATE2}"/>`;
        g += T(bx + BW / 2, by + BH - 12, String((r * 31 + lv * 9 + j * 7) % 89 + 2), { s: 15, c: 'rgba(255,255,255,.75)', a: 'middle', fam: 'Mont', w: 700, ls: 0 });
        bins.push({ bx, by, r, k, dx });
      }
      if (k >= 0) s += `<g transform="translate(${f(dx)} 0)" opacity="${f(op)}">${g}</g>`;
      // „+1 RAFT” on a new rack, with the money that went into it
      if (k >= 0 && r > 0 && k < 1.7) { const kk = eb(k / .35), fo = 1 - cl((k - 1.35) / .35);
        s += `<g opacity="${f(fo)}">` + tag(x0 + RW / 2, TOP + 44, P.plus || '+1 RAFT', C.yel, 'middle', 22, cl(k / .15)) + `</g>`;
        s += `<g opacity="${f(fo)}" transform="translate(${f(x0 + RW / 2)} ${f(TOP + 120 - 30 * kk)}) scale(${f(.5 + .5 * kk)})">${emoji(0, 0, 64, 'money_with_wings')}</g>`; }
    });
    // items: each kind fills the next free bins, one after another
    let idx = 0, filled = 0; const kindAt = [];
    (P.items || []).forEach(([ti, kind, n]) => { for (let i = 0; i < n; i++, idx++) { const b = bins[idx]; if (!b) continue; const k = t - ti - i * .11; kindAt[idx] = kind;
      if (k < 0 || b.k < 0) continue; filled++;
      const sc = eb(k / .3), x = b.bx + BW / 2 + b.dx, y = b.by + 8 - 22 * (1 - eo(k / .3));
      let c = COL[kind] || C.cy; let extra = '';
      if (kind === 'rail' && P.pil != null && t >= P.pil) { const q = t - P.pil; c = C.red; const pu = .5 + .5 * Math.sin(q * 9 + i);
        for (let m = 0; m < 7; m++) { const a = rad(m * 51 + i * 20 + q * 40), rr = 14 + 16 * ((q * .8 + m * .17) % 1); extra += `<rect x="${f(x + Math.cos(a) * rr)}" y="${f(y - 4 + Math.sin(a) * rr * .6)}" width="4" height="4" fill="${m % 2 ? '#E8EEF4' : C.red}" opacity="${f(.85 * cl(q / .3))}" transform="rotate(${m * 37} ${f(x + Math.cos(a) * rr)} ${f(y - 4 + Math.sin(a) * rr * .6)})"/>`; }
        extra += `<circle cx="${f(x)}" cy="${f(y - 2)}" r="${f(30 + 4 * pu)}" fill="none" stroke="${C.red}" stroke-width="3" opacity="${f(.55 * cl(q / .3))}"/>`; }
      if ((kind === 'dpf' || kind === 'cat' || kind === 'intake') && P.clean != null && t >= P.clean) { const q = t - P.clean - (idx % 9) * .06; if (q > 0) { c = C.grn;
        extra += `<g transform="translate(${f(x + 26)} ${f(y - 22)}) scale(${f(eb(q / .3))})"><circle r="11" fill="#16A34A" stroke="#fff" stroke-width="2"/>` + check(0, 1, 5.5, '#fff', 3.5) + '</g>';
        if (q < .9) extra += spark(x, y - 4, q * 6, C.grn, 6, 14 + 18 * q); } }
      s += `<g transform="translate(${f(x)} ${f(y)}) scale(${f(sc * 1.2)}) translate(${f(-x)} ${f(-y)})">${icon(kind, x, y, c)}</g>` + extra;
    } });
    // fill meter
    const cap = 9 * Math.max(1, nVis), pc = cl(filled / cap), full = pc >= .999 && filled > 0;
    const mc = full ? C.red : pc > .66 ? C.yel : C.grn, BX0 = 196, BX1 = 640, MY = 330;
    s += T(22, MY + 7, P.meter || 'OCUPARE RAFTURI', { s: 17, c: C.dim, ls: 1 });
    s += `<rect x="${BX0}" y="${MY - 9}" width="${BX1 - BX0}" height="18" rx="9" fill="rgba(14,39,66,.9)" stroke="${C.cyD}" stroke-width="2"/>`;
    if (pc > 0) s += `<rect x="${BX0 + 2}" y="${MY - 7}" width="${f((BX1 - BX0 - 4) * pc)}" height="14" rx="7" fill="${mc}"/>`;
    s += T(BX1 + 14, MY + 8, Math.round(pc * 100) + '%', { s: 22, c: mc, ls: 0 });
    if (full) { const pu = .5 + .5 * Math.sin(tl * 9); s += tag(812, MY, P.fullTxt || 'PLIN!', C.red, 'middle', 22, .75 + .25 * pu); }
    return s;
  }


  // ---------- timing chain with increased play (stretched, slapping on the guides, metallic noise) -> complete timing-chain kit, original parts (Nissan X-Trail 1.7, 05.12.2026) ----------
  // phases (or P.modes): 'ok' chain tight, tensioner holds it · 'slack' increased play: the slack run flaps, the tensioner is at the end of its travel, metallic noise · 'kit' complete kit replaced (chain, tensioner, guides, sprockets: green)
  function chainKit(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'slack', 'kit'])[ph] || 'ok';
    const slack = mode === 'slack', kit = mode === 'kit';
    let s = ''; const A = [250, 112], B = [504, 112], Cc = [377, 350], RA = 56, RC = 40;
    const run = tl, base = kit ? C.grn : C.cy;
    const sprocket = (c, R, ang, col) => { let g = `<circle cx="${c[0]}" cy="${c[1]}" r="${R}" fill="${C.body}" stroke="${col}" stroke-width="4"/>`;
      for (let i = 0; i < 16; i++) { const a = rad(ang + i * 22.5); const [x0, y0] = P2(c[0], c[1], R - 2, a), [x1, y1] = P2(c[0], c[1], R + 7, a); g += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${col}" stroke-width="5"/>`; }
      return g + `<circle cx="${c[0]}" cy="${c[1]}" r="${R * .3}" fill="${C.body2}" stroke="${col}" stroke-width="3"/>`; };
    const camAng = run * 60, crankAng = run * 120;
    // slack run between the left cam sprocket and the crank, pushed by the tensioner shoe
    const P1 = [A[0] - RA - 6, A[1]], P2r = [Cc[0] - RC - 6, Cc[1]];
    const dx = P2r[0] - P1[0], dy = P2r[1] - P1[1], L = Math.hypot(dx, dy); const d = [dx / L, dy / L], n = [-d[1], d[0]];
    const M = [(P1[0] + P2r[0]) / 2, (P1[1] + P2r[1]) / 2];
    const sl = slack ? eo(pt / .5) : 0;
    let off = lerp(-12, 40, sl); if (slack) off += 9 * Math.sin(pt * 19) * (.55 + .45 * Math.sin(pt * 3.1));
    const Cq = [M[0] + n[0] * off * 2, M[1] + n[1] * off * 2];
    const chainCol = slack ? C.yel : kit ? C.grn : C.steel;
    const path = `M ${A[0]} ${A[1] - RA - 6} L ${B[0]} ${B[1] - RA - 6} A ${RA + 6} ${RA + 6} 0 0 1 ${B[0] + RA + 6} ${B[1]} L ${Cc[0] + RC + 6} ${Cc[1]} A ${RC + 6} ${RC + 6} 0 0 1 ${f(P2r[0])} ${f(P2r[1])} Q ${f(Cq[0])} ${f(Cq[1])} ${f(P1[0])} ${f(P1[1])} A ${RA + 6} ${RA + 6} 0 0 1 ${A[0]} ${A[1] - RA - 6} Z`;
    s += `<path d="${path}" fill="none" stroke="#000" stroke-opacity=".35" stroke-width="15"/><path d="${path}" fill="none" stroke="${chainCol}" stroke-width="9" stroke-dasharray="12 6" stroke-dashoffset="${f(-run * 90)}"/>`;
    s += sprocket(A, RA, camAng, base) + sprocket(B, RA, camAng, base) + sprocket(Cc, RC, crankAng, base);
    // fixed guide on the tight (right) run
    const G1 = [B[0] + RA + 16, B[1] + 40], G2 = [Cc[0] + RC + 16, Cc[1] - 40];
    s += `<line x1="${G1[0]}" y1="${G1[1]}" x2="${G2[0]}" y2="${G2[1]}" stroke="${kit ? C.grn : C.steelD}" stroke-width="12" stroke-linecap="round"/>`;
    // tensioner: shoe follows the slack run; at the end of its travel when the chain has play
    const shoeOff = slack ? off + 22 : 2;
    const S1 = [P1[0] + d[0] * 46 + n[0] * shoeOff, P1[1] + d[1] * 46 + n[1] * shoeOff], S2 = [P2r[0] - d[0] * 46 + n[0] * shoeOff, P2r[1] - d[1] * 46 + n[1] * shoeOff];
    const SM = [M[0] + n[0] * (shoeOff - 24), M[1] + n[1] * (shoeOff - 24)];
    const tc = slack ? C.red : C.grn;
    s += `<path d="M ${f(S1[0])} ${f(S1[1])} Q ${f(SM[0])} ${f(SM[1])} ${f(S2[0])} ${f(S2[1])}" fill="none" stroke="${tc}" stroke-width="13" stroke-linecap="round"/>`;
    const SB = [M[0] + n[0] * (shoeOff + 6), M[1] + n[1] * (shoeOff + 6)], body = [M[0] + n[0] * 150, M[1] + n[1] * 150];
    s += `<line x1="${f(SB[0])}" y1="${f(SB[1])}" x2="${f(body[0])}" y2="${f(body[1])}" stroke="${C.steel}" stroke-width="10"/>`;
    s += `<g transform="translate(${f(body[0])} ${f(body[1])}) rotate(${f(Math.atan2(n[1], n[0]) * 180 / Math.PI)})"><rect x="-6" y="-26" width="82" height="52" rx="8" fill="${C.body2}" stroke="${slack ? C.red : kit ? C.grn : C.cy}" stroke-width="4"/></g>`;
    s += T(body[0] + 62, body[1] + 72, 'ÎNTINZĂTOR', { s: 16, c: slack ? C.red : kit ? C.grn : C.dim, a: 'middle' });
        // labels
    s += T(A[0], 26, 'AX CU CAME', { s: 15, c: C.dim, a: 'middle' }) + T(B[0], 26, 'AX CU CAME', { s: 15, c: C.dim, a: 'middle' }) + T(Cc[0], 424, 'ARBORE COTIT', { s: 15, c: C.dim, a: 'middle' });
    s += T(G1[0] + 26, (G1[1] + G2[1]) / 2, 'GHIDAJ', { s: 15, c: kit ? C.grn : C.dim });
    // metallic noise when the chain slaps the guides
    if (slack && pt > .3) { const g = Math.abs(Math.sin(pt * 19)); [[M[0] + n[0] * 92, M[1] + n[1] * 92], [(G1[0] + G2[0]) / 2 + 6, (G1[1] + G2[1]) / 2 + 30]].forEach(([x, y], j) => {
      for (let i = 0; i < 3; i++) s += `<path d="M ${f(x - 30 - i * 14)} ${f(y - 16 + i * 16)} l -12 -7 l 12 -7 l -12 -7" fill="none" stroke="${C.yel}" stroke-width="3.5" opacity="${f(.35 + .65 * g)}" transform="rotate(${j ? 180 : 0} ${f(x)} ${f(y)})"/>`; });
      s += tag(740, 150, 'SUNET METALIC', C.yel, 'middle', 19, cl((pt - .3) / .25)); }
    if (kit) { [[A, RA], [B, RA], [Cc, RC]].forEach(([c, R]) => { s += `<circle cx="${f(c[0] + R * .72)}" cy="${f(c[1] - R * .72)}" r="14" fill="${C.grn}"/>` + check(c[0] + R * .72, c[1] - R * .72, 7, '#fff', 4); }); }
    const Lb = Object.assign({ ok: ['LANȚ ÎNTINS CORECT', C.grn], slack: ['JOC MĂRIT AL LANȚULUI', C.red], kit: ['KIT COMPLET ÎNLOCUIT', C.grn] }, P.labels || {})[mode];
    s += tag(740, 96, Lb[0], Lb[1], 'middle', 19, cl(pt / .25));
    if (kit) s += tag(740, 150, P.kitSub || 'PIESE ORIGINALE', C.grn, 'middle', 19, cl((pt - .3) / .25));
    return s;
  }


  // ---------- endoscope check of a cylinder: worn piston rings (segmenți) and cylinder -> oil gets into the chamber, compression escapes; compression per cylinder with one low (Audi A5 2.0 TDI, 05.12.2026) ----------
  // phases (or P.modes): 'scope' the endoscope camera goes into the cylinder, the monitor shows the wall · 'rings' rings + cylinder marked: oil goes up, gas goes down · 'comp' compression per cylinder, P.low (default 1) is low
  function cylScope(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['scope', 'rings', 'comp'])[ph] || 'scope';
    const H = P.h || 420, X0 = 110, X1 = 370, CX = (X0 + X1) / 2, bad = mode !== 'scope';
    let s = '';
    // cylinder head + bore + crankcase
    s += `<rect x="70" y="28" width="340" height="62" rx="10" fill="${C.body2}" stroke="${C.cy}" stroke-width="4"/>` + T(240, 22, 'CHIULASĂ', { s: 13, c: C.dim, a: 'middle' });
    s += `<line x1="${X0}" y1="90" x2="${X0}" y2="${H - 50}" stroke="${bad ? C.red : C.cy}" stroke-width="7"/><line x1="${X1}" y1="90" x2="${X1}" y2="${H - 50}" stroke="${bad ? C.red : C.cy}" stroke-width="7"/>`;
    s += `<rect x="60" y="${H - 50}" width="360" height="40" rx="10" fill="${C.body}" stroke="${C.cyD}" stroke-width="3"/><rect x="66" y="${H - 30}" width="348" height="16" rx="6" fill="${C.oil}" opacity=".85"/>`;
    s += T(240, H - 2, 'ULEI ÎN CARTER', { s: 13, c: C.oil, a: 'middle' });
    // piston with three rings, slow stroke
    const py = 220 + 20 * Math.sin(tl * 2.2);
    s += `<rect x="${X0 + 6}" y="${f(py)}" width="${X1 - X0 - 12}" height="104" rx="7" fill="${C.steelD}" stroke="${C.steel}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) s += `<rect x="${X0 + 6}" y="${f(py + 12 + i * 13)}" width="${X1 - X0 - 12}" height="6" fill="${bad ? C.red : C.steel}"/>`;
    s += `<rect x="${CX - 18}" y="${f(py + 104)}" width="36" height="${f(H - 60 - py - 104)}" fill="${C.steelD}" opacity=".8"/>`;
    s += tag(X1 + 2, py + 25, 'SEGMENȚI', bad ? C.red : C.cy, 'start', 14);
    // endoscope probe through the injector hole, camera tip + light cone on the wall
    const tipY = 150 + 6 * Math.sin(tl * 1.6);
    s += `<path d="M 300 0 L 300 40 Q 300 60 290 80 L 282 ${f(tipY - 12)}" fill="none" stroke="${C.yel}" stroke-width="7" stroke-linecap="round"/>`;
    s += `<circle cx="282" cy="${f(tipY)}" r="10" fill="${C.yel}" stroke="#000" stroke-width="2"/>`;
    s += `<path d="M 276 ${f(tipY)} L ${X0 + 4} ${f(tipY - 46)} L ${X0 + 4} ${f(tipY + 46)} Z" fill="${C.yel}" opacity="${f(.13 + .05 * Math.sin(tl * 5))}"/>`;
    s += T(316, 64, 'CAMERĂ', { s: 13, c: C.yel }) + T(316, 80, 'ENDOSCOPICĂ', { s: 13, c: C.yel });
    if (bad) { // oil up past the rings, gas down past the rings
      for (let i = 0; i < 6; i++) { const q = ((tl * .6 + i / 6) % 1), side = i % 2 ? X1 - 10 : X0 + 10; s += drop(side, lerp(H - 56, py - 30, q), 5, C.oil, 1 - q * .5); }
      for (let i = 0; i < 4; i++) { const q = ((tl * .9 + i / 4) % 1), side = i % 2 ? X0 + 14 : X1 - 14; s += `<circle cx="${f(side)}" cy="${f(lerp(py - 6, py + 70, q))}" r="${f(5 + 4 * q)}" fill="${C.smoke}" opacity="${f(.7 * (1 - q))}"/>`; }
      s += tag(CX, 110, 'ULEIUL URCĂ ÎN CAMERĂ', C.oil, 'middle', 13, cl(pt / .3));
    }
    // right side: endoscope monitor, or compression per cylinder
    const MX = 500, MY = 40, MW = 390, MH = 270;
    if (mode !== 'comp') {
      s += `<rect x="${MX}" y="${MY}" width="${MW}" height="${MH}" rx="16" fill="#02070D" stroke="${C.cy}" stroke-width="4"/>`;
      s += T(MX + 16, MY + 28, '● REC · ENDOSCOP', { s: 14, c: C.red, op: f(.6 + .4 * (Math.floor(tl * 2) % 2)) });
      const cx = MX + MW / 2, cy = MY + MH / 2 + 12, R = 108;
      s += `<defs><clipPath id="csc"><circle cx="${cx}" cy="${cy}" r="${R}"/></clipPath></defs><g clip-path="url(#csc)"><rect x="${cx - R}" y="${cy - R}" width="${2 * R}" height="${2 * R}" fill="#3B3226"/>`;
      for (let i = 0; i < 16; i++) { const x = cx - R + i * 14 + 3 * Math.sin(i * 2.1); s += `<line x1="${f(x)}" y1="${cy - R}" x2="${f(x + 6)}" y2="${cy + R}" stroke="#8C7A60" stroke-width="${f(1.5 + rnd(i) * 2)}" opacity=".55"/>`; }
      s += `<ellipse cx="${cx}" cy="${cy + 64}" rx="${R}" ry="26" fill="#6E5E48" opacity=".8"/>`;
      if (bad) for (let i = 0; i < 5; i++) { const x = cx - 50 + i * 24; s += `<line x1="${f(x)}" y1="${cy - 70}" x2="${f(x + 4)}" y2="${cy + 40}" stroke="${C.red}" stroke-width="3" opacity="${f(.5 + .4 * Math.sin(tl * 6 + i))}"/>`; }
      s += `<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="#000" stroke-width="30" opacity=".55"/></g><circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="${C.cyD}" stroke-width="3"/>`;
      s += `<line x1="${cx - 14}" y1="${cy}" x2="${cx + 14}" y2="${cy}" stroke="${C.yel}" stroke-width="2"/><line x1="${cx}" y1="${cy - 14}" x2="${cx}" y2="${cy + 14}" stroke="${C.yel}" stroke-width="2"/>`;
      if (bad) s += `<rect x="${cx - 66}" y="${cy - 82}" width="132" height="134" rx="8" fill="none" stroke="${C.red}" stroke-width="4" opacity="${f(.6 + .4 * Math.sin(tl * 8))}"/>`;
    } else {
      const low = P.low || 1, n = P.n || 4, base = MY + MH - 20, Hm = 190, bw = 62, gap = (MW - n * bw) / (n + 1);
      s += T(MX + MW / 2, MY + 6, 'COMPRESIE PE CILINDRI', { s: 17, c: C.dim, a: 'middle' });
      for (let i = 1; i <= n; i++) { const x = MX + gap + (i - 1) * (bw + gap), lo = i === low, g = eo(cl((pt - (i - 1) * .12) / .55)), h = Hm * (lo ? .3 : .88) * g, c = lo ? C.red : C.grn;
        s += `<rect x="${f(x)}" y="${base - Hm}" width="${bw}" height="${Hm}" rx="8" fill="rgba(255,255,255,.06)"/><rect x="${f(x)}" y="${f(base - h)}" width="${bw}" height="${f(h)}" rx="8" fill="${c}"/>` + T(x + bw / 2, base + 26, 'C' + i, { s: 20, a: 'middle', c: lo ? C.red : C.w }); }
      const xl = MX + gap + (low - 1) * (bw + gap) + bw / 2; s += ARW(xl, base - Hm * .3 - 70, xl, base - Hm * .3 - 12, C.red, 5);
    }
    const L = Object.assign({ scope: ['CONSTATARE CU CAMERA ENDOSCOPICĂ', C.yel], rings: ['PROBLEMĂ: SEGMENȚI ȘI CILINDRI', C.red], comp: [`LIPSĂ DE COMPRESIE · CILINDRUL ${P.low || 1}`, C.red] }, P.labels || {})[mode];
    s += tag(MX + MW / 2, MY + MH + 44, L[0], L[1], 'middle', 16, cl(pt / .25));
    return s;
  }


  // ---------- piston oil jets ("șprițuitoarele de ungere"): nozzles in the block spray oil under the piston; a problem on them -> weak / missing spray (VAG 2.0 TDI, 05.12.2026) ----------
  // phases (or P.modes): 'ok' both jets spray under the piston · 'bad' the jets are marked, the spray stutters and drops (P.labels to change the texts)
  function oilJets(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'bad'])[ph] || 'ok';
    const bad = mode === 'bad', H = P.h || 400, X0 = 300, X1 = 614, CX = (X0 + X1) / 2, WB = 236;
    let s = '';
    // block: cylinder walls, crankcase outline
    s += `<line x1="${X0}" y1="70" x2="${X0}" y2="${WB}" stroke="${C.cy}" stroke-width="7"/><line x1="${X1}" y1="70" x2="${X1}" y2="${WB}" stroke="${C.cy}" stroke-width="7"/>`;
    s += `<path d="M ${X0} ${WB} L 200 290 L 200 ${H - 44} M ${X1} ${WB} L 714 290 L 714 ${H - 44}" fill="none" stroke="${C.cyD}" stroke-width="5"/>`;
    // crank + connecting rod + piston
    const a = tl * 3.2, r = 30, cr = [CX, 318], pin = [cr[0] + r * Math.sin(a), cr[1] - r * Math.cos(a)];
    const py = 76 + r * (1 - Math.cos(a)), pp = [CX, py + 58];
    s += `<circle cx="${cr[0]}" cy="${cr[1]}" r="40" fill="${C.body}" stroke="${C.steelD}" stroke-width="4"/>`;
    s += `<line x1="${f(pin[0])}" y1="${f(pin[1])}" x2="${f(pp[0])}" y2="${f(pp[1])}" stroke="${C.steelD}" stroke-width="20" stroke-linecap="round"/><circle cx="${f(pin[0])}" cy="${f(pin[1])}" r="9" fill="${C.steel}"/>`;
    s += `<rect x="${X0 + 6}" y="${f(py)}" width="${X1 - X0 - 12}" height="88" rx="8" fill="${C.steel}" stroke="${C.steelD}" stroke-width="3"/>`;
    for (let i = 0; i < 3; i++) s += `<rect x="${X0 + 6}" y="${f(py + 12 + i * 12)}" width="${X1 - X0 - 12}" height="5" fill="${C.steelD}"/>`;
    s += `<circle cx="${f(pp[0])}" cy="${f(pp[1])}" r="9" fill="${C.steelD}"/>`;
    // oil gallery along the bottom, feeding both nozzles
    s += `<rect x="120" y="${H - 34}" width="674" height="14" rx="6" fill="${C.body2}" stroke="${C.cyD}" stroke-width="2"/>`;
    for (let i = 0; i < 8; i++) { const q = ((tl * .5 + i / 8) % 1); s += `<circle cx="${f(lerp(126, 788, q))}" cy="${H - 27}" r="4" fill="${C.oil}"/>`; }
    // the two jets under the bore, spraying up under the piston crown
    const strength = bad ? (.2 + .3 * Math.max(0, Math.sin(tl * 7))) * (1 - .5 * eo(pt / 1.2)) : 1;
    [[X0 + 24, 1], [X1 - 24, -1]].forEach(([x, dir]) => {
      const y = 288, c = bad ? C.red : C.cy, pulse = bad ? 1 + .06 * Math.sin(tl * 9) : 1;
      s += `<line x1="${x}" y1="${H - 34}" x2="${x}" y2="${y + 6}" stroke="${C.steelD}" stroke-width="10"/>`;
      s += `<g transform="translate(${x} ${y}) rotate(${-20 * dir}) scale(${f(pulse)})"><path d="M -11 6 L 11 6 L 7 -24 L -7 -24 Z" fill="${C.body2}" stroke="${c}" stroke-width="3"/></g>`;
      const sx = x + 9 * dir, sy = y - 22, tx = CX - dir * 56, ty = py + 88, n = Math.round(11 * strength);
      for (let i = 0; i < n; i++) { const q = ((tl * 1.7 + i / 11) % 1); const x2 = lerp(sx, tx, q) + (rnd(i) - .5) * 14 * q, y2 = lerp(sy, ty, q);
        s += `<circle cx="${f(x2)}" cy="${f(y2)}" r="${f(3.5 + 2 * q)}" fill="${C.oil}" opacity="${f(.95 - .35 * q)}"/>`; }
      if (bad) s += `<circle cx="${x}" cy="${y - 8}" r="28" fill="none" stroke="${C.red}" stroke-width="3" opacity="${f(.5 + .5 * Math.sin(tl * 8))}"/>`;
      s += T(x - 46 * dir, y + 30, 'ȘPRIȚUITOR', { s: 14, c: bad ? C.red : C.dim, a: dir > 0 ? 'end' : 'start' });
    });
    s += T(X0 - 14, 112, 'PISTON', { s: 14, c: C.dim, a: 'end' }) + T(126, H - 42, 'ULEI SUB PRESIUNE', { s: 13, c: C.oil });
    const L = Object.assign({ ok: ['ULEI PULVERIZAT SUB PISTON', C.cy], bad: ['PROBLEMĂ PE ȘPRIȚUITOARELE DE UNGERE', C.red] }, P.labels || {})[mode];
    s += tag(CX, 34, L[0], L[1], 'middle', 16, cl(pt / .25));
    return s;
  }


  // ---------- engine symptom map: the engine in the middle, the symptoms light up around it as they are named; then "diagnoză" in the middle (Turbo Doctor, 05.12.2026) ----------
  // P.items = [[t, 'LABEL', emoji, 'SUB'?], ...] (absolute seconds, up to 6, placed clockwise from top-left) · P.dx = [t, 'DIAGNOZĂ'] the centre badge turns green · P.sub2 = [t, index, 'TEXT'] extra line under one item
  function symptomMap(tl, ph, pt, P, t) {
    let s = ''; const H = P.h || 420, CX = 457, CY = H / 2 + 6, items = P.items || [];
    const POS = [[160, 78], [754, 78], [160, CY + 4], [754, CY + 4], [160, H - 60], [754, H - 60]];
    const dxOn = P.dx && t >= P.dx[0], kd = dxOn ? eo((t - P.dx[0]) / .4) : 0;
    // links from the engine to each lit symptom
    items.forEach(([ti], i) => { if (t < ti) return; const [x, y] = POS[i], k = eo((t - ti) / .35);
      const ex = lerp(CX, x, k), ey = lerp(CY, y, k); s += `<line x1="${CX}" y1="${CY}" x2="${f(ex)}" y2="${f(ey)}" stroke="${dxOn ? C.grn : C.red}" stroke-width="4" stroke-dasharray="10 8" stroke-dashoffset="${f(-tl * 40)}" opacity=".8"/>`; });
    // engine block icon (generic)
    const pulse = 1 + (items.some(([ti]) => t >= ti && t - ti < .4) ? .05 * Math.sin(tl * 30) : 0), ec = dxOn ? C.grn : items.some(([ti]) => t >= ti) ? C.red : C.cy;
    s += `<g transform="translate(${CX} ${CY}) scale(${f(pulse)})"><rect x="-108" y="-50" width="216" height="128" rx="16" fill="${C.body}" stroke="${ec}" stroke-width="6"/><rect x="-96" y="-98" width="192" height="54" rx="10" fill="${C.body2}" stroke="${ec}" stroke-width="5"/>`;
    for (let i = 0; i < 4; i++) s += `<circle cx="${-66 + i * 44}" cy="-71" r="14" fill="none" stroke="${ec}" stroke-width="4"/>`;
    s += `<path d="M -80 78 L 80 78 L 62 112 L -62 112 Z" fill="${C.body2}" stroke="${ec}" stroke-width="5"/>`;
    if (dxOn) s += `<g transform="scale(${f(eb2(kd))})"><circle cx="0" cy="14" r="40" fill="#16A34A"/>` + emoji(0, 14, 50, 'stethoscope') + '</g>';
    s += '</g>';
    if (dxOn) s += tag(CX, CY + 138, P.dx[1] || 'DIAGNOZĂ', C.grn, 'middle', 19, kd);
    // symptom nodes
    items.forEach(([ti, lab, em, sub], i) => { if (t < ti) return; const [x, y] = POS[i], k = eo((t - ti) / .3), c = dxOn ? C.grn : C.red;
      s += `<g transform="translate(${x} ${y}) scale(${f(eb2(k))})"><rect x="-150" y="-38" width="300" height="76" rx="16" fill="rgba(7,20,37,.95)" stroke="${c}" stroke-width="4"/>` + emoji(-114, 0, 46, em) + T(-82, sub ? -2 : 8, lab, { s: lab.length > 14 ? 17 : 20, c: C.w }) + (sub ? T(-82, 24, sub, { s: 14, c: C.yel }) : '') + '</g>'; });
    if (P.sub2 && t >= P.sub2[0]) { const [, i, txt] = P.sub2, [x, y] = POS[i]; s += tag(x, y - 56, txt, C.yel, 'middle', 15, eo((t - P.sub2[0]) / .3)); }
    return s;
  }
  function eb2(p) { p = cl(p); const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(p - 1, 3) + c1 * Math.pow(p - 1, 2); }


  // ---------- turbo lubrication: oil feed from the engine to the bearings; oil leaks on the turbo; obstructed feed (sludge plug) -> bearings starve (Opel Astra H 1.7, 05.12.2026) ----------
  // phases (or P.modes): 'ok' clean oil to the bearings and back to the sump · 'leak' oil leaking on the turbo · 'clog' the feed line closes with deposits, the drops stop, the bearings overheat (red)
  function turboLube(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'leak', 'clog'])[ph] || 'ok';
    const leak = mode === 'leak' || (mode === 'clog' && P.keepLeak !== false), clog = mode === 'clog';
    const k = clog ? eo(pt / 1.4) : 0;  // how closed the feed line is
    let s = '';
    // feed line: engine oil gallery (left, top) -> down into the bearing housing inlet
    const LY = 46, IX = 457;
    s += `<rect x="20" y="${LY - 30}" width="150" height="60" rx="12" fill="${C.body2}" stroke="${C.cyD}" stroke-width="3"/>` + T(95, LY + 6, 'MOTOR', { s: 15, c: C.dim, a: 'middle' });
    s += `<path d="M 170 ${LY} L ${IX - 18} ${LY} Q ${IX} ${LY} ${IX} ${LY + 18} L ${IX} 104" fill="none" stroke="${C.steelD}" stroke-width="22" stroke-linejoin="round"/>`;
    s += `<path d="M 170 ${LY} L ${IX - 18} ${LY} Q ${IX} ${LY} ${IX} ${LY + 18} L ${IX} 104" fill="none" stroke="${C.bg}" stroke-width="12" stroke-linejoin="round"/>`;
    // deposit plug growing inside the line (from the bend towards the engine)
    if (k > 0) { const L = 60 + 170 * k; s += `<path d="M ${IX} 100 L ${IX} ${LY + 18} Q ${IX} ${LY} ${IX - 18} ${LY} L ${f(IX - 18 - L)} ${LY}" fill="none" stroke="#2A1A08" stroke-width="12" stroke-linejoin="round"/>`;
      for (let i = 0; i < 9; i++) { const x = IX - 30 - rnd(i) * L; s += `<circle cx="${f(x)}" cy="${f(LY + (rnd(i + 3) - .5) * 7)}" r="${f(2 + 2 * rnd(i + 7))}" fill="#4A3110"/>`; } }
    // oil drops moving along the feed line (fewer, darker, then none when blocked)
    const nDrops = Math.round(lerp(7, 0, k)); const path = q => { // q 0..1 along the line
      const L1 = IX - 18 - 170, L2 = 104 - (LY + 18), T1 = L1 / (L1 + L2); if (q < T1) return [170 + q / T1 * L1, LY]; return [IX, LY + 18 + (q - T1) / (1 - T1) * L2]; };
    for (let i = 0; i < nDrops; i++) { const q = ((tl * .55 + i / 7) % 1); const [x, y] = path(q); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${clog ? '#9A6A14' : C.oil}"/>`; }
    s += T(250, LY - 22, clog ? 'ALIMENTARE CU ULEI' : 'ULEI DE LA MOTOR', { s: 15, c: clog ? C.red : C.oil });
    // turbo core (side section), bearings red when starved
    s += turboCore(0, 0, 0, { spin: tl * (clog ? lerp(2.4, 1.3, k) : 2.4), oilFeed: !clog || k < .6, bearBad: clog && k > .5 });
    // oil inside the bearing housing -> return to the sump
    const nIn = Math.round(lerp(6, 0, k));
    for (let i = 0; i < nIn; i++) { const q = ((tl * .8 + i / 6) % 1); s += drop(IX, 150 + q * 150, 6, C.oil, .9); }
    s += T(492, 330, 'RETUR ÎN BAIE', { s: 14, c: C.dim });
    if (clog && k > .5) { const g = .5 + .5 * Math.sin(tl * 8); s += glowC(399, 215, 34 + 6 * g, C.red, .22) + glowC(517, 215, 34 + 6 * g, C.red, .22); s += tag(740, 94, 'LAGĂRE FĂRĂ ULEI', C.red, 'middle', 16, cl((k - .5) / .3)); }
    // external leak: drops running down the housing
    if (leak) { for (let i = 0; i < 5; i++) { const q = ((tl * .7 + i / 5) % 1); const x = i % 2 ? 566 : 348; s += drop(x + (i % 2 ? 6 : -6) * q, lerp(240, 400, q), 6, C.oil, 1 - q * .7); }
      s += `<ellipse cx="457" cy="${(P.h || 420) - 14}" rx="${f(150 + 8 * Math.sin(tl * 3))}" ry="9" fill="${C.oil}" opacity=".35"/>`; }
    const Lb = Object.assign({ ok: ['ULEI CURAT SPRE LAGĂRE', C.grn], leak: ['PIERDERI DE ULEI', C.red], clog: ['UNGERE OBTURATĂ', C.red] }, P.labels || {})[mode];
    s += tag(740, 46, Lb[0], Lb[1], 'middle', 18, cl(pt / .25));
    return s;
  }


  // ---------- valve train with roller finger followers: camshaft lobe -> roller rocker (culbutor) -> valve, pivoting on the hydraulic lash adjuster (tachet hidraulic) (Opel / Ford 1.5 diesel, 05.12.2026) ----------
  // phases (or P.modes): 'ok' how it works · 'cam' / 'tap' / 'rock' = the parts named one after another (they stay yellow) · 'worn' = all three damaged (worn lobe, flat roller, sparks, small valve lift) · 'new' = all replaced (green)
  // legend on the right (1 AX CAME · 2 TACHEȚI · 3 CULBUTORI, in the order Sabin says them); P.labels overrides the status tag, P.names the legend rows
  function valvetrain(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'cam', 'tap', 'rock', 'worn', 'new'])[ph] || 'ok';
    const worn = mode === 'worn', nw = mode === 'new', H = P.h || 380;
    const order = ['cam', 'tap', 'rock'], lit = order.indexOf(mode);
    const st = k => worn ? 'bad' : nw ? 'new' : (lit >= 0 && order.indexOf(k) <= lit) ? 'h' : 'n';
    const pulse = .5 + .5 * Math.sin(tl * 9);
    const col = k => ({ n: C.cy, h: C.yel, bad: C.red, new: C.grn })[st(k)];
    const wear = worn ? eo(pt / 1.2) : 0;
    let s = '';
    // geometry (pivot on the lash adjuster, roller under the cam, valve tip on the right)
    const PV = [110, 212], R0 = [310, 186], V0 = [430, 208], CAM = [310, 120], BASE = 46, RR = 22, LOBE = 24 * (1 - .7 * wear);
    const ang = tl * (worn ? 2.0 : 2.4) + 1.2;  // lobe direction (screen angle)
    const lobe = d => { const c = Math.cos(d); return c > 0 ? Math.pow(c, 3) * LOBE : 0; };
    const lift = lobe(Math.PI / 2 - ang);           // lift at the contact point (straight below the cam centre)
    const th = Math.asin(cl(lift / (R0[0] - PV[0]), -.5, .5));
    const rot = (p) => { const dx = p[0] - PV[0], dy = p[1] - PV[1]; return [PV[0] + dx * Math.cos(th) - dy * Math.sin(th), PV[1] + dx * Math.sin(th) + dy * Math.cos(th)]; };
    const R = rot(R0), V = rot(V0), vl = V[1] - V0[1];
    // cylinder head body + combustion chamber
    s += `<rect x="40" y="236" width="470" height="112" rx="14" fill="${C.body}" opacity=".55" stroke="${C.cyD}" stroke-width="2" stroke-dasharray="10 7"/>`;
    s += `<line x1="40" y1="${H - 26}" x2="510" y2="${H - 26}" stroke="${C.cyD}" stroke-width="3"/>` + T(275, H - 6, 'CAMERĂ DE ARDERE', { s: 13, c: C.dim, a: 'middle' });
    // oil gallery feeding the lash adjuster
    s += `<rect x="20" y="292" width="76" height="14" rx="5" fill="${C.body2}" stroke="${C.cyD}" stroke-width="2"/>`;
    for (let i = 0; i < 4; i++) { const k = ((tl * .55 + i / 4) % 1); s += `<circle cx="${f(lerp(26, 92, k))}" cy="299" r="4.5" fill="${C.oil}" opacity="${f(.9 - .4 * k)}"/>`; }
    s += T(24, 284, 'ULEI', { s: 13, c: C.oil });
    // hydraulic lash adjuster (tachet)
    { const c = col('tap'); const pz = st('tap') === 'h' ? 1 + .03 * pulse : 1;
      s += `<g transform="translate(${PV[0]} 268) scale(${f(pz)}) translate(${-PV[0]} -268)"><rect x="${PV[0] - 19}" y="${PV[1] + 6}" width="38" height="104" rx="7" fill="${C.body2}" stroke="${c}" stroke-width="4"/>`;
      s += `<rect x="${PV[0] - 11}" y="${PV[1] + 14}" width="22" height="46" rx="5" fill="${C.steelD}" stroke="${c}" stroke-width="2"/><line x1="${PV[0] - 11}" y1="${PV[1] + 66}" x2="${PV[0] + 11}" y2="${PV[1] + 66}" stroke="${C.oil}" stroke-width="3"/></g>`;
      s += `<circle cx="${PV[0]}" cy="${PV[1]}" r="12" fill="${C.steel}" stroke="${c}" stroke-width="3"/>`;
      if (worn) s += DBL(PV[0] - 34, PV[1] - 4, PV[0] - 34, PV[1] + 30, C.red, 3); }
    // valve: stem, spring between the retainer (moves) and the seat (fixed), head
    { const sx = V0[0], top = V[1] + 4, head = V0[1] + 128 + vl, seatY = 300, ret = V[1] + 22;
      s += `<line x1="${sx - 34}" y1="${V0[1] + 128}" x2="${sx - 52}" y2="${V0[1] + 142}" stroke="${C.cy}" stroke-width="4"/><line x1="${sx + 34}" y1="${V0[1] + 128}" x2="${sx + 52}" y2="${V0[1] + 142}" stroke="${C.cy}" stroke-width="4"/>`;
      let sp = `M ${sx - 22} ${f(ret)}`; const n = 7; for (let i = 1; i <= n; i++) sp += ` L ${i % 2 ? sx + 22 : sx - 22} ${f(lerp(ret, seatY, i / n))}`;
      s += `<path d="${sp}" fill="none" stroke="${C.steel}" stroke-width="4" stroke-linejoin="round"/>`;
      s += `<rect x="${sx - 5}" y="${f(top)}" width="10" height="${f(head - top - 8)}" fill="${C.steel}"/>`;
      s += `<rect x="${sx - 26}" y="${f(ret - 6)}" width="52" height="10" rx="4" fill="${C.steelD}" stroke="${C.steel}" stroke-width="2"/><rect x="${sx - 28}" y="${seatY}" width="56" height="8" rx="3" fill="${C.steelD}"/>`;
      s += `<path d="M ${sx - 6} ${f(head - 12)} L ${sx - 34} ${f(head)} L ${sx + 34} ${f(head)} L ${sx + 6} ${f(head - 12)} Z" fill="${C.steel}" stroke="${C.steelD}" stroke-width="2"/>`;
      s += T(sx + 40, 262, 'SUPAPĂ', { s: 14, c: C.dim });
      if (vl > 6 && !worn) for (let i = 0; i < 3; i++) { const k = ((tl * 1.4 + i / 3) % 1); s += `<circle cx="${f(sx - 46 + i * 46)}" cy="${f(lerp(head - 6, H - 30, k))}" r="4" fill="${C.cy}" opacity="${f(.8 * (1 - k) * cl(vl / 20))}"/>`; } }
    // roller finger follower (culbutor)
    { const c = col('rock'), w = st('rock') === 'h' ? 30 + 2 * pulse : 30;
      s += `<line x1="${PV[0]}" y1="${PV[1]}" x2="${f(V[0] + 6)}" y2="${f(V[1])}" stroke="${c}" stroke-width="${f(w + 6)}" stroke-linecap="round"/><line x1="${PV[0]}" y1="${PV[1]}" x2="${f(V[0] + 6)}" y2="${f(V[1])}" stroke="${C.body2}" stroke-width="${f(w - 2)}" stroke-linecap="round"/>`;
      s += `<circle cx="${PV[0]}" cy="${PV[1]}" r="10" fill="${C.steel}"/>`;
      // roller (flat spot when worn)
      if (worn) { const fa = tl * 3.1; let rp = ''; for (let i = 0; i <= 40; i++) { const a = i / 40 * 2 * Math.PI; let r = RR; const dd = Math.cos(a - fa); if (dd > .82) r = RR * .82 / dd; rp += (i ? 'L' : 'M') + f(R[0] + Math.cos(a) * r) + ' ' + f(R[1] + Math.sin(a) * r); }
        s += `<path d="${rp} Z" fill="${C.steelD}" stroke="${C.red}" stroke-width="4"/>`; }
      else s += `<circle cx="${f(R[0])}" cy="${f(R[1])}" r="${RR}" fill="${C.steelD}" stroke="${c}" stroke-width="4"/>`;
      s += `<circle cx="${f(R[0])}" cy="${f(R[1])}" r="6" fill="${C.steel}"/>`; }
    // camshaft lobe
    { const c = col('cam'); let d = '';
      for (let i = 0; i <= 90; i++) { const a = i / 90 * 2 * Math.PI; const rel = a - ang; let r = BASE + lobe(rel); if (wear > 0 && lobe(rel) > .5) r += wear * 1.4 * Math.sin(a * 47) - wear * 1.2; d += (i ? 'L' : 'M') + f(CAM[0] + Math.cos(a) * r) + ' ' + f(CAM[1] + Math.sin(a) * r); }
      const pz = st('cam') === 'h' ? 1 + .035 * pulse : 1;
      s += `<g transform="translate(${CAM[0]} ${CAM[1]}) scale(${f(pz)}) translate(${-CAM[0]} ${-CAM[1]})"><path d="${d} Z" fill="${C.body2}" stroke="${c}" stroke-width="5"/><circle cx="${CAM[0]}" cy="${CAM[1]}" r="17" fill="${C.steelD}" stroke="${c}" stroke-width="3"/></g>`;
      if (worn) s += spark(R[0], R[1] - RR, tl * 8, C.yel, 7, 24); }
    // number badges on the parts (match the legend)
    const badge = (x, y, k, nr) => { const c = col(k); return `<circle cx="${f(x)}" cy="${f(y)}" r="17" fill="${C.bg}" stroke="${c}" stroke-width="3"/>` + T(x, y + 7, nr, { s: 19, c, a: 'middle', ls: 0 }); };
    const mid = rot([222, 210]);
    s += badge(CAM[0] - 78, CAM[1] - 50, 'cam', '1') + badge(PV[0] + 50, PV[1] + 84, 'tap', '2') + badge(mid[0], mid[1] + 44, 'rock', '3');
    // legend (right)
    const names = P.names || ['AX CU CAME', 'TACHEȚI', 'CULBUTORI'];
    order.forEach((k, i) => { const y = 72 + i * 74, c = col(k), stt = st(k);
      s += `<rect x="560" y="${y - 30}" width="334" height="60" rx="14" fill="rgba(7,20,37,.9)" stroke="${c}" stroke-width="${stt === 'n' ? 2 : 3.5}"/>`;
      s += `<circle cx="592" cy="${y}" r="17" fill="${stt === 'n' ? C.bg : c}" stroke="${c}" stroke-width="3"/>` + T(592, y + 7, String(i + 1), { s: 19, c: stt === 'n' ? c : C.bg, a: 'middle', ls: 0 });
      s += T(622, y + 8, names[i], { s: 21, c: stt === 'n' ? C.w : c });
      if (stt === 'bad') s += xmark(864, y, 12, C.red, 6);
      if (stt === 'new') s += check(864, y, 13, C.grn, 6);
      if (stt === 'h') s += `<circle cx="864" cy="${y}" r="${f(8 + 3 * pulse)}" fill="${C.yel}"/>`; });
    const L = Object.assign({ ok: ['CAMA APASĂ CULBUTORUL', C.cy], cam: ['CONSTATARE', C.yel], tap: ['CONSTATARE', C.yel], rock: ['CONSTATARE', C.yel],
      worn: ['DETERIORAȚI COMPLET', C.red], new: ['TOTUL ÎNLOCUIT', C.grn] }, P.labels || {})[mode];
    s += tag(727, 300, L[0], L[1], 'middle', 19, cl(pt / .25));
    if (mode === 'ok') s += T(727, 344, 'SUPAPA SE DESCHIDE', { s: 15, c: C.dim, a: 'middle' });
    if (worn) s += T(727, 344, 'CURSA SUPAPEI SCADE', { s: 15, c: C.red, a: 'middle', op: f(cl((pt - .6) / .4)) });
    if (nw && P.newSub !== '') s += T(727, 344, P.newSub || 'PIESE NOI', { s: 15, c: C.grn, a: 'middle' });  // P.newSub: '' = fără rândul de sub tag (când tagul spune deja „PIESE NOI”)
    return s;
  }

  // ---------- coolant in the cylinders (cylinder-head problem): 4-cylinder engine in section with its cooling jacket, the expansion tank with a pressure tester,
  // the endoscope camera and its monitor; then the repair: head face machined flat, new valve stem seals (Nissan Primera 2.0 benzină, „nu mai pornește”, 01.01.2027) ----------
  // modes (4th element of a step, or P.modes): 'ok' · 'head' the head is marked · 'c34' the cylinders P.cyl (default [3, 4]) are marked · 'press' pressure test on the expansion tank
  // · 'scope' the endoscope goes into the marked cylinders (P.sw = seconds in the first one, default 1.5) · 'flood' coolant gets into the marked cylinders, the tank level and the pressure drop
  // · 'skim' the head is lifted and its face machined flat · 'seals' new valve stem seals (zoom on one valve). P.labels changes the tag under the engine.
  function headCoolant(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'head', 'c34', 'press', 'scope', 'flood', 'skim', 'seals'])[ph] || 'ok';
    const H = P.h || 420, BAD = P.cyl || [3, 4], CO = '#38A8FF', BW = 104, BT = 110, f2 = x => (+x).toFixed(2);
    const X = i => 70 + (i - 1) * 128, PY = i => (i === 1 || i === 4) ? 150 : 206;
    const fixd = mode === 'skim' || mode === 'seals', test = mode === 'press' || mode === 'scope' || mode === 'flood';
    const marked = mode === 'c34' || mode === 'scope' || mode === 'flood', isBad = i => marked && BAD.includes(i);
    const lift = mode === 'skim' ? 30 * eo(pt / .45) : mode === 'seals' ? 30 * (1 - eo(pt / .45)) : 0, HY = 52 - lift, HBm = HY + 52;
    const pulse = .55 + .45 * Math.sin(tl * 7);
    let s = '';
    // block + cooling jacket (antigel)
    s += `<rect x="50" y="${BT}" width="532" height="224" rx="10" fill="${C.body}" stroke="${C.cyD}" stroke-width="4"/>`;
    const jop = fixd ? .3 : mode === 'press' ? .62 + .33 * Math.sin(tl * 9) : .62;
    [56, X(1) + BW + 6, X(2) + BW + 6, X(3) + BW + 6, X(4) + BW + 6].forEach((x, k) => { s += `<rect x="${x}" y="${BT + 8}" width="${k ? 12 : 10}" height="138" rx="5" fill="${CO}" opacity="${f2(jop)}"/>`; });
    // bores, pistons, coolant on the pistons of the flooded cylinders
    for (let i = 1; i <= 4; i++) { const x = X(i), py = PY(i), bad = isBad(i), col = bad ? C.red : C.cy;
      s += `<rect x="${x}" y="${BT}" width="${BW}" height="206" fill="${C.bg}"/>`;
      s += `<line x1="${x}" y1="${BT}" x2="${x}" y2="${BT + 206}" stroke="${col}" stroke-width="5"/><line x1="${x + BW}" y1="${BT}" x2="${x + BW}" y2="${BT + 206}" stroke="${col}" stroke-width="5"/>`;
      s += `<rect x="${x + BW / 2 - 11}" y="${py + 56}" width="22" height="${BT + 206 - py - 56}" fill="${C.steelD}" opacity=".8"/>`;
      s += `<rect x="${x + 6}" y="${py}" width="${BW - 12}" height="58" rx="6" fill="${C.steelD}" stroke="${C.steel}" stroke-width="3"/>`;
      s += `<rect x="${x + 6}" y="${py + 10}" width="${BW - 12}" height="5" fill="${C.steel}"/><rect x="${x + 6}" y="${py + 22}" width="${BW - 12}" height="5" fill="${C.steel}"/>`;
      if (mode === 'flood' && BAD.includes(i)) { const h = 46 * eo(pt / 2.4), w = 3 * Math.sin(tl * 5 + i);
        s += `<path d="M ${x + 3} ${py} L ${x + 3} ${f(py - h + w)} Q ${x + BW / 2} ${f(py - h - w - 5)} ${x + BW - 3} ${f(py - h - w)} L ${x + BW - 3} ${py} Z" fill="${CO}" opacity=".9"/>`;
        [x + 10, x + BW - 10].forEach((dx, k) => { for (let j = 0; j < 3; j++) { const q = (tl * 1.2 + j / 3 + k * .17 + i * .31) % 1; s += drop(dx, lerp(BT + 8, py - h, q), 5, CO, 1 - q * .4); } }); }
      if (bad) s += `<rect x="${x - 7}" y="${BT + 2}" width="${BW + 14}" height="212" rx="10" fill="none" stroke="${C.red}" stroke-width="4" stroke-dasharray="10 8" opacity="${f2(pulse)}"/>`;
      s += T(x + BW / 2, 361, 'C' + i, { s: 24, a: 'middle', c: bad ? C.red : C.w });
    }
    // sealing plane between head and block
    s += `<rect x="50" y="104" width="532" height="6" fill="${C.steel}" opacity=".55"/>`;
    if (mode === 'flood') BAD.forEach(i => { s += `<rect x="${X(i) - 8}" y="102" width="${BW + 16}" height="9" rx="3" fill="${C.red}" opacity="${f2(pulse)}"/>`; });
    // cylinder head with two valves per cylinder and their stem seals
    const skimDone = mode === 'skim' && pt > 2.3, hcol = mode === 'ok' ? C.cy : fixd ? (mode === 'seals' || skimDone ? C.grn : C.yel) : C.red;
    s += `<rect x="50" y="${f(HY)}" width="532" height="52" rx="10" fill="${mode === 'head' ? 'rgba(255,75,75,' + f2(.16 + .16 * pulse) + ')' : C.body2}" stroke="${hcol}" stroke-width="${mode === 'head' ? 6 : 4}"/>`;
    s += fixd ? T(596, HY + 34, 'CHIULASĂ', { s: 18, c: hcol }) : T(56, HY - 9, 'CHIULASĂ', { s: 18, c: mode === 'ok' ? C.w : hcol });
    for (let i = 1; i <= 4; i++) [30, 74].forEach((dx, j) => { const vx = X(i) + dx, n = (i - 1) * 2 + j;
      s += `<line x1="${vx}" y1="${f(HY + 12)}" x2="${vx}" y2="${f(HBm - 4)}" stroke="${C.steel}" stroke-width="5"/><path d="M ${vx - 17} ${f(HBm)} L ${vx + 17} ${f(HBm)} L ${vx + 7} ${f(HBm - 8)} L ${vx - 7} ${f(HBm - 8)} Z" fill="${C.steel}"/>`;
      const sp = mode === 'seals' ? cl((pt - .55 - n * .11) / .25) : 0, k = sp > 0 ? 1 + .55 * Math.sin(Math.PI * sp) : 1;
      s += `<rect x="${f(vx - 8 * k)}" y="${f(HY + 6 - 3 * (k - 1))}" width="${f(16 * k)}" height="${f(10 * k)}" rx="3" fill="${sp > 0 ? C.grn : C.steelD}"/>`; });
    // endoscope camera through the head, into the marked cylinders one after the other
    if (mode === 'scope') { const sw = P.sw || 1.5, k = pt < sw ? 0 : 1, d = k === 0 ? (pt > sw - .28 ? 1 - eo((pt - (sw - .28)) / .28) : eo(pt / .4)) : eo((pt - sw) / .4);
      const i = BAD[Math.min(k, BAD.length - 1)], cx = X(i) + BW / 2, tip = lerp(HY - 4, PY(i) - 30, d);
      s += `<path d="M ${cx + 44} -6 Q ${cx} 4 ${cx} ${f(HY - 10)} L ${cx} ${f(tip - 6)}" fill="none" stroke="${C.yel}" stroke-width="6" stroke-linecap="round"/><circle cx="${cx}" cy="${f(tip)}" r="8" fill="${C.yel}" stroke="#000" stroke-width="2"/>`;
      if (d > .6) s += `<path d="M ${cx} ${f(tip + 4)} L ${cx - 42} ${PY(i) - 2} L ${cx + 42} ${PY(i) - 2} Z" fill="${C.yel}" opacity="${f2(.17 + .06 * Math.sin(tl * 6))}"/>`; }
    if (!fixd) {
      // expansion tank, connected to the cooling jacket
      const lv = mode === 'flood' ? .62 - .22 * eo(pt / 3) : .62;
      s += `<path d="M 664 160 C 626 160 622 ${f(HY + 26)} 582 ${f(HY + 26)}" fill="none" stroke="${CO}" stroke-width="7" opacity=".75"/>`;
      s += `<rect x="664" y="70" width="150" height="112" rx="14" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
      s += `<rect x="668" y="${f(74 + 104 * (1 - lv))}" width="142" height="${f(104 * lv)}" rx="9" fill="${CO}" opacity=".7"/><rect x="722" y="58" width="34" height="14" rx="4" fill="${C.steel}"/>`;
      s += T(739, 207, 'VAS DE EXPANSIUNE', { s: 16, c: C.w, a: 'middle' });
      if (test) { // pressure tester on the tank cap
        const p = mode === 'press' ? .8 * eo(pt / 1.1) : mode === 'scope' ? .8 : .8 - .36 * eo(pt / 3), gx = 862, gy = 54, a = Math.PI + p * Math.PI, [nx, ny] = P2(gx, gy, 27, a);
        s += `<path d="M 739 58 C 739 26 800 22 828 42" fill="none" stroke="${C.yel}" stroke-width="5"/><circle cx="${gx}" cy="${gy}" r="36" fill="#02070D" stroke="${C.yel}" stroke-width="4"/>`;
        for (let q = 0; q <= 6; q++) { const aa = Math.PI + q / 6 * Math.PI, [x0, y0] = P2(gx, gy, 31, aa), [x1, y1] = P2(gx, gy, 24, aa); s += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${C.w}" stroke-width="2.5"/>`; }
        s += `<line x1="${gx}" y1="${gy}" x2="${f(nx)}" y2="${f(ny)}" stroke="${mode === 'flood' ? C.red : C.yel}" stroke-width="4" stroke-linecap="round"/><circle cx="${gx}" cy="${gy}" r="5" fill="${C.w}"/>`;
        s += T(gx, gy + 24, 'BAR', { s: 12, c: C.dim, a: 'middle' }) + T(gx, 114, 'TEST DE', { s: 15, c: C.yel, a: 'middle', ls: .5 }) + T(gx, 133, 'PRESIUNE', { s: 15, c: C.yel, a: 'middle', ls: .5 }); }
      if (mode === 'scope' || mode === 'flood') { // endoscope monitor: the piston crown seen from above
        const mx = 760, my = 306, R = 60, fl = mode === 'flood' ? eo(pt / 2.4) : 0;
        s += T(mx, 236, '● REC · ENDOSCOP', { s: 15, c: C.red, a: 'middle', op: f2(.6 + .4 * (Math.floor(tl * 2) % 2)) });
        s += `<defs><clipPath id="hcm"><circle cx="${mx}" cy="${my}" r="${R}"/></clipPath></defs><g clip-path="url(#hcm)"><rect x="${mx - R}" y="${my - R}" width="${2 * R}" height="${2 * R}" fill="#2B2620"/>`;
        s += `<ellipse cx="${mx}" cy="${my + 6}" rx="48" ry="42" fill="#6E5E48"/><ellipse cx="${mx}" cy="${my + 6}" rx="30" ry="26" fill="#5A4C3A"/>`;
        if (fl > 0) s += `<ellipse cx="${f(mx + 4 * Math.sin(tl * 2))}" cy="${my + 8}" rx="${f(10 + 40 * fl)}" ry="${f(8 + 32 * fl)}" fill="${CO}" opacity=".88"/>`;
        s += `<circle cx="${mx}" cy="${my}" r="${R}" fill="none" stroke="#000" stroke-width="22" opacity=".5"/></g><circle cx="${mx}" cy="${my}" r="${R}" fill="none" stroke="${mode === 'flood' ? C.red : C.cyD}" stroke-width="3"/>`;
        s += `<line x1="${mx - 12}" y1="${my}" x2="${mx + 12}" y2="${my}" stroke="${C.yel}" stroke-width="2"/><line x1="${mx}" y1="${my - 12}" x2="${mx}" y2="${my + 12}" stroke="${C.yel}" stroke-width="2"/>`;
        if (mode === 'flood') s += tag(mx, my + R + 22, 'ANTIGEL', CO, 'middle', 17, cl(pt / .3)); }
    } else if (mode === 'skim') { // a cutter machines the head face flat
      const q = eio(cl((pt - .55) / 1.7)), cxr = lerp(64, 568, q);
      if (pt > .5) s += `<line x1="54" y1="${f(HBm)}" x2="${f(cxr)}" y2="${f(HBm)}" stroke="${C.grn}" stroke-width="5" stroke-linecap="round"/>`;
      if (pt > .45 && !skimDone) { s += `<circle cx="${f(cxr)}" cy="${f(HBm + 16)}" r="14" fill="${C.steelD}" stroke="${C.yel}" stroke-width="3"/>`;
        for (let j = 0; j < 3; j++) { const [x1, y1] = P2(cxr, HBm + 16, 12, tl * 14 + j * Math.PI / 3), [x2, y2] = P2(cxr, HBm + 16, 12, tl * 14 + j * Math.PI / 3 + Math.PI); s += `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${C.yel}" stroke-width="2.5"/>`; }
        s += spark(cxr, HBm + 2, tl * 9, C.yel, 5, 13); }
      s += T(745, 152, 'RECTIFICARE', { s: 28, c: C.yel, a: 'middle' }) + T(745, 184, 'SUPRAFAȚA CHIULASEI', { s: 17, c: C.w, a: 'middle', ls: .5 }) + T(745, 208, 'PRELUCRATĂ PLAN', { s: 17, c: C.w, a: 'middle', ls: .5 });
      const cp = cl((pt - 2.3) / .35); if (cp > 0) s += `<g opacity="${f2(cp)}"><circle cx="745" cy="270" r="40" fill="rgba(74,222,128,.14)" stroke="${C.grn}" stroke-width="4"/>` + check(745, 270, 21) + T(745, 344, 'PLANĂ', { s: 27, c: C.grn, a: 'middle' }) + '</g>';
    } else { // zoom on one valve: the stem seal keeps the oil from going down the stem
      const zx = 750, k = eo(cl((pt - .5) / .4)), sy = 172 - 40 * (1 - k);
      s += `<circle cx="${zx}" cy="214" r="104" fill="rgba(7,20,37,.62)" stroke="${C.cyD}" stroke-width="3"/>`;
      s += `<rect x="${zx - 50}" y="206" width="100" height="90" rx="6" fill="${C.body2}" stroke="${C.cy}" stroke-width="3"/><rect x="${zx - 9}" y="124" width="18" height="188" rx="4" fill="${C.steel}"/>`;
      for (let j = 0; j < 4; j++) { const q = (tl * .7 + j / 4) % 1, sd = j % 2 ? 17 : -17; s += drop(zx + sd, lerp(132, sy - 4, q), 5, C.oil, k * (1 - q * .7)); }
      s += `<path d="M ${zx - 30} 206 L ${zx - 30} ${f(sy + 10)} Q ${zx - 30} ${f(sy)} ${zx - 20} ${f(sy)} L ${zx + 20} ${f(sy)} Q ${zx + 30} ${f(sy)} ${zx + 30} ${f(sy + 10)} L ${zx + 30} 206 Z" fill="${C.grn}" stroke="#fff" stroke-width="2.5" opacity="${f2(.25 + .75 * k)}"/>`;
      s += T(zx + 40, 182, 'SIMERING', { s: 18, c: C.grn, ls: .5 }) + T(zx + 40, 203, 'NOU', { s: 18, c: C.grn, ls: .5 }) + T(zx - 28, 150, 'ULEI', { s: 17, c: C.oil, a: 'end' }) + T(zx + 58, 262, 'GHID', { s: 16, c: C.w }) + T(zx, 346, 'TIJA SUPAPEI', { s: 16, c: C.w, a: 'middle', ls: .5 });
    }
    const L = Object.assign({ ok: ['CONSTATARE', C.cy], head: ['PROBLEMĂ PE PARTEA DE CHIULASĂ', C.red], c34: [`LA CILINDRII ${BAD.join(' ȘI ')}`, C.red],
      press: ['TESTARE DE PRESIUNE · VASUL DE EXPANSIUNE', C.yel], scope: ['CAMERĂ ENDOSCOPICĂ ÎN CILINDRI', C.yel], flood: [`CILINDRII ${BAD.join(' ȘI ')} SE INUNDĂ CU ANTIGEL`, C.red],
      skim: ['CHIULASA RECTIFICATĂ', C.grn], seals: ['SIMERINGURI NOI LA SUPAPE', C.grn] }, P.labels || {})[mode];
    if (L && L[0]) s += tag(316, H - 22, L[0], L[1], 'middle', 19, cl(pt / .25));
    return s;
  }

  // ---------- oil in the intake + melted DPF core (Nissan Qashqai 1.6 dCi, „lipsă de putere”, 01.01.2027): the air path air filter › turbo › intake › engine,
  // the rocker cover with its oil separator ("capac culbutori" + "filtru epurator") and the breather hose, the DPF after the engine ----------
  // modes, cumulative in this order (4th element of a step, or P.modes): 'ok' · 'turbo' the turbo is marked · 'oil' a lot of oil in the intake · 'dpf' the ceramic core is melted
  // · 'lab' the turbo goes to the lab · 'clean' the intake is cleaned · 'cover' rocker cover + separator replaced (the separator keeps the oil, clean gas goes to the intake). P.labels changes the tag.
  function oilIntake(tl, ph, pt, P) {
    const ORD = ['ok', 'turbo', 'oil', 'dpf', 'lab', 'clean', 'cover'], mode = typeof ph === 'string' ? ph : (P.modes || ORD)[ph] || 'ok', ix = ORD.indexOf(mode);
    const H = P.h || 400, f2 = x => (+x).toFixed(2), BL = '#38BDF8', pulse = .55 + .45 * Math.sin(tl * 7);
    const turboBad = ix >= 1 && ix <= 3, turboLab = ix >= 4, oilOn = ix >= 2 && ix <= 4, clean = ix >= 5, melt = ix >= 3, cover = ix >= 6;
    const pipe = (d, col, w = 22) => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${C.bg}" stroke-width="${w - 8}" stroke-linecap="round" stroke-linejoin="round"/>`;
    const along = (pts, q) => { let L = 0; const seg = []; for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); L += d; }
      let r = q * L; for (let i = 0; i < seg.length; i++) { if (r <= seg[i]) return [lerp(pts[i][0], pts[i + 1][0], r / seg[i]), lerp(pts[i][1], pts[i + 1][1], r / seg[i])]; r -= seg[i]; } return pts[pts.length - 1]; };
    let s = '';
    const icol = oilOn ? C.red : clean ? C.grn : C.cyD, tcol = turboBad ? C.red : turboLab ? BL : C.cy;
    // breather hose from the separator to the intake, before the turbo
    const HOSE = [[725, 120], [725, 58], [200, 58], [200, 178]];
    s += `<path d="M 725 120 L 725 58 L 200 58 L 200 178" fill="none" stroke="${cover ? C.grn : C.cyD}" stroke-width="8" stroke-linejoin="round" opacity=".85"/>`;
    // air filter › turbo › intake › engine
    s += pipe('M 146 188 L 240 188', C.cyD) + pipe('M 282 230 L 282 288 L 474 288', icol);
    s += `<rect x="36" y="150" width="110" height="76" rx="10" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>`;
    for (let i = 0; i < 5; i++) s += `<line x1="${52 + i * 20}" y1="160" x2="${52 + i * 20}" y2="216" stroke="${C.cyD}" stroke-width="4"/>`;
    s += T(91, 252, 'FILTRU AER', { s: 18, c: C.w, a: 'middle', ls: .5 });
    s += `<rect x="474" y="258" width="88" height="60" rx="8" fill="${C.body}" stroke="${icol === C.cyD ? C.cy : icol}" stroke-width="4"/>` + T(518, 346, 'ADMISIE', { s: 19, c: oilOn ? C.red : clean ? C.grn : C.w, a: 'middle', ls: .5 });
    // engine, rocker cover, oil separator
    s += `<rect x="560" y="160" width="210" height="170" rx="10" fill="${C.body}" stroke="${C.cy}" stroke-width="4"/>` + T(665, 256, 'MOTOR', { s: 24, c: C.dim, a: 'middle' });
    const ccol = cover ? (pt < .7 ? C.yel : C.grn) : C.cy;
    s += `<rect x="560" y="110" width="210" height="52" rx="10" fill="${C.body2}" stroke="${ccol}" stroke-width="${cover ? 5 : 4}"/>` + T(570, 133, 'CAPAC', { s: 17, c: cover ? ccol : C.w, ls: .3 }) + T(570, 152, 'CULBUTORI', { s: 17, c: cover ? ccol : C.w, ls: .3 });
    s += `<rect x="690" y="118" width="70" height="36" rx="6" fill="${C.steelD}" stroke="${ccol}" stroke-width="3"/>`;
    for (let i = 0; i < 4; i++) s += `<line x1="${702 + i * 15}" y1="124" x2="${702 + i * 15}" y2="148" stroke="${C.steel}" stroke-width="3"/>`;
    s += T(782, 133, 'FILTRU', { s: 17, c: cover ? ccol : C.w, ls: .3 }) + T(782, 152, 'EPURATOR', { s: 17, c: cover ? ccol : C.w, ls: .3 });
    // turbo
    s += `<circle cx="282" cy="188" r="46" fill="${C.body}" stroke="${tcol}" stroke-width="${turboBad ? 6 : 5}" opacity="${f2(turboBad ? .6 + .4 * pulse : 1)}"/>`;
    for (let j = 0; j < 6; j++) { const a = tl * (turboLab ? 0 : 5) + j * Math.PI / 3, [x1, y1] = P2(282, 188, 10, a), [x2, y2] = P2(282, 188, 36, a + .5); s += `<path d="M ${f(x1)} ${f(y1)} Q ${f((x1 + x2) / 2 + 6 * Math.cos(a))} ${f((y1 + y2) / 2 + 6 * Math.sin(a))} ${f(x2)} ${f(y2)}" fill="none" stroke="${C.steel}" stroke-width="5" stroke-linecap="round"/>`; }
    s += `<circle cx="282" cy="188" r="9" fill="${C.steel}"/>` + T(282, 130, 'TURBINĂ', { s: 19, c: turboBad ? C.red : turboLab ? BL : C.w, a: 'middle', ls: .5 });
    if (turboLab) s += tag(282, 92, 'LA LABORATOR', BL, 'middle', 16, cl(pt / .3));
    // exhaust + DPF
    s += pipe('M 770 292 L 808 292', C.cyD, 18);
    s += `<rect x="806" y="250" width="96" height="84" rx="14" fill="${C.body}" stroke="${melt ? (ix >= 4 ? C.yel : C.red) : C.cy}" stroke-width="4"/>` + T(854, 240, 'DPF', { s: 20, c: melt ? (ix >= 4 ? C.yel : C.red) : C.w, a: 'middle' });
    if (!melt) { for (let i = 0; i < 6; i++) s += `<line x1="${820 + i * 13.5}" y1="262" x2="${820 + i * 13.5}" y2="322" stroke="${C.steel}" stroke-width="4"/>`; }
    else { const m = mode === 'dpf' ? eo(pt / 1.2) : 1, gl = .5 + .5 * Math.sin(tl * 9);
      for (let i = 0; i < 6; i++) { const x = 820 + i * 13.5, mid = i > 0 && i < 5; s += `<path d="M ${x} 262 Q ${f(x + (mid ? 9 * m * Math.sin(i * 2.3) : 0))} ${f(292 + (mid ? 10 * m : 0))} ${f(x + (mid ? 5 * m * Math.cos(i * 1.7) : 0))} 322" fill="none" stroke="${C.steel}" stroke-width="4" opacity="${f2(mid ? 1 - .55 * m : 1)}"/>`; }
      s += `<path d="M 834 280 Q 854 ${f(268 - 4 * m)} 876 284 Q ${f(884 + 4 * m)} 304 868 ${f(314 + 6 * m)} Q 852 ${f(324 + 6 * m)} 838 312 Q 826 298 834 280 Z" fill="${ix >= 4 ? C.org : C.red}" opacity="${f2(m * (ix >= 4 ? .75 : .7 + .25 * gl))}"/>`;
      s += tag(904, 358, ix >= 4 ? 'SE ÎNLOCUIEȘTE' : 'MONOLIT TOPIT', ix >= 4 ? C.yel : C.red, 'end', 15, cl(pt / .3) * (mode === 'dpf' || ix >= 4 ? 1 : 0) + (ix >= 4 ? 1 : 0)); }
    // air on its way to the engine
    const AIR = [[146, 188], [240, 188], [282, 188], [282, 288], [474, 288], [560, 288]];
    for (let i = 0; i < 7; i++) { const [x, y] = along(AIR, (tl * .32 + i / 7) % 1); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.cy}" opacity=".85"/>`; }
    // oil in the intake: a pool along the pipe and in the manifold, drops carried by the air
    if (oilOn) { const g = mode === 'oil' ? eo(pt / 1.4) : 1;
      s += `<path d="M 288 293 L ${f(288 + 186 * g)} 293" stroke="${C.oil}" stroke-width="7" stroke-linecap="round"/><rect x="478" y="${f(314 - 26 * g)}" width="80" height="${f(26 * g)}" rx="4" fill="${C.oil}" opacity=".9"/>`;
      for (let i = 0; i < 5; i++) { const [x, y] = along([[282, 236], [282, 288], [474, 288], [540, 288]], (tl * .45 + i / 5) % 1); s += drop(x, y + 2, 5, C.oil, g); }
      s += `<path d="M 262 222 Q 282 236 304 222" fill="none" stroke="${C.oil}" stroke-width="6" stroke-linecap="round" opacity="${f2(g)}"/>`;
      s += tag(356, 324, 'FOARTE MULT ULEI', C.oil, 'middle', 17, cl((pt - (mode === 'oil' ? .5 : 0)) / .3)); }
    if (clean) { const k = mode === 'clean' ? cl(pt / .5) : 1; s += tag(366, 324, 'CURĂȚATĂ', C.grn, 'middle', 17, k);
      if (mode === 'clean') for (let i = 0; i < 3; i++) { const q = (pt * .6 + i / 3) % 1; s += spark(lerp(290, 540, q), 288, tl * 6 + i, C.grn, 5, 12); } }
    // new separator at work: the oil falls back into the engine, clean gas goes through the hose to the intake
    if (cover) { for (let i = 0; i < 3; i++) { const q = (tl * .8 + i / 3) % 1; s += drop(706 + i * 18, lerp(156, 200, q), 4, C.oil, 1 - q); }
      for (let i = 0; i < 6; i++) { const [x, y] = along(HOSE, (tl * .25 + i / 6) % 1); s += `<circle cx="${f(x)}" cy="${f(y)}" r="4" fill="${C.grn}" opacity=".9"/>`; }
      if (pt > .7) s += tag(725, 86, 'NOI', C.grn, 'middle', 16, cl((pt - .7) / .25)); }
    const L = Object.assign({ ok: ['TRASEUL AERULUI SPRE MOTOR', C.cy], turbo: ['PROBLEMĂ PE PARTEA DE TURBINĂ', C.red], oil: ['PE ADMISIE: FOARTE MULT ULEI', C.red], dpf: ['DPF: MONOLITUL CERAMIC ESTE TOPIT', C.red],
      lab: ['TURBINA: LA LABORATOR, PENTRU VERIFICĂRI', BL], clean: ['ADMISIA: CURĂȚARE PROFESIONALĂ', C.grn], cover: ['CAPAC CULBUTORI + FILTRU EPURATOR: SE ÎNLOCUIESC', C.grn] }, P.labels || {})[mode];
    if (L && L[0]) s += tag(400, H - 19, L[0], L[1], 'middle', 18, cl(pt / .25));
    return s;
  }

  // ---------- variable-geometry turbo + boost gauge: "eroare tip underboost" and "geometrie blocată" (Nissan Juke 1.5 dCi, 01.01.2027) ----------
  // left: the vane ring around the turbine wheel, moved by the actuator rod; right: boost pressure, requested by the ECU (yellow mark) vs real (needle).
  // modes (4th element of a step, or P.modes): 'ok' the vanes move, the real pressure follows the requested one · 'under' the real pressure stays below the requested one
  // · 'stuck' the vanes are blocked by deposits, the rod can't move them, the pressure stays low · 'fixed' cleaned / reconditioned, green. P.labels changes the tag.
  // P.bi (Volvo XC60 2.4 biturbo, 01.01.2027): the left side is a two-stage assembly (small + large turbo) instead of the vane ring; modes 'ok' | 'under' | 'fixed'.
  function vntBoost(tl, ph, pt, P) {
    const mode = typeof ph === 'string' ? ph : (P.modes || ['ok', 'under', 'stuck', 'fixed'])[ph] || 'ok';
    const H = P.h || 400, f2 = x => (+x).toFixed(2), cx = 236, cy = 192, stuck = mode === 'stuck', low = mode === 'under' || stuck, ok = mode === 'ok' || mode === 'fixed';
    const pulse = .55 + .45 * Math.sin(tl * 7), vcol = stuck ? C.red : mode === 'fixed' ? C.grn : C.cy;
    let s = '';
    if (P.bi) { // two-stage assembly: a small and a large turbo in series (no vane ring)
      const col = low ? C.red : mode === 'fixed' ? C.grn : C.cy, wheel = (x, y, r, sp) => { let g = `<circle cx="${x}" cy="${y}" r="${r}" fill="${C.body}" stroke="${col}" stroke-width="5" opacity="${f2(low ? .65 + .35 * pulse : 1)}"/>`;
        for (let j = 0; j < 8; j++) { const a = tl * sp + j * Math.PI / 4, [x1, y1] = P2(x, y, r * .16, a), [x2, y2] = P2(x, y, r * .8, a + .7), [qx, qy] = P2(x, y, r * .55, a + .1); g += `<path d="M ${f(x1)} ${f(y1)} Q ${f(qx)} ${f(qy)} ${f(x2)} ${f(y2)}" fill="none" stroke="${C.steel}" stroke-width="6" stroke-linecap="round"/>`; }
        return g + `<circle cx="${x}" cy="${y}" r="${f(r * .15)}" fill="${C.steel}"/>`; };
      s += `<path d="M 40 250 L 100 250 M 250 210 C 290 190 300 170 318 150 M 392 110 L 450 110" fill="none" stroke="${C.cyD}" stroke-width="20" stroke-linecap="round"/><path d="M 40 250 L 100 250 M 250 210 C 290 190 300 170 318 150 M 392 110 L 450 110" fill="none" stroke="${C.bg}" stroke-width="12" stroke-linecap="round"/>`;
      s += wheel(170, 236, 96, low ? 1.6 : 4) + wheel(354, 118, 60, low ? 2.4 : 7);
      for (let i = 0; i < 6; i++) { const q = (tl * (low ? .3 : .7) + i / 6) % 1, x = lerp(40, 450, q), y = q < .15 ? 250 : q < .55 ? lerp(250, 236, (q - .15) / .4) : q < .8 ? lerp(210, 130, (q - .55) / .25) : 110; s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.cy}" opacity=".85"/>`; }
      s += T(170, 364, 'TURBINA MARE', { s: 17, c: low ? C.red : C.w, a: 'middle', ls: .5 }) + T(354, 44, 'TURBINA MICĂ', { s: 17, c: low ? C.red : C.w, a: 'middle', ls: .5 }) + T(40, 34, 'ANSAMBLU BITURBO', { s: 19, c: low ? C.red : mode === 'fixed' ? C.grn : C.w, ls: .5 });
      if (mode === 'fixed' && pt > .5) s += tag(354, 212, 'RECONDIȚIONAT', C.grn, 'middle', 18, cl((pt - .5) / .3));
    } else {
    // turbine housing, vane ring, wheel
    s += `<circle cx="${cx}" cy="${cy}" r="152" fill="${C.body}" stroke="${C.cyD}" stroke-width="5"/><circle cx="${cx}" cy="${cy}" r="66" fill="${C.bg}" stroke="${C.cyD}" stroke-width="3"/>`;
    const va = stuck ? 64 + 1.2 * Math.sin(tl * 30) * (pt < 1.6 ? 1 : .4) : 44 + 20 * Math.sin(tl * 1.9);   // vane angle (deg) against the radius
    for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5, [px, py] = P2(cx, cy, 108, a), d = a * 180 / Math.PI + va;
      s += `<g transform="translate(${f(px)} ${f(py)}) rotate(${f(d)})"><rect x="-30" y="-7" width="60" height="14" rx="7" fill="${stuck ? '#5A2A2A' : C.steelD}" stroke="${vcol}" stroke-width="3"/></g><circle cx="${f(px)}" cy="${f(py)}" r="5" fill="${vcol}"/>`;
      if (stuck) { const k = eo(pt / .8); s += `<circle cx="${f(px + 9 * Math.cos(a + 1))}" cy="${f(py + 9 * Math.sin(a + 1))}" r="${f(9 * k + 2 * rnd(i))}" fill="#15110E" stroke="#3A2C20" stroke-width="2" opacity="${f2(.9 * k)}"/><circle cx="${f(px - 12 * Math.cos(a - .6))}" cy="${f(py - 12 * Math.sin(a - .6))}" r="${f(6 * k)}" fill="#15110E" opacity="${f2(.85 * k)}"/>`; } }
    const w = tl * (low ? 2.2 : 7);
    for (let j = 0; j < 9; j++) { const a = w + j * 2 * Math.PI / 9, [x1, y1] = P2(cx, cy, 12, a), [x2, y2] = P2(cx, cy, 58, a + .7), [qx, qy] = P2(cx, cy, 40, a + .1); s += `<path d="M ${f(x1)} ${f(y1)} Q ${f(qx)} ${f(qy)} ${f(x2)} ${f(y2)}" fill="none" stroke="${C.steel}" stroke-width="6" stroke-linecap="round"/>`; }
    s += `<circle cx="${cx}" cy="${cy}" r="13" fill="${C.steel}"/>`;
    // exhaust gas through the vanes onto the wheel
    for (let i = 0; i < 8; i++) { const q = (tl * (low ? .35 : .8) + i / 8) % 1, a = i * Math.PI / 4 + q * 1.6, [x, y] = P2(cx, cy, lerp(146, 70, q), a); s += `<circle cx="${f(x)}" cy="${f(y)}" r="5" fill="${C.org}" opacity="${f2(.9 * (1 - q * .5))}"/>`; }
    // actuator rod
    const rx = stuck ? 2 * Math.sin(tl * 30) : 12 * Math.sin(tl * 1.9);
    s += `<line x1="${f(70 + rx)}" y1="356" x2="${f(148 + rx * .6)}" y2="296" stroke="${vcol}" stroke-width="7" stroke-linecap="round"/><rect x="${f(22 + rx)}" y="338" width="62" height="34" rx="10" fill="${C.body2}" stroke="${vcol}" stroke-width="4"/>`;
    s += T(120, 392, 'ACȚIONARE', { s: 16, c: C.w, ls: .5 }) + T(cx, 26, 'GEOMETRIA VARIABILĂ', { s: 19, c: stuck ? C.red : C.w, a: 'middle', ls: .5 });
    if (stuck && pt > .5) s += xmark(cx, cy, 26, C.red, 10);
    }
    // boost gauge: requested vs real
    const gx = 668, gy = 250, R = 150, tgt = .74, real = low ? .36 + .015 * Math.sin(tl * 6) : tgt + .02 * Math.sin(tl * 3);
    const nd = mode === 'under' ? lerp(tgt, real, eo(pt / .9)) : real;
    const arc = (a0, a1, r, col, sw, op = 1) => { const [x0, y0] = P2(gx, gy, r, Math.PI + a0 * Math.PI), [x1, y1] = P2(gx, gy, r, Math.PI + a1 * Math.PI); return `<path d="M ${f(x0)} ${f(y0)} A ${r} ${r} 0 0 1 ${f(x1)} ${f(y1)}" fill="none" stroke="${col}" stroke-width="${sw}" opacity="${op}"/>`; };
    s += arc(0, 1, R, 'rgba(255,255,255,.1)', 26);
    s += low ? arc(0, nd, R, C.red, 22) + arc(nd, tgt, R, C.red, 22, f2(.25 + .25 * pulse)) : arc(0, nd, R, C.grn, 22);
    for (let i = 0; i <= 10; i++) { const a = Math.PI + i / 10 * Math.PI, [x0, y0] = P2(gx, gy, R - 18, a), [x1, y1] = P2(gx, gy, R - (i % 5 ? 30 : 40), a); s += `<line x1="${f(x0)}" y1="${f(y0)}" x2="${f(x1)}" y2="${f(y1)}" stroke="${C.w}" stroke-width="${i % 5 ? 3 : 5}" opacity=".7"/>`; }
    { const a = Math.PI + tgt * Math.PI, [tx, ty] = P2(gx, gy, R + 20, a), [b1x, b1y] = P2(gx, gy, R + 44, a - .09), [b2x, b2y] = P2(gx, gy, R + 44, a + .09);
      s += `<path d="M ${f(tx)} ${f(ty)} L ${f(b1x)} ${f(b1y)} L ${f(b2x)} ${f(b2y)} Z" fill="${C.yel}"/>` + T(tx + 16, ty - 34, 'CERUTĂ', { s: 17, c: C.yel, a: 'middle', ls: .5 }); }
    { const a = Math.PI + nd * Math.PI, [nx, ny] = P2(gx, gy, R - 34, a), [p1x, p1y] = P2(gx, gy, 13, a + Math.PI / 2), [p2x, p2y] = P2(gx, gy, 13, a - Math.PI / 2);
      s += `<path d="M ${f(p1x)} ${f(p1y)} L ${f(nx)} ${f(ny)} L ${f(p2x)} ${f(p2y)} Z" fill="${low ? C.red : C.grn}"/><circle cx="${gx}" cy="${gy}" r="20" fill="#0B1F36" stroke="${C.w}" stroke-width="5"/>`;
      const [lx, ly] = P2(gx, gy, R - 88, a - .42); s += T(lx, ly + 6, 'REALĂ', { s: 17, c: low ? C.red : C.grn, a: 'middle', ls: .5 }); }
    s += T(gx, gy + 52, 'PRESIUNE TURBO', { s: 19, c: C.w, a: 'middle', ls: .5 });
    if (low) s += tag(gx, 46, 'UNDERBOOST', C.red, 'middle', 22, mode === 'under' ? cl((pt - .5) / .3) : 1);
    const L = Object.assign({ ok: ['TURBINĂ CU GEOMETRIE VARIABILĂ', C.cy], under: ['UNDERBOOST: PRESIUNE REALĂ SUB CEA CERUTĂ', C.red], stuck: ['GEOMETRIE BLOCATĂ: PALETELE NU SE MAI MIȘCĂ', C.red],
      fixed: ['GEOMETRIE CURĂȚATĂ: PRESIUNE CORECTĂ', C.grn] }, P.bi ? { ok: ['ANSAMBLU BITURBO: DOUĂ TURBINE ÎN SERIE', C.cy], under: ['UNDERBOOST PE ANSAMBLUL BITURBO', C.red], fixed: ['ANSAMBLUL BITURBO: RECONDIȚIONAT', C.grn] } : {}, P.labels || {})[mode];
    if (L && L[0]) s += tag(520, H - 19, L[0], L[1], 'middle', 18, cl(pt / .25));
    return s;
  }

  return { headCoolant, oilIntake, vntBoost, valvetrain, turboLube, symptomMap, oilJets, cylScope, chainKit, shelfFill, dpfRecon, coreMaterial, dpfCoating, vagEgrDpf, waterCooler, photoId, popsBangs, madeInRo, commonRail, injectorParts, combustionTest, timingKit, intakeFlow, vacuumCapsule, causeEffect, _gauge, dpfBackpressure, euro7Kit, euro7Line, valueVsLabor, injectorSet, turboBlowby, turboPlay, turboOil, injectorSpray, chainSkip, wastegate, pistonSeize, systemMap, oilPaths, railPressure, engineSwap, camTiming, coolingHybrid, oilFilter, camWear, route, sensorFeedback, fuelFilterFlow, pressureLag, tankCondens, liveData, injectorReturn, supplyChain, controlLoop, scopeTrace, wearCurve, dpfFlow, regenModes, postInject, egrLoop, filingsSpread, pumpLube, decanterFilter };
})();
