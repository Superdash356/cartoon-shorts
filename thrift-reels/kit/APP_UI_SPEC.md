# ScanForWorth — App UI spec for the reel kit

Read-only audit of the app at commit `da4d563` (app.json `version` 1.0.1, Expo SDK 57, React Native 0.86, expo-router).
All values below come from the source; anything inferred rather than read is marked **(inferred)**.

---

## 0. Where the app differs from the reel brief

Read this first. The brief describes some features this codebase **does not have**:

| Brief says | What the code actually does |
|---|---|
| "Studio-quality product photo (background cleaned and beautified)" | **No such feature.** No background removal, no image model, no image generation, no before/after screen anywhere (`grep -ri "studio\|background\|remove"` finds only the *Listing Studio* text feature and style props). The photo is stored as taken (`keepImage` copies it into app documents). |
| "Era/year, maker, confidence, comparable sales, rarity" | Not in the data model. The appraisal returns `identifiers` (free text, which may mention era/model numbers), `grade`, a 4-point price ladder, `demand`, `daysToSell`. No confidence score and no comps list. The step label "Pulling resale comps" only appears in *Buy or pass* mode as a loading message. |
| "Listed / share / success state" | No success screen. Tapping **Mark listed** in Listing Studio flips the button to `Listed ✓` and shows a native `Alert.alert('Marked as listed', …)`. That is what `listed.html` replicates. |
| "Reveal animation, value count-up, title typing effect, card slide-in" | None exist in the result or listing screens: the price report and the listing draft appear instantly. The only scan-flow animations in code are the scan-line sweep, the step ticker and press feedback. The reel kit adds count-up/typing/reveals as **reel motion** (default); `motion=app` renders exactly what the app does. |
| "Light and dark mode" | Dark only (`app.json` → `"userInterfaceStyle": "dark"`, single palette in `constants/theme.ts`). |
| "Backend endpoint" | No backend. The app calls Google Gemini **directly from the device** with a key it reads from Firestore. |

`studio.html` exists because the brief asks for it, but it is built from the app's design system and is
**not an app screen**. Putting it in an ad would show a feature users can't find in the app, which can
get the ad or the App Store listing rejected for being misleading. The sequence skips it unless you
provide `studio_photo`.

---

## 1. The scan flow, screen by screen

Entry gate `app/index.tsx`: onboarding (`app/onboarding.tsx`) → **hard paywall** (`app/paywall.tsx`) → `app/home.tsx`. A Pro user never sees the paywall inside the scan flow. It only shows again if Pro lapses (`useRequirePro`) or an AI call throws `TrialExpiredError`.

| # | Screen | Files | Notes |
|---|---|---|---|
| 1 | Home / scan entry | `app/home.tsx`, `src/components/ui.tsx` (`Dock`, `Card`, `Art`) | "Start a scan" cards: **Price it** / **Room sweep** / **Buy or pass**; floating dock with lime **Scan** button. |
| 2 | Camera / viewfinder | `app/scan.tsx` | Full-screen `CameraView`, lime corner frame, mode tag, flash toggle, mode bar, shutter. Presented `slide_from_bottom` as `fullScreenModal` (`app/_layout.tsx`). |
| 2a | AI consent sheet (first scan only) | `src/components/AiConsentSheet.tsx` | Bottom sheet "Allow AI photo analysis?" shown before the first scan. |
| 3 | Photo picked from gallery | `app/scan.tsx` `pickFromLibrary` | No separate screen: the picker returns and analysis starts at once. |
| 3a | Multi-angle tray (Price it) | `app/scan.tsx` | Each shutter tap adds a shot (max 3). Tray shows thumbnails, a dashed "+" slot and a lime **Price it →** pill. The 3rd shot auto-starts analysis. |
| 4 | Analyzing | `app/scan.tsx` (`busy`) | Last shot fills the screen, 60% ink overlay, lime scan line sweeps the frame, step box `01 / 05` + step text. Bottom controls hidden. |
| 5 | Result (value card) | `app/item/[id].tsx` with `fresh=1` | "Fresh price report": photo + status pill + name, **Resale value** card with price ladder, demand and days-to-sell, condition grade, where to sell, profit calculator, tips, keywords, pipeline. Reached with `router.replace` from scan. |
| 6 | Studio photo | — | **Does not exist** (see §0). |
| 7 | Listing generator | `app/listing/[id].tsx` | "Listing Studio": marketplace chips, voice chips, empty state "No eBay listing yet" → **Write it for me** → generating card → draft (title with char count, suggested price, description, item specifics, tags, shot list, Rewrite / Mark listed, footer **Copy full listing**). |
| 8 | Listed / success | `app/listing/[id].tsx` `markListed` | Button becomes `Listed ✓` + native alert "Marked as listed". |
| — | Room sweep result | `app/sweep.tsx` | Other scan mode (not in the reel flow). |
| — | Buy or pass verdict | `app/verdict.tsx` | Other scan mode (not in the reel flow). |
| — | Paywall | `app/paywall.tsx`, `src/components/promo.tsx` | Hard gate before home: "Turn clutter / into cash." or "Try Pro free / for N days." |

