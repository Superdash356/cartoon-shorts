/* NOT AN APP SCREEN. ScanForWorth has no studio-photo / background-removal feature (see APP_UI_SPEC.md §0).
 * This before/after view is built from the app's design system so it can be used if/when the feature ships.
 * Copy is overridable via data.studio_copy = { kicker, button, before, after }.
 */
(function () {
  const { h, T, icon, ui, C, ease, seg } = SFW;
  const T_WIPE = [0.6, 2.3];
  const T_BACK = [2.8, 3.5];
  const DURATION = 4.5;

  const panel = (before, after, w, hgt) => {
    const el = h('div', null, { width: `${w}px`, height: `${hgt}px`, borderRadius: '22px', overflow: 'hidden', position: 'relative', border: `1px solid ${C.line}`, background: C.inkCard, flex: 'none' });
    const a = h('div', 'layer', after ? { backgroundImage: `url("${after}")`, backgroundSize: 'cover', backgroundPosition: 'center' } : { background: C.inkSunken });
    const b = h('div', 'layer', { backgroundImage: `url("${before}")`, backgroundSize: 'cover', backgroundPosition: 'center' });
    const lineEl = h('div', null, { position: 'absolute', top: '0', bottom: '0', width: '2px', marginLeft: '-1px', background: C.lime, boxShadow: '0 0 12px rgba(212,255,58,0.6)' });
    const knob = h('div', 'row', { position: 'absolute', top: '50%', width: '40px', height: '40px', margin: '-20px 0 0 -20px', borderRadius: '20px', background: C.lime, alignItems: 'center', justifyContent: 'center' }, [
      icon('ChevronLeft', 16, C.onLime, 2.6, { marginRight: '-3px' }),
      icon('ChevronLeft', 16, C.onLime, 2.6, { transform: 'scaleX(-1)', marginLeft: '-3px' }),
    ]);
    const lblB = h('div', null, { position: 'absolute', left: '12px', top: '12px' }, ui.pill('Original', C.text, 'rgba(10,11,10,0.6)'));
    const lblA = h('div', null, { position: 'absolute', right: '12px', top: '12px' }, ui.pill('Studio', C.lime, 'rgba(10,11,10,0.6)'));
    el.append(a, b, lineEl, knob, lblB, lblA);
    return {
      el,
      set(p) {
        // p = 0: all original, 1: all studio. Divider sweeps right -> left.
        const x = (1 - p) * 100;
        b.style.clipPath = `inset(0 ${100 - x}% 0 0)`;
        lineEl.style.left = knob.style.left = `${x}%`;
        lineEl.style.opacity = knob.style.opacity = p <= 0 || p >= 1 ? '0' : '1';
        lblB.style.opacity = String(Math.min(1, x / 30));
        lblA.style.opacity = String(Math.min(1, (100 - x) / 30));
      },
    };
  };

  SFW.screens.studio = {
    build(ctx) {
      const { W, H, insets, data } = ctx;
      const copy = { kicker: 'Studio photo', button: 'Save photo', ...(data.studio_copy || {}) };
      if (!data.studio_photo) SFW.warn('studio.html: data.studio_photo is missing (the app has no studio pipeline; supply one with --studio-photo)');
      const root = h('div', 'screen col');
      ctx.mount.append(root);
      root.append(ui.glow());
      root.append(ui.header({ kicker: copy.kicker, title: data.item?.name, insetsTop: insets.top }));
      const avail = H - (insets.top + 58) - (insets.bottom + 12 + 56 + 12) - 40;
      const pw = W - 40;
      const ph = Math.min(avail, pw / 0.8);
      const p = panel(data.photo, data.studio_photo, pw, ph);
      root.append(h('div', null, { padding: '6px 20px 0' }, p.el));
      const btn = ui.button(copy.button, 'primary', 'Sparkles');
      root.append(h('div', 'footer', { paddingBottom: `${insets.bottom + 12}px` }, btn));

      const cp = panel(data.photo, data.studio_photo, 330, 412);
      ctx.cardMount.append(cp.el);
      return {
        duration: DURATION,
        cardSize: { w: 330, h: 412 },
        taps: [],
        render(t) {
          const v = ease.inOutCubic(seg(t, T_WIPE[0], T_WIPE[1])) - 0.5 * ease.inOutCubic(seg(t, T_BACK[0], T_BACK[1]));
          p.set(v);
          cp.set(v);
        },
      };
    },
  };
})();
