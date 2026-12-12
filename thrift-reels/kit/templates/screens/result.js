/* app/item/[id].tsx with fresh=1 — the "Fresh price report" a scan lands on. */
(function () {
  const { h, T, icon, ui, C, ease, seg, money, symbolFor, getPlatform, PLATFORMS, STATUS_META, DEMAND_META, GRADE_WORDS, opt } = SFW;

  const T_COUNT = [0.35, 1.65]; // reel motion only: value count-up + track fill
  const T_SCROLL = [3.0, 4.4]; // user scrolls down to "Where to sell it"
  const T_TAP = 5.9; // taps "Write my listing"
  const DURATION = 6.5;

  const valueCard = (item, style) => {
    const cur = item.currency;
    const span = Math.max(1, item.topPrice - item.quickSale);
    const pct = v => Math.min(100, Math.max(0, ((v - item.quickSale) / span) * 100));
    const el = h('div', 'card', style);
    el.append(T('label', 'Resale value'));
    const big = T('numLg', '', C.lime, { marginTop: '8px' });
    el.append(big);
    el.append(T('small', `Typical sold range, used, ${GRADE_WORDS[item.grade].toLowerCase()}`));
    el.append(T('small', 'AI estimate from your photos, not a professional appraisal.', C.textFaint, { fontSize: '11px', marginTop: '2px' }));
    const track = h('div', null, { height: '8px', borderRadius: '4px', background: C.inkSunken, marginTop: '20px', position: 'relative' });
    const fill = h('div', null, { position: 'absolute', top: '0', bottom: '0', borderRadius: '4px', background: C.lime });
    track.append(fill);
    [item.quickSale, item.topPrice].forEach(v => track.append(h('div', null, { position: 'absolute', top: '-4px', width: '2px', height: '16px', marginLeft: '-1px', background: C.textMuted, borderRadius: '1px', left: `${pct(v)}%` })));
    el.append(track);
    const ladder = h('div', 'row', { justifyContent: 'space-between', marginTop: '14px' });
    const nQuick = T('num', '', null, { marginTop: '4px' });
    const nFair = T('num', '', C.lime, { marginTop: '4px' });
    const nTop = T('num', '', null, { marginTop: '4px' });
    ladder.append(
      h('div', 'col', null, [T('label', 'Quick sale', null, { fontSize: '10px' }), nQuick]),
      h('div', 'col', { alignItems: 'center' }, [T('label', 'Fair', null, { fontSize: '10px' }), nFair]),
      h('div', 'col', { alignItems: 'flex-end' }, [T('label', 'Top', null, { fontSize: '10px' }), nTop]),
    );
    el.append(ladder);
    const set = p => {
      // p: 0..1 count-up progress (1 = the app's static final state)
      const v = x => Math.round(x * p);
      big.textContent = `${money(v(item.fairLow), cur)}–${money(v(item.fairHigh), cur).replace(symbolFor(cur), '')}`;
      nQuick.textContent = money(v(item.quickSale), cur);
      nFair.textContent = money(Math.round(((item.fairLow + item.fairHigh) / 2) * p), cur);
      nTop.textContent = money(v(item.topPrice), cur);
      const lo = pct(item.fairLow), hi = pct(item.fairHigh), mid = (lo + hi) / 2;
      fill.style.left = `${mid - (mid - lo) * p}%`;
      fill.style.right = `${100 - (mid + (hi - mid) * p)}%`;
    };
    set(1);
    return { el, set };
  };

  const signals = item => {
    const demand = DEMAND_META[item.demand] || DEMAND_META.steady;
    return h('div', 'row', { gap: '10px', marginTop: '10px' }, [
      h('div', 'card', { flex: '1', padding: '14px' }, [icon('Flame', 18, demand.color), T('bodyMedium', demand.label, null, { marginTop: '8px' })]),
      h('div', 'card', { flex: '1', padding: '14px' }, [icon('Clock', 18, C.sky), T('bodyMedium', `~${item.daysToSell} days to sell`, null, { marginTop: '8px' })]),
    ]);
  };

  SFW.screens.result = {
    build(ctx) {
      const { W, H, insets, data } = ctx;
      const item = data.item;
      const cur = item.currency || data.currency || 'USD';
      item.currency = cur;
      const root = h('div', 'screen col');
      ctx.mount.append(root);
      root.append(ui.glow());
      root.append(ui.header({ kicker: 'Fresh price report', right: icon('Trash2', 19, C.textMuted), insetsTop: insets.top }));

      const scroll = h('div', 'scroll');
      const content = h('div', 'scroll-content', { paddingBottom: `${120 + insets.bottom}px` });
      scroll.append(content);
      root.append(scroll);

      // identity
      const status = STATUS_META[item.status] || STATUS_META.to_list;
      content.append(
        h('div', 'row', { gap: '16px', padding: '0 20px', marginTop: '6px', alignItems: 'center' }, [
          h('div', null, { width: `${W * 0.34}px`, aspectRatio: '0.85', borderRadius: '22px', flex: 'none', backgroundImage: `url("${item.imageUri}")`, backgroundSize: 'cover', backgroundPosition: 'center', backgroundColor: C.inkCard }),
          h('div', 'col', { flex: '1', gap: '6px', minWidth: '0' }, [
            ui.pill(status.label, status.color, status.glow),
            T('h2', item.name, null, { display: '-webkit-box', WebkitLineClamp: '3', WebkitBoxOrient: 'vertical', overflow: 'hidden' }),
            T('small', [item.brand, item.category].filter(Boolean).join(' · '), null, { display: '-webkit-box', WebkitLineClamp: '2', WebkitBoxOrient: 'vertical', overflow: 'hidden' }),
          ]),
        ]),
      );
      if (item.identifiers) content.append(T('small', item.identifiers, null, { padding: '0 20px', marginTop: '10px' }));

      const vc = valueCard(item, { margin: '16px 20px 0' });
      content.append(vc.el);
      content.append(h('div', null, { padding: '0 20px' }, signals(item)));

      content.append(
        h('div', 'card row', { margin: '16px 20px 0', gap: '14px', alignItems: 'center' }, [
          ui.grade(item.grade, 52),
          h('div', 'col', { flex: '1' }, [T('label', `Condition · ${GRADE_WORDS[item.grade]}`), T('body', item.gradeNotes, null, { marginTop: '4px' })]),
        ]),
      );

      // where to sell
      const whereLabel = T('label', 'Where to sell it', null, { padding: '0 20px', marginTop: '28px', marginBottom: '12px' });
      content.append(whereLabel);
      const plist = h('div', 'col', { padding: '0 20px', gap: '8px' });
      (item.platforms || []).forEach((pick, i) => {
        const pl = getPlatform(pick.platform);
        plist.append(
          h('div', 'card row', { alignItems: 'center', gap: '10px', padding: '14px' }, [
            T('num', String(i + 1), i === 0 ? C.lime : C.textFaint, { width: '22px', flex: 'none' }),
            h('div', 'col', { flex: '1', minWidth: '0' }, [T('title', pl.name), T('small', pick.reason || pl.bestFor, null, { marginTop: '2px' })]),
            h('div', 'row', { alignItems: 'center', gap: '6px', padding: '0 10px', height: '30px', borderRadius: '999px', background: C.limeGlow, flex: 'none' }, [icon('PenLine', 14, C.lime), T('label', 'Write', C.lime, { fontSize: '10px' })]),
          ]),
        );
      });
      content.append(plist);

      // profit calculator (seeded exactly like the app: sale = round(mid), platform = first pick)
      const calcPl = getPlatform(item.platforms?.[0]?.platform || 'ebay');
      const sale = Math.round((item.fairLow + item.fairHigh) / 2);
      const fees = sale > 0 ? sale * (calcPl.feePct / 100) + (calcPl.feeFixed || 0) : 0;
      const ship = item.shippingCost || 0;
      const net = sale - fees - ship;
      content.append(T('label', 'Profit calculator', null, { padding: '0 20px', marginTop: '28px', marginBottom: '12px' }));
      const chips = h('div', 'row', { gap: '8px', overflow: 'hidden' });
      PLATFORMS.forEach(p => chips.append(ui.chip(p.name, p.id === calcPl.id)));
      const field = (label, value) =>
        h('div', 'col', { flex: '1' }, [
          T('label', label, null, { fontSize: '10px' }),
          h('div', 'row', { alignItems: 'center', gap: '3px', marginTop: '6px', height: '46px', padding: '0 10px', borderRadius: '10px', background: C.inkSunken, border: `1px solid ${C.line}` }, [
            T('num', symbolFor(cur), C.textMuted, { fontSize: '15px' }),
            T('num', value || '0', value ? C.text : C.textFaint, { fontSize: '16px' }),
          ]),
        ]);
      const line = (l, r, rc) => h('div', 'row between', null, [T('small', l), T('num', r, rc || C.textMuted, { fontSize: '14px' })]);
      content.append(
        h('div', 'card', { margin: '0 20px' }, [
          chips,
          h('div', 'row', { gap: '10px', marginTop: '16px' }, [field('Sell for', String(sale)), field('You paid', ''), field('Shipping', item.shippingCost != null ? String(item.shippingCost) : '')]),
          h('div', 'col', { marginTop: '16px', paddingTop: '12px', borderTop: `0.5px solid ${C.lineStrong}`, gap: '8px' }, [
            line(`${calcPl.name} fees (${calcPl.feePct}%${calcPl.feeFixed ? ` + ${money(calcPl.feeFixed, cur, { cents: true })}` : ''})`, money(-fees, cur, { cents: true })),
            line('Margin', `${(sale > 0 ? (net / sale) * 100 : 0).toFixed(0)}%`),
            h('div', 'row between', { marginTop: '6px' }, [T('title', 'You keep'), T('num', money(net, cur, { cents: true }), net >= 0 ? C.lime : C.coral, { fontSize: '24px', lineHeight: '30px' })]),
          ]),
          T('small', 'Typical seller fees — always confirm current rates on the platform.', C.textFaint, { marginTop: '10px', fontSize: '11px' }),
        ]),
      );

      if (item.pricingTips?.length) {
        content.append(T('label', 'Get a higher price', null, { padding: '0 20px', marginTop: '28px', marginBottom: '12px' }));
        content.append(h('div', 'card col', { margin: '0 20px', gap: '12px' }, item.pricingTips.map(tip => h('div', 'row', { gap: '12px' }, [icon('TrendingUp', 16, C.lime, 2, { marginTop: '3px' }), T('body', tip, null, { flex: '1' })]))));
      }
      if (item.keywords?.length) {
        content.append(h('div', 'row between', { padding: '0 20px', marginTop: '28px', marginBottom: '12px' }, [T('label', 'Buyer search terms'), h('div', 'row', { gap: '6px', alignItems: 'center' }, [icon('Copy', 13, C.lime), T('label', 'Copy', C.lime)])]));
        content.append(h('div', 'row', { flexWrap: 'wrap', gap: '8px', padding: '0 20px' }, item.keywords.map(k => h('div', 'tagchip', null, T('small', k)))));
      }

      // footer
      const hasDraft = false; // fresh scan: no listing drafts yet
      const btn = ui.button(hasDraft ? 'Open Listing Studio' : 'Write my listing', 'primary', 'PenLine');
      const footer = h('div', 'footer', { paddingBottom: `${insets.bottom + 12}px` }, btn);
      root.append(footer);

      // scroll target: bring "Where to sell it" up to ~35% of the scroll viewport
      const viewH = scroll.offsetHeight || H - insets.top - 58;
      const maxScroll = Math.max(0, content.offsetHeight - viewH);
      const target = Math.min(maxScroll, Math.max(0, whereLabel.offsetTop - viewH * 0.32));
      const btnPos = { x: W / 2, y: H - insets.bottom - 12 - 28 };

      // card
      const cvc = valueCard(item);
      const card = h('div', 'col', { width: '353px' }, [cvc.el, signals(item)]);
      ctx.cardMount.append(card);

      return {
        duration: DURATION,
        get cardSize() {
          return { w: 353, h: card.offsetHeight || 330 };
        },
        taps: [{ t: T_TAP, ...btnPos }],
        render(t) {
          const p = opt.motion === 'app' ? 1 : ease.outCubic(seg(t, T_COUNT[0], T_COUNT[1]));
          vc.set(p);
          cvc.set(p);
          const y = target * ease.scroll(seg(t, T_SCROLL[0], T_SCROLL[1]));
          content.style.transform = `translateY(${-y}px)`;
          btn.style.transform = t >= T_TAP && t < T_TAP + 0.14 ? 'scale(0.98)' : '';
        },
      };
    },
  };
})();