---

## 2. Visual design

### 2.1 Colours (`constants/theme.ts`)

| Token | Value | Used for |
|---|---|---|
| `ink` | `#0A0B0A` | App/screen background, splash, nav theme background |
| `inkRaised` | `#121412` | Bottom sheets (AI consent), home hero gradient end |
| `inkCard` | `#181B18` | `Card` default, secondary buttons, header icon buttons, tag chips |
| `inkSunken` | `#060706` | Sunken cards, price track, calculator inputs |
| `line` | `rgba(237,242,230,0.08)` | Card borders, hairlines |
| `lineStrong` | `rgba(237,242,230,0.16)` | Chip borders, secondary button border, dividers, dashed tray slot |
| `text` | `#EDF2E6` | Primary text, shutter ring |
| `textMuted` | `rgba(237,242,230,0.62)` | `label` and `small` default colour |
| `textFaint` | `rgba(237,242,230,0.38)` | Disclaimers, inactive dock, rank numbers 2–3 |
| `lime` | `#D4FF3A` | Brand: primary buttons, scan frame/line, prices, active chips, shutter fill |
| `limeDeep` | `#A8D11B` | (defined, used in promo art) |
| `limeGlow` | `rgba(212,255,58,0.14)` | "Write" pill bg, `sold` status glow |
| `onLime` | `#0A0B0A` | Text/icons on lime |
| `coral` / `coralGlow` | `#FF6B4A` / 14% | Losses, "Slow mover", grade D, danger |
| `amber` / `amberGlow` | `#FFC23D` / 14% | "To list" status, "Steady demand", grade C, shot-list icons, tips |
| `sky` / `skyGlow` | `#7CC8FF` / 14% | "Keeping" status, days-to-sell clock, grade B, **voice chips** |
| `violet` / `violetGlow` | `#B79CFF` / 14% | "Listed" status |
| `scrim` | `rgba(6,7,6,0.72)` | Sheet backdrop |

Scan-screen-only: glass buttons `rgba(10,11,10,0.55)`, mode bar `rgba(10,11,10,0.7)`, step box `rgba(10,11,10,0.75)`, live overlay `rgba(6,7,6,0.18)`, busy overlay `rgba(6,7,6,0.6)`, root `#000`. Footer bars: `rgba(10,11,10,0.94)` with a hairline `line` top border.

### 2.2 Gradients
- **Screen glow** (`Screen`, on by default): `LinearGradient` `rgba(212,255,58,0.10)` → `rgba(212,255,58,0)`, start `(0.85, 0)`, end `(0.3, 0.45)` in unit space, full-screen.
- Home hero: `#1C2410` → `#121412`, (0,0)→(1,1), border `rgba(212,255,58,0.18)`, 6 vertical grid lines `rgba(212,255,58,0.07)`.

### 2.3 Fonts (`app/_layout.tsx`, `constants/theme.ts`)
Bricolage Grotesque 400/500/600/700/800 and JetBrains Mono 500/700 (`@expo-google-fonts`, OFL).

`T` variants (`src/components/ui.tsx`):

| Variant | Family / weight | Size / line height | Letter spacing | Default colour |
|---|---|---|---|---|
| display | Bricolage 800 | 40 / 42 | −1.2 | text |
| h1 | Bricolage 800 | 30 / 34 | −0.8 | text |
| h2 | Bricolage 700 | 22 / 27 | −0.4 | text |
| title | Bricolage 600 | 17 / 22 | −0.2 | text |
| body | Bricolage 400 | 15 / 22 | 0 | text |
| bodyMedium | Bricolage 500 | 15 / 21 | 0 | text |
| small | Bricolage 400 | 13 / 18 | 0 | textMuted |
| label | JetBrains Mono 500, UPPERCASE | 11 / 14 | 1.2 | textMuted |
| num | JetBrains Mono 700 | 17 / — | −0.4 | text |
| numLg | JetBrains Mono 700 | 38 / 44 | −1.8 | text |

