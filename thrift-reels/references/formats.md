# Formats, hooks and retention (v3, from real Instagram retention data)

## What the data said (first AI vase reel, 22s, Instagram "How long people watched")
| time | still watching | what was on screen | lesson |
|---|---|---|---|
| 0–1s | ~97% | slow AI hand reach, 0.6s of silence before Mia spoke | fine, but no motion or sound in frame 1 |
| 1–2s | ~75% | hook text, voice only just starting | **the hook didn't land.** Lost a quarter in one second |
| 2–5s | ~51% | footage switched to a tilted branded phone screen ("Okay, I'm scanning it") | **context switch to app UI = feels like an ad** |
| 5–12s | ~18% | price shown early (~6s), then studio/listing feature tour | **payoff given away early**, then nothing new to wait for |
| 12–22s | ~10% | listing screens, CTA | weak ending, no loop |

## Rules that follow (hard rules)
1. **Frame 0 = motion + the hook.** Start mid-action (hand already grabbing, item already turning) or on the
   most striking shot. Hook text on screen from frame 0, ≤7 words. Mia's voice starts at 0.0s
   (compose trims leading silence automatically).
2. **Never leave the footage.** No full-screen app screens, no phone mockups, no app theme colours,
   no App Store banner before the payoff. The "scan" is a **lens overlay** on the real footage:
   the phone **takes a photo first** (white shutter flash + camera click at `snap_at`), the frame freezes into a
   rounded photo card on a blurred, dimmed copy of itself, and only then do the thin white corner brackets, the
   sweeping scan line and the "Looking up…" pill run **on that still photo**, then a plain white iOS-style
   bottom sheet with the estimate. Never scan the live, moving video. It reads as a phone feature, not an ad. (spec: clip segment `"lens": {...}`)
   **Funnel:** the App Store GET banner (real icon) slides in only on the payoff lens, at the big reveal
   (`"banner": true` on that one lens; it appears at reveal_at). The red link-in-bio box follows in the last 3s.
   Never show the banner in the hook or on early items: it makes the reel read as a promo.
   **Sound:** a cha-ching plays automatically on every price reveal (soft on countdown items, loud on
   the big reveal; `"sfx_db"` per lens, `"auto_sfx": false` in the spec turns it off).
3. **Hide the answer until the last 25–30%.** Sheets show `$???` (`"hidden": true` or `"reveal_at"`) until the payoff.
   The biggest number is revealed last, timed to Mia's reaction.
4. **New thing every ≤1.5s:** cut, new item, sheet sliding up, plate text change. Held shots only when
   a number is being read (≤2.5s).
5. **12–18s total.** Shorter is better while this account is new.
6. **App name appears once:** red box "Used Scan For Worth to scan (link in bio)" in the **last 3s only**,
   placed above the sheet (y 0.62) if a sheet is visible. Caption line 1 `App name is 'Scan For Worth'`.
7. **End on a loop or a question** that sends viewers back to frame 0 or into the comments.
8. **Burned-in captions on source footage are covered, never blurred:** use a `"plate"`
   ({box from analysis burned_text, text}) so our caption sits exactly on top of theirs.
   The plate carries the hook, the "#3 ·" labels, or a running line. It must say something useful.
9. Not every reel needs a number. Some can be "is this worth anything?" → lens says "Common, ~$3. Skip".

## Lens sheet fields
`{"name": "Hand-carved teak heart bowl", "value": "$25–45", "sub": "Sells in ~12 days · best on Etsy",
  "label": "Estimated resale value", "sheet_at": 0.8, "hidden": true | "reveal_at": 1.6, "scan_label": "Looking up…"}`
Photo snap (on by default): `"snap_at"` (s into the segment, default min(0.25, sheet_at/3); put it on the frame
where the item is sharp and centred, pick `start` so it is), `"photo_scale"` (0.88), `"shutter_db"` (-6).
`scan_box` stays in full-frame coordinates: compose maps it onto the photo card. Caption plates and `card_box`
grow by themselves to cover the burned caption on both the live frame and the shrunk photo.
`"snap": false` only for the old live-video scan (don't, unless asked).
Keep `sub` short and plain. Platform only when it fits the item (Etsy, eBay, Facebook, Poshmark, Mercari, or none).

## Formats (pick from the footage, rotate)
| id | footage | shape | length |
|---|---|---|---|
| `guess-the-price` (default) | 1–3 items | hook question → item → lens ($???) → next → final reveal | 12–16s |
| `countdown` | 3–4 items | "#4 → #1" plates, each lens reveals on its turn, #1 delayed | 15–18s |
| `almost-left-it` | 1 item + aisle | walking past → back → lens reveal | 10–14s |
| `glow-up` | item + restore/clean footage | ugly find → lens $??? → fast process montage → reveal on the finished piece | 14–18s |
| `skip-or-keep` | 2–3 items incl. a dud | dud: "Common, ~$3. Skip" (no reveal tension); best last | 12–16s |
| `tag-shock` | price sticker | "$3.99 tag…" → lens → number | 8–12s |
| `prices-worth-it` | 3–4 items with readable Goodwill tags | frame 0 = sharp tag + "Goodwill wants $X for THIS??" → per item: tag (0.8s) → lens verdict (steal / skip) → best last with banner | 12–15s |
| `meme-glowup` (v4, see meme_style.md) | flawed item + its price tag + cleaning/restore footage | deadpan male voice, meme freeze/emoji/SFX every 1–2 s, hidden $??? → glow-up montage → reveal → ironic joke → CTA "free to try" | 18–23s |
| `only-one` (FLOPPED: 2x2 grid opener, abstract game; don't use) | 4 items | frame 0 = 2x2 grid labelled A–D + "only ONE is worth real money 👀" → "guess before I scan" → reveals D→A, rising, best last | 13–15s |

## Curiosity hook bank (≤7 words on screen; voice can say more)
- "everyone walked past this 😭"
- "one of these is worth $50+ 👀"
- "guess what this $4 bowl is worth 👇"
- "I almost left this at Goodwill"
- "is this junk or money? 🤔"
- "ranked my finds by value 💰"
- "the ugliest thing at Goodwill… 💀"
- "$3.99 tag. wait for it…"
Keep the promise honest. Only claim "$50+" when the reveal backs it.

## Checklist before rendering
- Frame 0 has motion, the hook text, and voice starting immediately.
- No full-screen app screen and no lime/dark app theme. GET banner only from the big reveal on.
- Cha-ching lands on each reveal.
- The first real number appears after 70% of the runtime (unless the reel is a skip).
- Each spoken number lands while its sheet shows that number.
- No burned-in caption visible anywhere (QA strip every 1s on source-caption clips).
- Red box only in the last 3s. Length 12–18s.
- After posting, ask for the "How long people watched" graph and log where the drops are in
  references/retention_log.md. Adjust the rules when a pattern repeats.
