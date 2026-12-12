# Formats, hooks and edit rules

## The funnel every reel follows (copied from FoodGauge reel DgvoOHasbOJ, 194K views)
1. 0–3.5s: real footage + white hook box (black bold text, emoji ok). Nothing else on screen.
2. Item beat: footage 1–2s → (optional) flat full-screen scan 1.0–1.4s → flat full-screen
   result held long enough to read (2.2–3.7s), App Store GET banner at the top of every app screen.
3. Repeat for the next item(s). Never re-use footage (library.py enforces it).
4. From the last/best item to the end: red box "Used Scan For Worth to scan (link in bio)".
5. The app name is NOT spoken or captioned elsewhere. Caption first line: `App name is 'Scan For Worth'`.
   Bio has the direct App Store link. Pin a comment repeating the app name.

Hard rules from the owner:
- Phone screens FLAT and full-screen. Never tilted mockups.
- Every app screen readable: hold results ≥2.2s, no fast scroll through numbers.
- Background footage fast-paced (cuts every 1–2s, speed 1.1–1.15 ok), no segment shown twice.
- Do not show every feature each time. Pick the ONE angle that fits the footage.
- Do not always show eBay. Choose the platform that suits the item, or none.
- Clips from different files/trips can be mixed in one reel if light and colour match.
- Studio-photo feature is allowed in reels (upcoming feature, owner approved for marketing).

## Format menu (pick from the footage, rotate so consecutive reels differ)
| id | when the footage has | app shown | length |
|---|---|---|---|
| `value-reveal` | one strong item, nice reach/grab | scan → result | 9–14s |
| `keep-skip` | 2–4 items incl. a dud | scan → result per item, dud gets "Slow mover" | 18–26s |
| `studio-glowup` | messy shelf / bad light on a pretty item | result → studio split | 10–15s |
| `listed-in-seconds` | item already in cart / at checkout / car | result → listing (platform fits item) → listed | 12–18s |
| `tag-shock` | price sticker close-up | tag shot, then result number | 8–12s |
| `story-only` | great vibe footage, weak single item | no app until the end card + red box | 10–15s |
| `would-you-buy` | 2 similar items | two results back to back, end on a question | 12–18s |

Platform choice for listing screens: bags/clothes → poshmark or depop; furniture/heavy → facebook;
vintage decor/art glass → etsy; collectibles/electronics/brands → ebay; everyday → mercari; local cash → offerup.

## Hook library (choose by what the first 3s of footage shows)
- Reveal/grab shot → curiosity: "what is THIS doing at Goodwill?? 😳"
- Several items → list: "Goodwill finds you should NEVER walk past 💰 & one to SKIP ⚠️"
- Cheap-looking item → warning: "STOP donating these… 🚨"
- Price tag close-up → number: "$4.99 tag 💀 …it's worth HOW much?"
- Cart full → challenge: "flipping a $20 Goodwill haul 🛒"
- Glass/ceramic shine → "if you see this colour glass, grab it 💎"
- Messy shelf → "my thrift photo vs what the app made 📸"
Hooks: ≤10 words, one emoji at the end, CAPS on one or two words max.

## Text
- Only the hook box and the red CTA box by default. Small captions only when the voice says a number
  that isn't on screen. Style keys in spec: texts[].style = box | red; captions [text,t0,t1].

## Pacing checklist before rendering
- Voice number lines land while the matching result screen is visible.
- No app screen shorter than 1.0s (scan) / 2.2s (result).
- Total 9–26s. End on the best item, not the dud.