### 2.4 Spacing, radii, shadows
- `space.gutter` = **20** (screen side padding everywhere). Header padding `gutter − 6` = 14.
- `radius`: sm 10, md 16, lg 22, xl 30, pill 999.
- `Card`: radius 22, border 1, padding 18. `Button`: height 56 (md 46), pill, gap 10, padding 22. `Chip`: height 34, padding 14, border 1. `Pill`: height 24, padding 10, dot 6. `GradeBadge`: radius 16, border 1.5, glyph = 0.42 × size.
- Dock shadow: `#000`, opacity 0.5, radius 24, offset (0,12). Scan line glow: `lime`, opacity 0.9, radius 12.

### 2.5 Icons
`lucide-react-native` 0.552.0. In the flow: `X`, `Zap`, `ZapOff`, `Images`, `Plus`, `ArrowRight`, `Camera` (scan); `ChevronLeft` (header back); `Trash2`, `Flame`, `Clock`, `PenLine`, `TrendingUp`, `Copy` (result); `Copy`, `CheckCircle2`, `Sparkles`, `RefreshCw`, `Send`, `Camera` (listing); `House`, `ScanLine`, `Layers` (dock); `Sparkles`, `ImageUp`, `ShieldCheck`, `Settings2` (consent sheet). `tools/extract_icons.mjs` copies these exact paths into `templates/icons.js`.

### 2.6 Status bar, safe area, modes
- `expo-status-bar` `style="light"` (white glyphs) on every screen. Headers pad `insets.top + 8`, footers `insets.bottom + 12`, scan controls `insets.bottom + 14`, mode bar `insets.bottom + 108`.
- Dark only. No light theme exists.

---

## 3. Copy, verbatim

**Scan (`app/scan.tsx`, `contexts/AppContext.tsx`)**
- Mode labels / hints: `Price it` · `One item · resale value`; `Room sweep` · `Whole shelf · hidden cash`; `Buy or pass` · `In-store · flip profit`.
- Guides: `Fill the frame with one item` · `Angle ${n+1} of 3: try labels, back or flaws` · `Step back — capture the whole shelf or room` · `Fill the frame with the find`.
- Tray button: `Price it`. Asking-price row: `Asking`.
- Steps (Price it): `Identifying item` · `Reading brand & model` · `Grading condition` · `Checking sold prices` · `Picking best platforms` (rendered with `…` and `01 / 05` counter).
- Steps (Room sweep): `Mapping the room` · `Spotting sellable items` · `Pricing each find` · `Totting up your cash`.
- Steps (Buy or pass): `Identifying the find` · `Pulling resale comps` · `Running fees & shipping` · `Calculating your ROI`.
- Permission: `Camera access needed` / `ScanForWorth uses the camera to identify and price your items. Photos stay on your device unless you scan them.` / `Allow camera` / `Not now`.
- Errors: `Couldn't finish that scan`, `Daily limit reached`, `Add the asking price` / `Enter what the seller wants so we can work out your profit.`, `Camera error` / `Could not take the photo. Please try again.`
- AI errors (`aiService.ts`): `We couldn't read that photo. Try again with better light and the whole item in frame.` · `We couldn't spot an item to price. Center one item and fill the frame.` · `Connection hiccup while pricing. Check your internet and try again.`

**Consent sheet**: `Allow AI photo analysis?` · `Pricing runs on AI, so we need your OK before your first scan.` · rows: `Photos you scan (and the item details we detect) are sent to Google Gemini, a third-party AI service, to identify and price items.` / `They are used only to produce your results. We never sell them or use them for ads.` / `You can turn this off anytime in Settings → AI photo analysis.` · `Read our privacy policy` · `Allow & continue` · `Not now`.

**Result (`app/item/[id].tsx`)**: kicker `Fresh price report` (or `Price report`) · status pills `Keeping` / `To list` / `Listed` / `Sold` · `Resale value` · `Typical sold range, used, {like new|light wear|visible wear|for parts}` · `AI estimate from your photos, not a professional appraisal.` · `Quick sale` / `Fair` / `Top` · `Hot demand` / `Steady demand` / `Slow mover` · `~{n} days to sell` · `Condition · {Like new|Light wear|Visible wear|For parts}` · `Where to sell it` · `Write` / `Open` · `Profit calculator` · `Sell for` / `You paid` / `Shipping` · `{Platform} fees ({pct}% + {fixed})` · `Margin` · `Return on cost` · `You keep` · `Typical seller fees — always confirm current rates on the platform.` · `Get a higher price` · `Buyer search terms` · `Copy` · `Pipeline` · footer `Write my listing` / `Open Listing Studio` · `Delete this item?` / `It will be removed from your ledger.`

