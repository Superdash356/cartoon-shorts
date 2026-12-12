/* app/listing/[id].tsx — Listing Studio.
 *   mode "listing": empty state -> "Write it for me" -> generating card -> draft (title, price, description, specifics)
 *   mode "listed":  draft scrolled to the bottom -> "Mark listed" -> button flips to "Listed ✓" + the app's native Alert
 */
(function () {
  const { h, T, icon, ui, C, ease, seg, clamp, money, getPlatform, PLATFORMS, opt } = SFW;

  const TONES = [
    { id: 'crisp', label: 'Crisp' },
    { id: 'friendly', label: 'Friendly' },
    { id: 'detailed', label: 'Detailed' },
  ];

  // listing beats
  const T_WRITE = 1.1;
  const T_BUSY = 1.25;
  const T_DRAFT = 2.9;
  const TYPE_CPS = 34; // reel motion: title characters per second
  const T_PRICE = 3.15, T_DESC = 3.45, T_SPEC = 3.8;
  const T_SCROLL = [5.2, 6.6];
  const T_ROWS = 5.85;
  const LISTING_DURATION = 8.4;
  // listed beats
  const L_SCROLL = [0.2, 1.3];
  const L_MARK = 1.7;
  const L_ALERT = 1.86;
  const LISTED_DURATION = 4.2;

  const copyBtn = () => h('div', 'row', { alignItems: 'center', gap: '5px' }, [icon('Copy', 14, C.lime), T('label', 'Copy', C.lime, { fontSize: '10px' })]);
  const sectionRow = (label, withCopy = true) => h('div', 'row between', { padding: '0 20px', marginTop: '24px', marginBottom: '10px' }, [label, withCopy ? copyBtn() : null].filter(Boolean));
  const reveal = (el, p, dy = 10) => {
    el.style.opacity = String(p);
    el.style.transform = p < 1 ? `translateY(${(1 - p) * dy}px)` : '';
  };

  const make = mode => ({
    build(ctx) {
      const { W, H, insets, data } = ctx;
      const item = data.item;
      const cur = item.currency || data.currency || 'USD';
      const draft = data.listing;
      if (!draft) SFW.warn('data.listing is missing: run get_real_result without --no-listing');
      const platform = getPlatform(draft?.platform || data.platform?.id || item.platforms?.[0]?.platform);
      const title = draft?.title || '';
      const reel = opt.motion !== 'app';

      const root = h('div', 'screen col');
      ctx.mount.append(root);
      root.append(ui.glow());
      root.append(ui.header({ kicker: 'Listing Studio', title: item.name, insetsTop: insets.top }));
      const scroll = h('div', 'scroll');
      const content = h('div', 'scroll-content', { paddingBottom: `${140 + insets.bottom}px` });
      scroll.append(content);
      root.append(scroll);

      content.append(T('label', 'Marketplace', null, { padding: '0 20px', marginTop: '24px', marginBottom: '10px' }));
      const chips = h('div', 'row', { gap: '8px', padding: '0 20px', overflow: 'hidden' });
      let activeChipLabel;
      PLATFORMS.forEach(p => {
        const c = ui.chip(p.name, p.id === platform.id);
        if (p.id === platform.id) activeChipLabel = c.firstChild;
        chips.append(c);
      });
      content.append(chips);
      content.append(T('small', `Best for: ${platform.bestFor}`, null, { padding: '0 20px', marginTop: '10px' }));
      content.append(T('label', 'Voice', null, { padding: '0 20px', marginTop: '24px', marginBottom: '10px' }));
      const tone = data.source?.tone || 'crisp';
      content.append(h('div', 'row', { gap: '8px', padding: '0 20px' }, TONES.map(t => ui.chip(t.label, t.id === tone, C.sky))));

      // empty state
      const writeBtn = ui.button('Write it for me');
      writeBtn.style.alignSelf = 'stretch';
      writeBtn.style.marginTop = '18px';
      const empty = h('div', 'card col', { margin: '24px 20px 0', alignItems: 'center', padding: '32px 18px' }, [
        icon('Sparkles', 28, C.lime),
        T('h2', `No ${platform.name} listing yet`, null, { marginTop: '12px', textAlign: 'center' }),
        T('small', `We’ll write a title, description, tags and item specifics tuned for ${platform.name}.`, null, { marginTop: '6px', textAlign: 'center' }),
        writeBtn,
      ]);
      // generating state
      const spin = ui.spinner(C.lime);
      const busy = h('div', 'card col', { margin: '24px 20px 0', alignItems: 'center', padding: '32px 18px' }, [
        spin,
        T('title', `Writing your ${platform.name} listing…`, null, { marginTop: '14px' }),
        T('small', 'Matching title limits, buyer keywords and item specifics.', null, { marginTop: '4px', textAlign: 'center' }),
      ]);
      content.append(empty, busy);

      // draft
      const d = h('div', 'col');
      const titleLabel = T('label', '');
      const titleText = T('title', '', null, { minHeight: '22px' });
      const titleSec = sectionRow(titleLabel);
      const titleCard = h('div', 'card', { margin: '0 20px', padding: '14px' }, titleText);
      const priceCard = h('div', 'card row between', { margin: '10px 20px 0', padding: '14px' }, [T('label', 'Suggested list price'), T('num', money(draft?.price ?? 0, cur), C.lime, { fontSize: '20px', lineHeight: '26px' })]);
      const descSec = sectionRow(T('label', 'Description'));
      const descCard = h('div', 'card', { margin: '0 20px', padding: '14px' }, T('body', draft?.description || ''));
      const specSec = sectionRow(T('label', 'Item specifics'));
      const specRows = (draft?.specifics || []).map((s, i) =>
        h('div', 'row', { alignItems: 'center', padding: '10px 0', gap: '10px', borderTop: i > 0 ? `0.5px solid ${C.line}` : 'none' }, [
          T('small', s.label, null, { flex: '1' }),
          T('bodyMedium', s.value, null, { flex: '1.4', textAlign: 'right' }),
        ]),
      );
      const specCard = h('div', 'card', { margin: '0 20px', padding: '6px 14px' }, specRows);
      d.append(titleSec, titleCard, priceCard, descSec, descCard);
      if (specRows.length) d.append(specSec, specCard);
      const tagSec = sectionRow(T('label', 'Tags'));
      if (draft?.tags?.length) d.append(tagSec, h('div', 'row', { flexWrap: 'wrap', gap: '8px', padding: '0 20px' }, draft.tags.map(t => h('div', 'tagchip', null, T('small', t)))));
      if (draft?.photoTips?.length) {
        d.append(T('label', 'Shot list', null, { padding: '0 20px', marginTop: '24px', marginBottom: '10px' }));
        d.append(h('div', 'card col', { margin: '0 20px', padding: '14px', gap: '12px' }, draft.photoTips.map(tip => h('div', 'row', { gap: '12px', alignItems: 'center' }, [icon('Camera', 16, C.amber), T('body', tip, null, { flex: '1' })]))));
      }
      const rewrite = ui.button('Rewrite', 'secondary', 'RefreshCw', 'md');
      const mark = ui.button('Mark listed', 'secondary', 'Send', 'md');
      rewrite.style.flex = mark.style.flex = '1';
      d.append(h('div', 'row', { gap: '10px', padding: '0 20px', marginTop: '20px' }, [rewrite, mark]));
      content.append(d);

      const copyAll = ui.button('Copy full listing', 'primary', 'Copy');
      const footer = h('div', 'footer', { paddingBottom: `${insets.bottom + 12}px` }, copyAll);
      root.append(footer);

      const alert = ui.alert('Marked as listed', `Tracking ${item.name} on ${platform.name}. Mark it sold from the ledger when it goes.`);
      root.append(alert.dim, alert.el);

      // ---- measurements (draft visible)
      empty.style.display = busy.style.display = 'none';
      titleText.textContent = title;
      const viewH = scroll.offsetHeight || H - insets.top - 94;
      const maxScroll = Math.max(0, content.offsetHeight - viewH);
      const specTarget = clamp((specRows.length ? specSec : descSec).offsetTop - viewH * 0.18, 0, maxScroll);
      const writePos = (() => {
        empty.style.display = '';
        d.style.display = 'none';
        let x = 0, y = 0, e = writeBtn;
        while (e && e !== root) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; }
        d.style.display = '';
        return { x: x + writeBtn.offsetWidth / 2, y: y + writeBtn.offsetHeight / 2 };
      })();
      const headerH = scroll.offsetTop || insets.top + 58;
      const markPos = { x: W / 2 + (W - 40 - 10) / 4 + 5, y: headerH + mark.parentNode.offsetTop + 23 - maxScroll };

      // ---- card
      const cTitleLabel = T('label', '');
      const cTitle = T('title', '', null, { minHeight: '22px' });
      const cAlert = ui.alert('Marked as listed', `Tracking ${item.name} on ${platform.name}. Mark it sold from the ledger when it goes.`);
      Object.assign(cAlert.el.style, { position: 'relative', left: '0', top: '0', marginLeft: '0' });
      const cardW = mode === 'listed' ? 270 : 353;
      const card = mode === 'listed'
        ? h('div', null, { width: '270px' }, cAlert.el)
        : h('div', 'col', { width: '353px', gap: '0' }, [
            h('div', 'row between', { marginBottom: '10px' }, [cTitleLabel, copyBtn()]),
            h('div', 'card', { padding: '14px' }, cTitle),
            h('div', 'card row between', { marginTop: '10px', padding: '14px' }, [T('label', 'Suggested list price'), T('num', money(draft?.price ?? 0, cur), C.lime, { fontSize: '20px', lineHeight: '26px' })]),
            ...(specRows.length
              ? [h('div', 'row between', { marginTop: '18px', marginBottom: '10px' }, [T('label', 'Item specifics'), copyBtn()]), h('div', 'card', { padding: '6px 14px' }, (draft?.specifics || []).map((s, i) => h('div', 'row', { alignItems: 'center', padding: '10px 0', gap: '10px', borderTop: i > 0 ? `0.5px solid ${C.line}` : 'none' }, [T('small', s.label, null, { flex: '1' }), T('bodyMedium', s.value, null, { flex: '1.4', textAlign: 'right' })])))]
              : []),
          ]);
      ctx.cardMount.append(card);
      const cardRows = mode === 'listed' ? [] : [...card.lastChild.children];

      const typed = t => (reel ? Math.round(clamp((t - T_DRAFT) * TYPE_CPS, 0, title.length)) : title.length);

      return {
        duration: mode === 'listed' ? LISTED_DURATION : LISTING_DURATION,
        get cardSize() {
          return { w: cardW, h: card.offsetHeight || 380 };
        },
        taps: mode === 'listed' ? [{ t: L_MARK, ...markPos }] : [{ t: T_WRITE, ...writePos }],
        render(t) {
          let phase, y, n, listed = false, alertP = 0;
          if (mode === 'listing') {
            phase = t < T_BUSY ? 'empty' : t < T_DRAFT ? 'busy' : 'draft';
            y = specTarget * ease.scroll(seg(t, T_SCROLL[0], T_SCROLL[1]));
            n = typed(t);
          } else {
            phase = 'draft';
            y = specTarget + (maxScroll - specTarget) * ease.scroll(seg(t, L_SCROLL[0], L_SCROLL[1]));
            n = title.length;
            listed = t >= L_ALERT;
            alertP = ease.outCubic(seg(t, L_ALERT, L_ALERT + 0.3));
          }
          empty.style.display = phase === 'empty' ? 'flex' : 'none';
          busy.style.display = phase === 'busy' ? 'flex' : 'none';
          d.style.display = phase === 'draft' ? 'flex' : 'none';
          footer.style.display = phase === 'draft' ? '' : 'none';
          spin.setTime(t - T_BUSY);
          writeBtn.style.transform = t >= T_WRITE && t < T_WRITE + 0.14 ? 'scale(0.98)' : '';
          // once a draft exists the app suffixes the active chip with ✓
          activeChipLabel.textContent = phase === 'draft' ? `${platform.name} ✓` : platform.name;

          titleText.textContent = title.slice(0, n);
          titleLabel.textContent = `Title · ${n}/${platform.titleLimit}`;
          const r = s => (reel && mode === 'listing' ? ease.outCubic(seg(t, s, s + 0.45)) : 1);
          reveal(priceCard, r(T_PRICE));
          reveal(descSec, r(T_DESC));
          reveal(descCard, r(T_DESC));
          descCard.style.clipPath = reel && mode === 'listing' ? `inset(0 0 ${(1 - ease.inOutCubic(seg(t, T_DESC, T_DESC + 1.1))) * 100}% 0)` : '';
          reveal(specSec, r(T_SPEC));
          reveal(specCard, r(T_SPEC));
          specRows.forEach((row, i) => reveal(row, r(T_ROWS + 0.14 * i), 6));
          content.style.transform = `translateY(${-y}px)`;

          mark._label.textContent = listed ? 'Listed ✓' : 'Mark listed';
          mark.style.transform = mode === 'listed' && t >= L_MARK && t < L_MARK + 0.14 ? 'scale(0.98)' : '';
          alert.dim.style.opacity = String(alertP);
          alert.el.style.opacity = String(alertP);
          alert.el.style.transform = `translateY(-50%) scale(${1.15 - 0.15 * alertP})`;

          // card
          cTitle.textContent = title.slice(0, n);
          cTitleLabel.textContent = `Title · ${n}/${platform.titleLimit}`;
          cardRows.forEach((row, i) => reveal(row, r(T_DRAFT + 1.2 + 0.14 * i), 6));
          if (mode === 'listed') {
            cAlert.el.style.opacity = String(ease.outCubic(seg(t, 0.2, 0.5)));
            cAlert.el.style.transform = `scale(${1.15 - 0.15 * ease.outCubic(seg(t, 0.2, 0.5))})`;
          }
        },
      };
    },
  });

  SFW.screens.listing = make('listing');
  SFW.screens.listed = make('listed');
})();
