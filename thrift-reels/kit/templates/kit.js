/* ScanForWorth reel kit runtime.
 *
 * Contract for headless rendering:
 *   await window.__ready          -> fonts, data and images are loaded, layout is measured
 *   window.__duration            -> total seconds
 *   window.seek(t)               -> draws the exact frame at time t (pure function of t, no timers)
 *
 * URL params:  data=<json url>  frame=full|phone|card  bg=default|transparent|ink|#hex
 *              motion=reel|app  taps=1|0  theme=dark  warn=1|0  play=1 (browser preview only)  t=<sec>
 */
(function () {
  const P = new URLSearchParams(location.search);
  const opt = {
    frame: ['full', 'phone', 'card'].includes(P.get('frame')) ? P.get('frame') : 'full',
    bg: P.get('bg') || 'default',
    motion: P.get('motion') === 'app' ? 'app' : 'reel',
    taps: P.get('taps') !== '0',
    theme: P.get('theme') || 'dark',
    warn: P.get('warn') !== '0',
  };

  // ---------------------------------------------------------------- utils
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, p) => a + (b - a) * p;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const bezier = (x1, y1, x2, y2) => {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
    const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const sx = t => ((ax * t + bx) * t + cx) * t;
    const sy = t => ((ay * t + by) * t + cy) * t;
    const dx = t => (3 * ax * t + 2 * bx) * t + cx;
    return x => {
      if (x <= 0) return 0;
      if (x >= 1) return 1;
      let t = x;
      for (let i = 0; i < 8; i++) {
        const e = sx(t) - x;
        if (Math.abs(e) < 1e-6) break;
        const d = dx(t);
        if (Math.abs(d) < 1e-6) break;
        t -= e / d;
      }
      return sy(clamp(t));
    };
  };
  const ease = {
    linear: x => x,
    // RN Easing.inOut(Easing.quad) — app/scan.tsx scan line
    inOutQuad: x => (x < 0.5 ? 2 * x * x : 1 - 2 * (1 - x) * (1 - x)),
    // RN Easing.inOut(Easing.sin) — src/components/promo.tsx float clock
    inOutSin: x => -(Math.cos(Math.PI * x) - 1) / 2,
    outCubic: x => 1 - Math.pow(1 - x, 3),
    outQuint: x => 1 - Math.pow(1 - x, 5),
    inOutCubic: x => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    ios: bezier(0.32, 0.72, 0, 1), // UIKit navigation push (approximation)
    scroll: bezier(0.25, 0.1, 0.25, 1),
    bezier,
  };

  // ---------------------------------------------------------------- dom
  const h = (tag, cls, style, kids) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (style) Object.assign(e.style, style);
    (Array.isArray(kids) ? kids : kids != null ? [kids] : []).forEach(k => e.append(k instanceof Node ? k : document.createTextNode(String(k))));
    return e;
  };
  const T = (v, text, color, style) => {
    const e = h('div', `t t-${v}`, style, text);
    if (color) e.style.color = color;
    return e;
  };
  const icon = (name, size, color, stroke = 2, style) => {
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('viewBox', '0 0 24 24');
    s.setAttribute('width', size);
    s.setAttribute('height', size);
    s.setAttribute('fill', 'none');
    s.setAttribute('stroke', color);
    s.setAttribute('stroke-width', stroke);
    s.setAttribute('stroke-linecap', 'round');
    s.setAttribute('stroke-linejoin', 'round');
    s.setAttribute('class', 'ic');
    s.innerHTML = (window.LUCIDE || {})[name] || '';
    if (style) Object.assign(s.style, style);
    return s;
  };
  const C = {
    ink: '#0A0B0A', inkRaised: '#121412', inkCard: '#181B18', inkSunken: '#060706',
    line: 'rgba(237,242,230,0.08)', lineStrong: 'rgba(237,242,230,0.16)',
    text: '#EDF2E6', textMuted: 'rgba(237,242,230,0.62)', textFaint: 'rgba(237,242,230,0.38)',
    lime: '#D4FF3A', limeGlow: 'rgba(212,255,58,0.14)', onLime: '#0A0B0A',
    coral: '#FF6B4A', coralGlow: 'rgba(255,107,74,0.14)', amber: '#FFC23D', amberGlow: 'rgba(255,194,61,0.14)',
    sky: '#7CC8FF', skyGlow: 'rgba(124,200,255,0.14)', violet: '#B79CFF', violetGlow: 'rgba(183,156,255,0.14)',
  };
  const STATUS_META = {
    keep: { label: 'Keeping', color: C.sky, glow: C.skyGlow },
    to_list: { label: 'To list', color: C.amber, glow: C.amberGlow },
    listed: { label: 'Listed', color: C.violet, glow: C.violetGlow },
    sold: { label: 'Sold', color: C.lime, glow: C.limeGlow },
  };
  const DEMAND_META = {
    hot: { label: 'Hot demand', color: C.lime },
    steady: { label: 'Steady demand', color: C.amber },
    slow: { label: 'Slow mover', color: C.coral },
  };
  const GRADE_COLORS = { A: C.lime, B: C.sky, C: C.amber, D: C.coral };
  const GRADE_WORDS = { A: 'Like new', B: 'Light wear', C: 'Visible wear', D: 'For parts' };
  const PLATFORMS = [
    { id: 'ebay', name: 'eBay', feePct: 13.6, feeFixed: 0.4, titleLimit: 80, bestFor: 'Electronics, parts, collectibles', hashtags: false },
    { id: 'facebook', name: 'Facebook Marketplace', feePct: 0, feeFixed: 0, titleLimit: 100, bestFor: 'Furniture, bulky & local pickup', hashtags: false },
    { id: 'mercari', name: 'Mercari', feePct: 12.9, feeFixed: 0.5, titleLimit: 80, bestFor: 'Everyday goods, toys, gadgets', hashtags: false },
    { id: 'poshmark', name: 'Poshmark', feePct: 20, feeFixed: 0, titleLimit: 80, bestFor: 'Brand-name fashion & bags', hashtags: false },
    { id: 'depop', name: 'Depop', feePct: 3.3, feeFixed: 0.45, titleLimit: 80, bestFor: 'Vintage & streetwear', hashtags: true },
    { id: 'etsy', name: 'Etsy', feePct: 9.5, feeFixed: 0.45, titleLimit: 140, bestFor: 'Vintage 20+ yrs, handmade', hashtags: false },
    { id: 'offerup', name: 'OfferUp', feePct: 0, feeFixed: 0, titleLimit: 70, bestFor: 'Local cash sales', hashtags: false },
    { id: 'vinted', name: 'Vinted', feePct: 0, feeFixed: 0, titleLimit: 100, bestFor: 'Clothing, buyer pays fees', hashtags: false },
  ];
  const getPlatform = id => PLATFORMS.find(p => p.id === String(id || '').toLowerCase()) || PLATFORMS[0];

  // src/lib/money.ts
  const CURRENCIES = { USD: '$', EUR: '€', GBP: '£', CAD: 'CA$', AUD: 'A$', INR: '₹', JPY: '¥' };
  const symbolFor = code => CURRENCIES[code] ?? `${code} `;
  const money = (value, currency = 'USD', o = {}) => {
    const v = Number.isFinite(value) ? value : 0;
    const abs = Math.abs(v);
    const digits = o.cents && abs < 1000 ? 2 : 0;
    const body = abs.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits });
    const sign = v < 0 ? '−' : o.signed && v > 0 ? '+' : '';
    return `${sign}${symbolFor(currency)}${body}`;
  };

  // shared pieces (src/components/ui.tsx)
  const ui = {
    pill(label, color, glow) {
      return h('div', 'pill', { background: glow || 'transparent', borderColor: glow ? 'transparent' : color }, [
        h('div', 'dot', { background: color }),
        T('label', label, color),
      ]);
    },
    grade(g, size = 44) {
      const e = h('div', 'grade', { width: `${size}px`, height: `${size}px`, borderColor: GRADE_COLORS[g] });
      e.append(T('num', g, GRADE_COLORS[g], { fontSize: `${size * 0.42}px`, lineHeight: '1' }));
      return e;
    },
    button(label, kind = 'primary', iconName, size = 'lg') {
      const fg = kind === 'primary' ? C.onLime : C.text;
      const e = h('div', `btn ${kind} ${size === 'md' ? 'md' : ''}`);
      if (iconName) e.append(icon(iconName, size === 'md' ? 16 : 18, fg));
      const lbl = T('title', label, fg);
      e.append(lbl);
      e._label = lbl;
      return e;
    },
    chip(label, active, color = C.lime) {
      const e = h('div', 'chip', active ? { background: color, borderColor: color } : null);
      e.append(T('small', label, active ? C.onLime : C.text));
      return e;
    },
    header({ kicker, title, right, insetsTop }) {
      const e = h('div', 'header', { paddingTop: `${insetsTop + 8}px` });
      e.append(h('div', 'iconBtn', null, icon('ChevronLeft', 22, C.text)));
      const mid = h('div', 'col', { flex: '1', alignItems: 'center', minWidth: '0' });
      if (kicker) mid.append(T('label', kicker));
      if (title) mid.append(T('title', title, null, { whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', maxWidth: '100%' }));
      e.append(mid);
      e.append(h('div', 'row', { minWidth: '40px', justifyContent: 'flex-end' }, right || []));
      return e;
    },
    // <Screen glow>: LinearGradient rgba(212,255,58,.10)->0, start (0.85,0) end (0.3,0.45), unit space
    glow() {
      const d = h('div', 'screen-glow');
      d.innerHTML = `<svg width="100%" height="100%" preserveAspectRatio="none" viewBox="0 0 1 1"><defs><linearGradient id="g${Math.random().toString(36).slice(2, 7)}" x1="0.85" y1="0" x2="0.3" y2="0.45"><stop offset="0" stop-color="rgb(212,255,58)" stop-opacity="0.10"/><stop offset="1" stop-color="rgb(212,255,58)" stop-opacity="0"/></linearGradient></defs><rect width="1" height="1" fill="url(#${''})"/></svg>`;
      const id = d.querySelector('linearGradient').id;
      d.querySelector('rect').setAttribute('fill', `url(#${id})`);
      return d;
    },
    // iOS UIActivityIndicatorView (medium): 8 spokes, 1 rev/s
    spinner(color, size = 20) {
      const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
      s.setAttribute('viewBox', '-10 -10 20 20');
      s.setAttribute('width', size);
      s.setAttribute('height', size);
      s.setAttribute('class', 'ic');
      let inner = '';
      for (let i = 0; i < 8; i++) inner += `<line x1="0" y1="-4.2" x2="0" y2="-8.4" stroke="${color}" stroke-width="2.2" stroke-linecap="round" transform="rotate(${i * 45})"/>`;
      s.innerHTML = inner;
      s.setTime = t => {
        const step = Math.floor(t * 8) % 8;
        [...s.children].forEach((l, i) => l.setAttribute('opacity', String(0.25 + 0.75 * (((i - step + 8) % 8) / 7))));
      };
      s.setTime(0);
      return s;
    },
    alert(title, message, button = 'OK') {
      const dim = h('div', 'alert-dim');
      const a = h('div', 'alert', null, [h('div', 'a-title', null, title), h('div', 'a-msg', null, message), h('div', 'a-btn', null, button)]);
      return { dim, el: a };
    },
  };

  // ---------------------------------------------------------------- status bar
  const statusBar = (time, battery) => {
    const sb = h('div', 'statusbar');
    sb.append(h('div', 'time', null, time));
    const right = h('div', 'right');
    right.innerHTML = `
      <svg width="19" height="12" viewBox="0 0 19 12"><rect x="0" y="7.5" width="3.2" height="4.5" rx="0.9" fill="#fff"/><rect x="5.1" y="5.2" width="3.2" height="6.8" rx="0.9" fill="#fff"/><rect x="10.2" y="2.7" width="3.2" height="9.3" rx="0.9" fill="#fff"/><rect x="15.3" y="0" width="3.2" height="12" rx="0.9" fill="#fff"/></svg>
      <svg width="17" height="12" viewBox="0 0 17 12"><path d="M8.5 2.4c2.4 0 4.6.9 6.3 2.5l1.2-1.2A10.6 10.6 0 0 0 8.5.7 10.6 10.6 0 0 0 1 3.7l1.2 1.2a9 9 0 0 1 6.3-2.5z" fill="#fff"/><path d="M8.5 5.9c1.4 0 2.7.5 3.7 1.4l1.2-1.2a7 7 0 0 0-9.8 0l1.2 1.2c1-.9 2.3-1.4 3.7-1.4z" fill="#fff"/><path d="M8.5 9.3c.5 0 1 .2 1.3.5L8.5 11.2 7.2 9.8c.3-.3.8-.5 1.3-.5z" fill="#fff"/></svg>
      <svg width="28" height="13" viewBox="0 0 28 13"><rect x="0.5" y="0.5" width="24" height="12" rx="3.8" stroke="#fff" stroke-opacity="0.35" fill="none"/><rect x="2" y="2" width="${(21 * clamp(battery)).toFixed(2)}" height="9" rx="2.5" fill="#fff"/><path d="M26 4.3v4.4c.8-.3 1.4-1.2 1.4-2.2s-.6-1.9-1.4-2.2z" fill="#fff" fill-opacity="0.4"/></svg>`;
    sb.append(right);
    return sb;
  };

  // ---------------------------------------------------------------- data
  const resolveMedia = (data, base) => {
    const fix = v => (typeof v === 'string' && v && !/^(data:|https?:|blob:)/.test(v) ? new URL(v, base).href : v);
    data.photo = fix(data.photo || data.item?.imageUri);
    data.studio_photo = fix(data.studio_photo);
    if (data.item) data.item.imageUri = fix(data.item.imageUri) || data.photo;
    if (Array.isArray(data.photos)) data.photos = data.photos.map(fix);
    return data;
  };
  const loadData = async () => {
    if (window.__DATA__) return resolveMedia(structuredClone(window.__DATA__), window.__DATA_BASE__ || location.href);
    const src = P.get('data');
    if (!src) throw new Error('No data: inject window.__DATA__ or pass ?data=path/to/result.json');
    const url = new URL(src, location.href);
    const r = await fetch(url);
    if (!r.ok) throw new Error(`Could not load ${url}: ${r.status}`);
    return resolveMedia(await r.json(), url.href);
  };
  const loadImage = src =>
    new Promise(res => {
      if (!src) return res(null);
      const img = new Image();
      img.onload = () => img.decode().then(() => res(img), () => res(img));
      img.onerror = () => res(null);
      img.src = src;
    });

  const warnings = [];
  const warn = msg => {
    warnings.push(msg);
    console.warn(`[reel-kit] ${msg}`);
  };

  // ---------------------------------------------------------------- framing
  // Logical device: iPhone 16 Pro Max (440 x 956 pt). In frame=full the 9:16 canvas shows 440 x 782 pt of it.
  const DEVICE = { W: 440, H: 956 };
  const FULL_SCALE = 1080 / DEVICE.W;
  const buildFrame = stage => {
    if (opt.frame === 'card') {
      const wrap = h('div', 'cardframe floating');
      stage.append(wrap);
      return { kind: 'card', cardRoot: wrap, W: DEVICE.W, H: DEVICE.H, insets: { top: 59, bottom: 34 } };
    }
    if (opt.frame === 'phone') {
      const W = DEVICE.W, H = DEVICE.H, B = 12;
      const phone = h('div', 'phone', { width: `${W + 2 * B}px`, height: `${H + 2 * B}px` });
      phone.append(h('div', 'phone-body'), h('div', 'phone-bezel'));
      [
        { left: '-3px', top: '178px', width: '4px', height: '33px' },
        { left: '-3px', top: '238px', width: '4px', height: '64px' },
        { left: '-3px', top: '316px', width: '4px', height: '64px' },
        { right: '-3px', top: '262px', width: '4px', height: '102px' },
      ].forEach(s => phone.append(h('div', 'phone-btn', s)));
      const vp = h('div', 'viewport', { left: `${B}px`, top: `${B}px`, width: `${W}px`, height: `${H}px` });
      phone.append(vp);
      vp.append(h('div', 'island'));
      phone.append(h('div', 'glass-glare', { left: `${B}px`, top: `${B}px`, width: `${W}px`, height: `${H}px` }));
      const s = 1640 / (H + 2 * B);
      Object.assign(phone.style, {
        left: `${540 - (W + 2 * B) / 2}px`,
        top: `${960 - (H + 2 * B) / 2}px`,
        transform: `perspective(2400px) rotateY(-9deg) rotateX(3deg) rotateZ(-4deg) scale(${s})`,
      });
      stage.append(phone);
      return { kind: 'phone', vp, W, H, insets: { top: 59, bottom: 34 } };
    }
    const W = DEVICE.W, H = 1920 / FULL_SCALE;
    const vp = h('div', 'viewport', { width: `${W}px`, height: `${H}px`, transform: `scale(${FULL_SCALE})` });
    stage.append(vp);
    return { kind: 'full', vp, W, H, insets: { top: 59, bottom: 34 } };
  };

  // ---------------------------------------------------------------- boot
  const SFW = (window.SFW = { screens: {}, h, T, icon, ui, C, ease, clamp, lerp, seg, money, symbolFor, getPlatform, PLATFORMS, STATUS_META, DEMAND_META, GRADE_COLORS, GRADE_WORDS, opt, warn });

  // timeline: [{name, transitionIn}]
  SFW.boot = playlist => {
    window.__ready = (async () => {
      const stage = document.getElementById('stage') || document.body.appendChild(h('div', null, null));
      stage.id = 'stage';
      document.body.classList.add(opt.bg === 'transparent' ? 'bg-none' : opt.frame === 'full' || opt.bg === 'ink' ? 'bg-ink' : 'bg-default');
      if (opt.bg.startsWith('#')) document.body.style.background = opt.bg;
      if (opt.theme !== 'dark') warn(`theme=${opt.theme}: ScanForWorth is dark-only (app.json userInterfaceStyle "dark"); rendering dark.`);

      const data = await loadData();
      const families = ['400 12px Bricolage', '500 12px Bricolage', '600 12px Bricolage', '700 12px Bricolage', '800 12px Bricolage', '500 12px JBMono', '700 12px JBMono', '400 12px SysUI', '600 12px SysUI'];
      await Promise.all(families.map(f => document.fonts.load(f)));
      const imgs = {};
      for (const key of ['photo', 'studio_photo']) imgs[key] = await loadImage(data[key]);
      if (!imgs.photo) warn('data.photo is missing or failed to load');
      await document.fonts.ready;

      const frame = buildFrame(stage);
      const timing = data.timing || {};
      const list = playlist.filter(p => !(p.optional && p.optional(data, imgs)));
      if (list.length < playlist.length) playlist.filter(p => !list.includes(p)).forEach(p => console.info(`[reel-kit] skipping ${p.name}: ${p.skipReason || 'no data'}`));

      const items = [];
      let cursor = 0;
      for (const p of list) {
        const def = SFW.screens[p.name];
        const layer = h('div', 'layer');
        const cardLayer = h('div', null, { position: 'absolute', left: '0', top: '0' });
        if (frame.vp) frame.vp.append(layer);
        else frame.cardRoot.append(cardLayer);
        const ctx = { data, imgs, opt, W: frame.W, H: frame.H, insets: frame.insets, frame: frame.kind, mount: layer, cardMount: cardLayer };
        const scr = def.build(ctx);
        const base = scr.duration;
        const dur = Number(timing[p.name]) > 0 ? Number(timing[p.name]) : base;
        items.push({ ...p, scr, layer, cardLayer, start: cursor, dur, k: dur / base });
        cursor += dur;
      }

      // chrome over every screen
      if (frame.vp) {
        frame.vp.append(statusBar(data.ui?.status_time || '9:41', data.ui?.battery ?? 0.82));
        frame.vp.append(h('div', 'homebar'));
      }
      const touch = h('div', 'touch');
      if (frame.vp) frame.vp.append(touch);

      if (opt.warn && warnings.length) stage.append(h('div', 'warn', null, warnings.join(' · ')));

      const TR = Number(timing.transition) > 0 ? Number(timing.transition) : 0.5;
      window.__duration = cursor;
      window.__meta = { frame: opt.frame, screens: items.map(i => ({ name: i.name, start: i.start, dur: i.dur })), warnings };

      window.seek = t => {
        t = clamp(t, 0, Math.max(0, cursor - 1e-6));
        let idx = items.findIndex(i => t >= i.start && t < i.start + i.dur);
        if (idx < 0) idx = items.length - 1;
        const cur = items[idx];
        const prev = items[idx - 1];
        const local = (t - cur.start) / cur.k;
        const inTr = prev && cur.transitionIn !== 'none' && t - cur.start < TR;
        const p = inTr ? (cur.transitionIn === 'fade' ? ease.inOutCubic : ease.ios)((t - cur.start) / TR) : 1;

        items.forEach((it, i) => {
          const visible = i === idx || (inTr && i === idx - 1);
          it.layer.style.display = visible ? '' : 'none';
          it.cardLayer.style.display = visible ? '' : 'none';
          it.layer.style.transform = '';
          it.layer.style.opacity = '';
          it.layer.style.filter = '';
          it.cardLayer.style.opacity = '';
        });
        if (inTr) {
          prev.scr.render(prev.dur / prev.k - 1e-4);
          if (cur.transitionIn === 'fade' || frame.kind === 'card') {
            cur.layer.style.opacity = String(p);
            cur.cardLayer.style.opacity = String(p);
            prev.cardLayer.style.opacity = String(1 - p);
          } else {
            // native-stack iOS push: new screen slides from the right, old one parallaxes left and dims
            cur.layer.style.transform = `translateX(${(1 - p) * frame.W}px)`;
            cur.layer.style.boxShadow = `-8px 0 24px rgba(0,0,0,${0.35 * (1 - p)})`;
            prev.layer.style.transform = `translateX(${-0.3 * frame.W * p}px)`;
            prev.layer.style.filter = `brightness(${1 - 0.25 * p})`;
          }
        } else cur.layer.style.boxShadow = '';
        cur.scr.render(local);

        // card framing: scale to canvas + entrance
        if (frame.kind === 'card') {
          for (const it of [cur, inTr ? prev : null]) {
            if (!it) continue;
            const box = it.scr.cardSize || { w: 353, h: 400 };
            const s = Math.min(960 / box.w, 1500 / box.h, 2.8);
            const enter = it === cur ? ease.outCubic(seg(t - it.start, 0, 0.45)) : 1;
            Object.assign(it.cardLayer.style, {
              width: `${box.w}px`,
              transform: `translate(${-box.w / 2}px, ${-box.h / 2}px) scale(${s}) translateY(${(1 - enter) * 30}px)`,
              transformOrigin: '50% 50%',
            });
            if (!inTr && it === cur) it.cardLayer.style.opacity = String(it === items[0] || prev ? enter : 1);
          }
        }

        // touch indicator
        touch.style.opacity = '0';
        if (opt.taps && frame.vp && cur.scr.taps && !inTr) {
          for (const tp of cur.scr.taps) {
            const d = local - tp.t;
            if (d < -0.22 || d > 0.32) continue;
            const a = d < 0 ? seg(d, -0.22, -0.08) : 1 - seg(d, 0.12, 0.32);
            const sc = d < 0 ? 1 : 0.86 + 0.14 * seg(d, 0.05, 0.25);
            Object.assign(touch.style, { left: `${tp.x}px`, top: `${tp.y}px`, opacity: String(a), transform: `scale(${sc})` });
          }
        }
      };

      window.seek(Number(P.get('t')) || 0);
      if (P.get('play') === '1') {
        const t0 = performance.now();
        const loop = () => {
          window.seek(((performance.now() - t0) / 1000) % cursor);
          requestAnimationFrame(loop);
        };
        requestAnimationFrame(loop);
      }
      return window.__meta;
    })().catch(err => {
      console.error(err);
      document.body.append(h('div', 'warn', null, String(err.message || err)));
      throw err;
    });
  };
})();