**Listing (`app/listing/[id].tsx`)**: kicker `Listing Studio` · `Marketplace` · `Best for: {bestFor}` · `Voice` · `Crisp` / `Friendly` / `Detailed` · `Writing your {Platform} listing…` · `Matching title limits, buyer keywords and item specifics.` · `No {Platform} listing yet` · `We’ll write a title, description, tags and item specifics tuned for {Platform}.` · `Write it for me` · `Title · {n}/{limit}` · `Copy` / `Copied` · `Suggested list price` · `Description` · `Item specifics` · `Tags` · `Shot list` · `Rewrite` · `Mark listed` / `Listed ✓` · footer `Copy full listing` / `Copied — paste into {Platform}` · alert `Marked as listed` / `Tracking {name} on {Platform}. Mark it sold from the ledger when it goes.` · chip suffix `{Platform} ✓` once a draft exists · `Couldn't write the listing`.

---

## 4. Animations and transitions

| What | Where | Spec from code |
|---|---|---|
| Scan line sweep | `scan.tsx` | `Animated.loop(sequence(timing 0→1, timing 1→0))`, **1400 ms each**, `Easing.inOut(Easing.quad)`, translateY `8 → frame.h − 8`. Runs only while busy. |
| Step ticker | `scan.tsx` | `setInterval` **1500 ms**, steps advance and stop at the last one. |
| Press feedback | `ui.tsx`, `scan.tsx` | Button `scale 0.98`; Card `scale 0.985` + opacity 0.92; shutter `scale 0.94`; dock scan `scale 0.95`; "Price it" pill opacity 0.85. Instant, no easing. |
| Screen transitions | `app/_layout.tsx` | Native stack. `scan`: `slide_from_bottom`, `fullScreenModal`. `onboarding` / `paywall` / `home` / `ledger`: `fade`. `item/[id]`, `listing/[id]`, `sweep`, `verdict`: platform default (iOS push). Durations and curves are UIKit's, not in JS (**inferred**: ~0.5 s, parallax −30% on the outgoing screen). |
| Image fade | `ui.tsx` `Art` | `expo-image` `transition={250}` (illustrations only, not item photos). |
| Alerts / sheets | RN `Alert`, `Modal animationType="slide"` | System animations. |
| Float clock | `promo.tsx` | 2800 ms per leg, `Easing.inOut(Easing.sin)` (onboarding/paywall marketing art, not in the scan flow). |
| Haptics | `ui.tsx` `tap()` | light/medium impacts, success/warning notifications (not visual). |

**Not in the app** (added by the kit as `motion=reel`): value count-up, track fill growth, title typing, description/section reveals, specifics row stagger, studio wipe.

---

## 5. Data model

### 5.1 Appraisal → `StashItem` (`utils/storage.ts`, `src/services/aiService.ts`)

| Field | Type | Source / post-processing |
|---|---|---|
| `id` | string | `Date.now().toString(36) + random(5)` |
| `createdAt`, `updatedAt` | ISO string | set by `addItem` |
| `imageUri` | string? | first photo, copied to `documents/items/*.jpg` |
| `currency` | string | `prefs.currency` (default `USD`; also EUR, GBP, CAD, AUD, INR, JPY) |
| `name` | string | required, trimmed. Empty → `AnalysisError` |
| `brand` | string? | `""` → undefined |
| `category` | string | default `General`; `"none"` → error |
| `identifiers` | string? | model numbers, materials, era, labels |
| `grade` | `'A'│'B'│'C'│'D'` | uppercase-validated, default `B` |
| `gradeNotes` | string | default `Condition judged from the photo.` |
| `quickSale` | number | default `fairLow × 0.75` |
| `fairLow`, `fairHigh` | number | `fairHigh = max(fairLow, fairHigh)` |
| `topPrice` | number | `max(fairHigh, topPrice)` |
| `demand` | `'hot'│'steady'│'slow'` | default `steady` |
| `daysToSell` | number | rounded, default 14 |
| `platforms` | `{platform: PlatformId, reason}[]` | mapped through `getPlatform`, de-duplicated, max 3 |
| `pricingTips` | string[] | max 3 |
| `keywords` | string[] | max 8 |
| `status` | `'keep'│'to_list'│'listed'│'sold'` | new scans = `to_list` |
| `cost`, `listedPrice`, `listedOn`, `listedAt`, `soldPrice`, `soldOn`, `soldAt`, `shippingCost`, `notes` | optional | ledger fields |
| `listings` | `Partial<Record<PlatformId, ListingDraft>>` | one draft per platform |

