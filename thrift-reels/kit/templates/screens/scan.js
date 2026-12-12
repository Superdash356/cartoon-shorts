/* app/scan.tsx — "Price it" mode: live viewfinder -> shutter -> angle tray -> "Price it" -> analyzing state. */
(function () {
  const { h, T, icon, ui, C, ease, seg, clamp } = SFW;

  // app/scan.tsx STEPS.price, verbatim
  const STEPS = ['Identifying item', 'Reading brand & model', 'Grading condition', 'Checking sold prices', 'Picking best platforms'];
  const MODES = [
    { id: 'price', label: 'Price it', hint: 'One item · resale value' },
    { id: 'sweep', label: 'Room sweep', hint: 'Whole shelf · hidden cash' },
    { id: 'source', label: 'Buy or pass', hint: 'In-store · flip profit' },
  ];

  // Beats (seconds, default timeline). The app's own clocks: step every 1500 ms, scan line 1400 ms each way.
  const T_SHUTTER = 1.3;
  const T_PRICE = 2.4;
  const T_BUSY = 2.55;
  const STEP_MS = 1.5;
  const DURATION = T_BUSY + STEP_MS * (STEPS.length - 1) + 1.05;

  const pos = (el, root) => {
    let x = 0, y = 0, e = el;
    while (e && e !== root) {
      x += e.offsetLeft;
      y += e.offsetTop;
      e = e.offsetParent;
    }
    return { x: x + el.offsetWidth / 2, y: y + el.offsetHeight / 2 };
  };

  const scanLineY = (t, frameH) => {
    const u = ((t - T_BUSY) % 2.8 + 2.8) % 2.8;
    const v = u < 1.4 ? ease.inOutQuad(u / 1.4) : 1 - ease.inOutQuad((u - 1.4) / 1.4);
    return 8 + (frameH - 16) * v;
  };

  SFW.screens.scan = {
    build(ctx) {
      const { W, H, insets, data } = ctx;
      const photo = data.photo;
      const root = h('div', 'screen', { background: '#000' });
      ctx.mount.append(root);

      // camera feed (live) and the captured preview (busy)
      const live = h('div', 'layer', { backgroundImage: `url("${photo}")`, backgroundSize: 'cover', backgroundPosition: 'center' });
      const shot = h('div', 'layer', { backgroundImage: `url("${photo}")`, backgroundSize: 'cover', backgroundPosition: 'center', display: 'none' });
      const dim = h('div', 'layer');
      root.append(live, shot, dim);

      // top bar
      const top = h('div', 'row between', { position: 'absolute', left: '0', right: '0', top: '0', padding: `${insets.top + 8}px 16px 0`, zIndex: '5' });
      const glass = (name, size) => h('div', null, { width: '42px', height: '42px', borderRadius: '21px', background: 'rgba(10,11,10,0.55)', display: 'flex', alignItems: 'center', justifyContent: 'center' }, icon(name, size, C.text));
      top.append(
        glass('X', 20),
        h('div', null, { padding: '0 12px', height: '30px', borderRadius: '999px', background: 'rgba(10,11,10,0.55)', display: 'flex', alignItems: 'center' }, T('label', MODES[0].hint, C.text, { fontSize: '10px' })),
        glass('ZapOff', 18),
      );
      root.append(top);

      // frame
      const fw = W * 0.74;
      const wrap = h('div', null, { position: 'absolute', left: '0', right: '0', top: '-90px', bottom: '0', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' });
      const box = h('div', null, { width: `${fw}px`, height: `${fw}px`, position: 'relative', flex: 'none' });
      const corner = c => {
        const s = { position: 'absolute', width: '34px', height: '34px', borderColor: C.lime, borderStyle: 'solid', borderWidth: '0' };
        if (c.includes('t')) Object.assign(s, { top: '0', borderTopWidth: '3px' });
        else Object.assign(s, { bottom: '0', borderBottomWidth: '3px' });
        if (c.includes('l')) Object.assign(s, { left: '0', borderLeftWidth: '3px' });
        else Object.assign(s, { right: '0', borderRightWidth: '3px' });
        s[{ tl: 'borderTopLeftRadius', tr: 'borderTopRightRadius', bl: 'borderBottomLeftRadius', br: 'borderBottomRightRadius' }[c]] = '18px';
        return h('div', null, s);
      };
      ['tl', 'tr', 'bl', 'br'].forEach(c => box.append(corner(c)));
      const line = h('div', null, { position: 'absolute', left: '10px', right: '10px', top: '0', height: '2px', background: C.lime, boxShadow: `0 0 12px rgba(212,255,58,0.9)`, display: 'none' });
      box.append(line);
      const guide = T('small', 'Fill the frame with one item', C.text, { marginTop: '18px', background: 'rgba(10,11,10,0.55)', padding: '7px 14px', borderRadius: '999px', whiteSpace: 'nowrap' });
      const stepCount = T('label', '01 / 05', C.lime);
      const stepText = T('title', `${STEPS[0]}…`, null, { marginTop: '4px', whiteSpace: 'nowrap' });
      const stepBox = h('div', 'col', { marginTop: '22px', alignItems: 'center', background: 'rgba(10,11,10,0.75)', padding: '12px 22px', borderRadius: '22px', display: 'none' }, [stepCount, stepText]);
      wrap.append(box, guide, stepBox);
      root.append(wrap);

      // bottom controls
      const bottom = h('div', null, { position: 'absolute', left: '0', right: '0', bottom: '0' });
      const thumb = h('div', null, { width: '46px', height: '46px', borderRadius: '12px', border: `1.5px solid ${C.lime}`, backgroundImage: `url("${photo}")`, backgroundSize: 'cover', backgroundPosition: 'center' });
      const add = h('div', null, { width: '46px', height: '46px', borderRadius: '12px', border: `1.5px dashed ${C.lineStrong}`, display: 'flex', alignItems: 'center', justifyContent: 'center' }, icon('Plus', 16, C.textMuted));
      const priceNow = h('div', 'row', { alignItems: 'center', gap: '6px', height: '46px', padding: '0 18px', borderRadius: '999px', background: C.lime, marginLeft: '6px' }, [
        T('title', 'Price it', C.onLime, { fontSize: '15px' }),
        icon('ArrowRight', 16, C.onLime, 2.5),
      ]);
      const tray = h('div', 'row', { alignItems: 'center', gap: '8px', justifyContent: 'center', marginBottom: '64px', visibility: 'hidden' }, [thumb, add, priceNow]);
      const shutterInner = h('div', null, { width: '64px', height: '64px', borderRadius: '32px', background: C.lime });
      const shutter = h('div', null, { width: '82px', height: '82px', borderRadius: '41px', border: `4px solid ${C.text}`, display: 'flex', alignItems: 'center', justifyContent: 'center' }, shutterInner);
      const controls = h('div', 'row between', { padding: `0 34px ${insets.bottom + 14}px` }, [
        h('div', null, { width: '52px', height: '52px', borderRadius: '26px', background: 'rgba(10,11,10,0.55)', display: 'flex', alignItems: 'center', justifyContent: 'center' }, icon('Images', 22, C.text)),
        shutter,
        h('div', null, { width: '52px' }),
      ]);
      const modeBar = h('div', 'row', { position: 'absolute', left: '50%', transform: 'translateX(-50%)', bottom: `${insets.bottom + 108}px`, padding: '4px', borderRadius: '999px', background: 'rgba(10,11,10,0.7)', gap: '2px' });
      MODES.forEach((m, i) =>
        modeBar.append(h('div', null, { padding: '0 14px', height: '34px', borderRadius: '999px', display: 'flex', alignItems: 'center', background: i === 0 ? C.lime : 'transparent' }, T('small', m.label, i === 0 ? C.onLime : C.text, { fontWeight: '600', whiteSpace: 'nowrap' }))),
      );
      bottom.append(tray, controls, modeBar);
      root.append(bottom);

      const shutterPos = pos(shutter, root);
      const pricePos = pos(priceNow, root);

      // ---------- card (frame=card): the viewfinder square + status box
      const CW = 330;
      const card = h('div', 'col', { width: `${CW}px`, height: `${CW + 86}px`, alignItems: 'center' });
      const cBox = h('div', null, { width: `${CW}px`, height: `${CW}px`, borderRadius: '30px', overflow: 'hidden', position: 'relative', background: '#000', border: `1px solid ${C.lineStrong}` });
      const cPhoto = h('div', 'layer', { backgroundImage: `url("${photo}")`, backgroundSize: 'cover', backgroundPosition: 'center' });
      const cDim = h('div', 'layer');
      const cFrame = h('div', null, { position: 'absolute', left: '22px', top: '22px', right: '22px', bottom: '22px' });
      ['tl', 'tr', 'bl', 'br'].forEach(c => cFrame.append(corner(c)));
      const cLine = h('div', null, { position: 'absolute', left: '10px', right: '10px', top: '0', height: '2px', background: C.lime, boxShadow: `0 0 12px rgba(212,255,58,0.9)` });
      cFrame.append(cLine);
      cBox.append(cPhoto, cDim, cFrame);
      const cCount = T('label', '01 / 05', C.lime);
      const cText = T('title', '', null, { marginTop: '4px', whiteSpace: 'nowrap' });
      const cStep = h('div', 'col', { marginTop: '14px', alignItems: 'center', background: 'rgba(10,11,10,0.92)', padding: '12px 22px', borderRadius: '22px', border: `1px solid ${C.line}` }, [cCount, cText]);
      card.append(cBox, cStep);
      ctx.cardMount.append(card);

      return {
        duration: DURATION,
        cardSize: { w: CW, h: CW + 86 },
        taps: [
          { t: T_SHUTTER, ...shutterPos },
          { t: T_PRICE, ...pricePos },
        ],
        render(t) {
          const busy = t >= T_BUSY;
          const shots = t >= T_SHUTTER + 0.08 ? 1 : 0;
          // live camera: subtle handheld drift (a still photo would read as frozen)
          const dx = Math.sin(t * 1.3) * 3, dy = Math.cos(t * 0.9) * 4, sc = 1.05 + Math.sin(t * 0.7) * 0.006;
          live.style.transform = `translate(${dx}px, ${dy}px) scale(${sc})`;
          live.style.display = busy ? 'none' : '';
          shot.style.display = busy ? '' : 'none';
          dim.style.background = busy ? 'rgba(6,7,6,0.6)' : 'rgba(6,7,6,0.18)';

          line.style.display = busy ? '' : 'none';
          if (busy) line.style.transform = `translateY(${scanLineY(t, fw)}px)`;
          guide.style.display = busy ? 'none' : '';
          stepBox.style.display = busy ? 'flex' : 'none';
          const step = busy ? clamp(Math.floor((t - T_BUSY) / STEP_MS), 0, STEPS.length - 1) : 0;
          stepCount.textContent = `${String(step + 1).padStart(2, '0')} / ${String(STEPS.length).padStart(2, '0')}`;
          stepText.textContent = `${STEPS[step]}…`;
          guide.textContent = shots ? 'Angle 2 of 3: try labels, back or flaws' : 'Fill the frame with one item';

          bottom.style.display = busy ? 'none' : '';
          tray.style.visibility = shots ? 'visible' : 'hidden';
          const pressS = t >= T_SHUTTER && t < T_SHUTTER + 0.14;
          shutter.style.transform = pressS ? 'scale(0.94)' : '';
          const pressP = t >= T_PRICE && t < T_PRICE + 0.14;
          priceNow.style.opacity = pressP ? '0.85' : '1';

          // card
          cPhoto.style.transform = busy ? '' : `translate(${dx}px, ${dy}px) scale(${sc})`;
          cDim.style.background = busy ? 'rgba(6,7,6,0.6)' : 'rgba(6,7,6,0.18)';
          cLine.style.display = busy ? '' : 'none';
          if (busy) cLine.style.transform = `translateY(${scanLineY(t, CW - 44)}px)`;
          cStep.style.opacity = busy ? '1' : '0';
          cCount.textContent = stepCount.textContent;
          cText.textContent = stepText.textContent;
        },
      };
    },
  };
})();
