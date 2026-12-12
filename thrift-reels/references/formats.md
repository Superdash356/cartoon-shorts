# Formats, curiosity hooks and retention

Goal of every reel: make people curious enough to watch to the end and to want the app
("wait, what app is that?"). Curiosity beats feature demos. The studio-photo feature is NOT used.

## Base funnel (from FoodGauge reel DgvoOHasbOJ, 194K views)
1. 0–3s: real footage + white hook box. Nothing else on screen.
2. Item beats: footage 1–2s → flat full-screen scan 1.0–1.4s → flat full-screen result held 2.2–3.7s
   with the App Store GET banner on top of every app screen.
3. From the payoff to the end: red box "Used Scan For Worth to scan (link in bio)".
4. App name never spoken. Caption line 1: `App name is 'Scan For Worth'`. Pin a comment with it.

Owner's hard rules: flat full-screen screens (never tilted), every app screen readable, footage cuts
fast (1–2s, speed 1.1–1.15 ok), no footage segment ever repeated, show only the feature that fits,
not always eBay, clips from different files may be mixed.

## Retention engine (use in every reel)
1. **Open loop in the first second.** The hook asks a question the reel answers only at the end:
   a hidden price, "one of these is worth $200+", "I almost left this".
2. **Hide the answer.** Cover prices on early result screens: in a spec screen segment set
   `"cover": true` (shows $??? over the value and the quick/fair/top row) and optionally
   `"reveal_at": 1.2` to uncover it partway through. Reveal the biggest number last.
3. **Promise the payoff out loud:** "wait for the last one", "the third one is insane".
   Promise it once, early, and deliver it.
4. **Something new every 1.5–2s:** a cut, a new item, a screen, a text pop, a zoom (`"zoom": 1.08` on a clip).
   No shot lingers unless it's a result being read.
5. **Escalate:** order items from low → high value (a dud early is fine). Best item last.
6. **Invite the guess:** "guess before I scan 👇" (text box) and a caption asking for guesses.
   Comments push reach.
7. **Loop ending:** the last line flows back into the hook so rewatches feel seamless
   ("...and that's why I scan everything" → "wait, what is THIS doing at Goodwill?").
8. **The app is the answer, never an ad.** It appears as the tool that solved the mystery. The red box
   shows up only once the payoff lands.

## Format menu (pick from what the footage shows; rotate)
| id | footage needed | shape | length |
|---|---|---|---|
| `guess-the-price` (default) | 1–3 items with a good reach/hold | hook question → item → "guess? 👇" → scan → covered result → next … → final reveal (cover off) | 12–20s |
| `countdown` | 3 items | "ranked by what the app says they're worth" #3 → #2 → #1, each covered until its turn | 15–24s |
| `almost-left-it` | 1 item + aisle/walk shot | story: walking past → went back → scan → reveal | 10–15s |
| `keep-skip` | 2–4 items incl. a dud | dud gets "Slow mover" + flat voice; best one last | 18–24s |
| `tag-shock` | price sticker close-up | "$3.99 tag…" → scan → number | 8–12s |
| `listed-in-seconds` | item in cart/car | result → listing (platform fits item) → listed | 12–18s |
| `would-you-buy` | 2 similar items | two covered results → reveal both → "which one?" | 12–18s |

Platform for listing screens: bags/clothes → poshmark/depop; furniture → facebook; vintage decor,
glass → etsy; collectibles, brands, electronics → ebay; everyday → mercari. Or none.

## Curiosity hook bank (≤10 words, one emoji at the end, CAPS on 1–2 words)
- "one of these Goodwill finds is worth $200+ 👀"
- "I almost walked past this at Goodwill… 😭"
- "guess what this $4 thrift find is worth 👇"
- "the app told me NOT to leave this 😳"
- "everyone walks past this shelf at Goodwill 🤫"
- "I scanned the ugliest thing at Goodwill… 💀"
- "ranked my Goodwill finds by what they're worth 💰"
- "this is why I scan EVERYTHING at Goodwill 🔍"
- "$3.99 tag. wait for it… 💸"
Match the hook to the footage: a reach/grab clip → "almost walked past"; several items → ranked or
"one of these"; a tag close-up → number hook; an ugly item → "ugliest thing".

## Text
Hook box (style box, y 0.14) and red CTA box (style red, y 0.80) by default. Optional small box mid-reel:
"guess? 👇", "#2", "wait for #1…". No word-by-word captions.

## Checklist before rendering
- Hook question isn't answered before the last 30% of the reel.
- Each spoken number lands on its uncovered result screen.
- No app screen shorter than 1.0s (scan) / 2.2s (result); a covered result can be 1.6s.
- 9–24s total. Ends on the best item, flowing back into the hook.