### 5.2 `ListingDraft`

| Field | Type | Post-processing |
|---|---|---|
| `platform` | PlatformId | |
| `title` | string | default item name, **sliced to `platform.titleLimit`** |
| `description` | string | `\n` line breaks |
| `tags` | string[] | max 10 |
| `specifics` | `{label, value}[]` | both non-empty, max 6 |
| `price` | number | default `fairHigh` |
| `photoTips` | string[] | max 3 |
| `createdAt` | ISO string | |

`PLATFORMS` (`src/lib/platforms.ts`): ebay (13.6% + 0.40, title 80), facebook (0%, 100), mercari (12.9% + 0.50, 80), poshmark (20%, 80), depop (3.3% + 0.45, 80, hashtags), etsy (9.5% + 0.45, 140), offerup (0%, 70), vinted (0%, 100).

### 5.3 Real example
`examples/example.json` is real output of the pipeline on a public-domain photo of a Nintendo Game Boy (Evan-Amos, Wikimedia Commons), produced by `get_real_result` on 2026-12-10:

```json
{
  "item": {
    "name": "Nintendo Game Boy DMG-01 Original 1989", "brand": "Nintendo", "category": "Electronics",
    "identifiers": "DMG-01", "grade": "A",
    "gradeNotes": "Extremely clean vintage body with crisp lettering and no visible yellowing.",
    "quickSale": 65, "fairLow": 75, "fairHigh": 110, "topPrice": 130, "demand": "hot", "daysToSell": 5,
    "platforms": [{ "platform": "ebay", "reason": "Massive collector base searching specifically for vintage Nintendo items." }, "…"],
    "pricingTips": ["Include a photo of the screen turned on with a game playing", "…"],
    "keywords": ["Nintendo Game Boy", "DMG-01", "…"], "currency": "USD", "status": "to_list"
  },
  "listing": {
    "platform": "ebay", "title": "Nintendo Game Boy DMG-01 Original 1989 Vintage Handheld Console",
    "description": "Original 1989 Nintendo Game Boy DMG-01 handheld console for sale. \n\nCondition Details:\n- …",
    "specifics": [{ "label": "Brand", "value": "Nintendo" }, { "label": "Type", "value": "Handheld System" }, "…"],
    "price": 99.99, "tags": ["…"], "photoTips": ["…"]
  }
}
```

---

## 6. Where the outputs come from

- **No backend.** `src/services/aiService.ts` runs on the device with `@google/generative-ai` `^0.24.1`.
- **Model:** `gemini-2.5-flash`, `generationConfig: { responseMimeType: 'application/json', temperature: 0.35 }`.
- **Key:** `firebaseService.fetchGeminiApiKey()` reads Firestore doc `app_config/config_worth`, field `gemini_api_key` (Firebase project `ai-apps-fc00b`, client config in `src/config/firebase.ts`).
- **Request:** `model.generateContent([prompt, ...images])`. Images are sent as `inlineData` base64 with `mimeType: 'image/jpeg'` (camera/picker `quality: 0.6`). Up to 3 angles for Price it.
- **Calls in the flow:**
  1. `appraiseItem(imageUris, currency, hint?)`: the scan screen passes no hint. Prompt: "You are a veteran reseller who prices second-hand goods…" (see source).
  2. `writeListing(item, platformId, tone)`: platform = the first ranked platform when opened from the result footer, tone default `crisp`; sends `item.imageUri` again.
- **Response handling:** `parseJson` strips code fences and takes the outermost `{…}`/`[…]`, then the normalisation in §5.
- **Gating (app only):** `runAi` requires Pro, `prefs.aiConsent`, and the daily fair-use limit (`app_config.pro_daily_limits`, `device_usage/{deviceId}`), then increments usage. The reel kit skips this gating and does not touch usage counters.
- **Unsure:** exact UIKit transition curves; how the iOS 26 alert and status bar look on the user's device. The kit uses the classic iOS 17/18 alert geometry (**inferred**).
