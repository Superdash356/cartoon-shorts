# ScanForWorth reel kit

This folder holds HTML replicas of ScanForWorth's scan flow, driven by **real** pipeline output, plus a
frame-accurate renderer that turns any screen into a video layer (transparent or opaque) for faceless
reels. Nothing outside `reel-kit/` was changed.

> **Read [`APP_UI_SPEC.md` §0](APP_UI_SPEC.md#0-where-the-app-differs-from-the-reel-brief) before you make ads.**
> The app has **no studio-photo feature**, no confidence or comps data, and no success screen. `studio.html` is a
> design-system mock-up, not an app screen.

## Quick start

```bash
cd reel-kit
./install.sh                                   # npm deps, Playwright Chromium, checks ffmpeg
export GEMINI_API_KEY=...                      # same key the app reads from Firestore
./get_real_result --image ~/Desktop/lamp.jpg --out out/lamp.json
node render.mjs --template sequence.html --data out/lamp.json --frame phone --bg transparent --out out/lamp-screens.mov
node render.mjs --template result.html  --data out/lamp.json --frame card  --bg transparent --out out/lamp-value.webm
node render.mjs --template sequence.html --data out/lamp.json --frame full --out out/lamp.mp4
node render.mjs --template result.html  --data out/lamp.json --png --t 2.4 --out out/lamp-result.png
```

Browser preview with live playback: `node render.mjs --serve`, then open
`http://127.0.0.1:4173/templates/sequence.html?data=../examples/example.json&frame=phone&play=1`.

## Files

| Path | What it does |
|---|---|
| `APP_UI_SPEC.md` | Audit of the app: screens and files, colours, type, spacing, icons, copy (verbatim), animations, data model, AI pipeline. |
| `get_real_result` → `lib/get_real_result.mjs` | Runs the app's real AI pipeline on a photo and writes reel JSON. |
| `render.mjs` | Headless renderer: `seek(t)` for every frame → PNG → ffmpeg. Also `--png` stills and `--serve` preview. |
| `install.sh` | Installs npm deps and Playwright Chromium (`--with-deps` on Linux), installs or checks ffmpeg and its encoders. |
| `templates/kit.js`, `kit.css` | Shared runtime: data loading, framing (full/phone/card), status bar, touch indicator, the app's components and tokens. |
| `templates/icons.js` | Lucide paths extracted from the app's own `lucide-react-native` (regenerate: `npm run icons`). |
| `templates/fonts/` | Bricolage Grotesque, JetBrains Mono (the app's fonts) and Inter (stand-in for SF Pro in system UI). All OFL. |
| `templates/screens/*.js` | One module per screen. |
| `templates/scan.html` | Viewfinder over `data.photo` → shutter → angle tray → **Price it** → analyzing (scan line + 5 steps). |
| `templates/result.html` | "Fresh price report": value card (count-up), demand, condition, then scrolls to *Where to sell it*, taps **Write my listing**. |
| `templates/studio.html` | Before/after wipe of `photo` vs `studio_photo`. **Not in the app.** |
| `templates/listing.html` | Listing Studio: empty state → **Write it for me** → generating → title types in (with live `Title · n/80`), price, description, specifics. |
| `templates/listed.html` | Scrolls to **Mark listed** → `Listed ✓` + the app's "Marked as listed" alert. |
| `templates/sequence.html` | scan → result → (studio, only if `studio_photo`) → listing → listed, with iOS push transitions. |
| `examples/example.json` | Real pipeline output (Game Boy photo, public domain, Evan-Amos / Wikimedia Commons). |
| `examples/studio-demo.json` | UI demo for `studio.html` only (same photo on both sides: there is no studio output to show). |
| `previews/` | PNG stills of every template × framing (`npm run previews` regenerates them). |
| `tools/extract_icons.mjs`, `tools/make_previews.mjs` | Maintenance scripts. |
| `ci/render-reel.yml` | Example GitHub Actions workflow (copy to `.github/workflows/` to enable). |

## Template parameters

Each template reads its data from `window.__DATA__` (the renderer injects it, with media inlined) or from `?data=<url>`.
Relative media paths are resolved against the JSON file.

| Param | Values | Default |
|---|---|---|
| `frame` | `full` (UI fills 9:16 with iOS status bar + home indicator), `phone` (tilted iPhone), `card` (key card only, floating) | `full` |
| `bg` | `default`, `transparent`, `ink`, `#rrggbb` | `default` |
| `motion` | `reel` (count-up, typing, reveals), `app` (only what the app animates: scan line, steps, presses) | `reel` |
| `taps` | `1` / `0`: touch indicator on tapped controls | `1` |
| `theme` | `dark` only. The app has no light mode; other values log a warning. | `dark` |
| `warn` | `0` hides on-canvas warnings (missing data etc.) | `1` |
| `t`, `play` | Browser preview only: initial time, or `play=1` to loop in real time | |

Runtime contract (used by `render.mjs`): `await window.__ready`, then `window.__duration` (s) and `window.seek(t)`.
There are no timers or CSS animations: every pixel is a function of `t`, so frames are exact and can render in parallel.

### Default durations (seconds)

`scan` 9.6 · `result` 6.5 · `studio` 4.5 · `listing` 8.4 · `listed` 4.2 · push transition 0.5.
Override in the JSON: `"timing": { "scan": 5, "result": 5, "listing": 6, "listed": 3, "transition": 0.45 }`. Beats
inside a screen scale proportionally. Note that the scan steps tick every 1.5 s in the app, so a shorter `scan` ticks faster.

## JSON schema (`sfw-reel/1`)

```jsonc
{
  "schema": "sfw-reel/1",
  "generated_at": "ISO date",
  "source": { "pipeline": "…", "model": "gemini-2.5-flash", "app_version": "1.0.1", "aiService_sha256": "…", "elapsed_ms": 5560, "tone": "crisp" },
  "currency": "USD",
  "photo": "result.photo.jpg",            // what the camera saw (relative to the JSON, URL or data: URL)
  "photos": ["result.photo.jpg"],         // all angles (max 3)
  "studio_photo": null,                   // only if YOU supply one (--studio-photo); the app makes none
  "item": {                               // = the app's StashItem right after a scan
    "id": "…", "createdAt": "…", "updatedAt": "…", "imageUri": "result.photo.jpg", "currency": "USD",
    "name": "string", "brand": "string?", "category": "string", "identifiers": "string?",
    "grade": "A|B|C|D", "gradeNotes": "string",
    "quickSale": 0, "fairLow": 0, "fairHigh": 0, "topPrice": 0,
    "demand": "hot|steady|slow", "daysToSell": 0,
    "platforms": [{ "platform": "ebay|facebook|mercari|poshmark|depop|etsy|offerup|vinted", "reason": "string" }],
    "pricingTips": ["string"], "keywords": ["string"], "status": "to_list"
  },
  "listing": {                            // = the app's ListingDraft (null with --no-listing)
    "platform": "ebay", "title": "string", "description": "string with \n", "tags": ["string"],
    "specifics": [{ "label": "string", "value": "string" }], "price": 0, "photoTips": ["string"], "createdAt": "…"
  },
  "platform": { "id": "ebay", "name": "eBay", "feePct": 13.6, "feeFixed": 0.4, "titleLimit": 80, "bestFor": "…", "hashtags": false },
  "ui": { "status_time": "9:41", "battery": 0.82 },
  "timing": {},                           // optional, see above
  "studio_copy": { "kicker": "Studio photo", "button": "Save photo" }   // optional, studio.html only
}
```

## How real outputs are produced

`get_real_result` does **not** copy the prompts. It transpiles the app's own `src/services/aiService.ts` and
`src/lib/platforms.ts` with TypeScript at run time and calls the exported `appraiseItem()` and `writeListing()`
unmodified. Prompts, model, temperature, JSON parsing and normalisation are therefore always the app's, and edits
to the app carry over automatically. The JSON records `aiService_sha256` so you can tell which version made a result.

Only two app dependencies are swapped out:

| App dependency | Replacement | Why |
|---|---|---|
| `firebaseService.fetchGeminiApiKey()` (Firestore `app_config/config_worth.gemini_api_key`) | `process.env.GEMINI_API_KEY` | Keeps the kit off Firestore and keeps keys out of files. |
| `expo-file-system` `File(uri).base64()` | `fs.readFileSync(uri).toString('base64')` | Node equivalent. |

It reproduces the scan screen's call exactly: the input image is re-encoded to JPEG at roughly quality 0.6 (ffmpeg `-q:v 7`,
like `takePictureAsync({ quality: 0.6 })`) and sent as `image/jpeg`, with up to 3 `--image` angles, then `writeListing`
runs with the first ranked platform and tone `crisp`. Flags: `--currency`, `--platform`, `--tone`, `--no-listing`,
`--studio-photo`. It skips the app's Pro/consent/daily-limit gate (`runAi`) and never writes usage to Firestore.

Requirements: the repo checkout (it reads `../src`), Node 18+, ffmpeg, and **`GEMINI_API_KEY`**.

## Environment variables

| Variable | Used by | Notes |
|---|---|---|
| `GEMINI_API_KEY` | `get_real_result` | Google AI Studio key with access to `gemini-2.5-flash`. Use the same project or quota as the app so outputs match. |

## Output formats

| `--out` | Codec | Alpha | Use |
|---|---|---|---|
| `.mov` | ProRes 4444 (`yuva444p10le`) | yes | Premiere, Final Cut, Resolve, CapCut desktop. Large (~40 MB/s). |
| `.webm` | VP9 (`yuva420p`) | yes | Small. After Effects needs a plugin; browsers and CapCut handle it. |
| `.mp4` | H.264 `yuv420p` | no | Direct upload or quick review. Transparent pixels turn black, so use `--bg default/ink/#hex`. |
| `.png` / `--png` | PNG | yes with `--bg transparent` | Stills. `--t` picks the time. |

Speed: about 7 fps end-to-end on an 8-core Mac with 4 workers (one Chromium each), so a 29 s sequence takes ~2 min.
Use `--workers N` to tune, and `--start/--duration` to render part of a timeline.

## Verification done

- `examples/example.json` came from a live `get_real_result` run (gemini-2.5-flash, 5.6 s).
- Every template × framing rendered to `previews/`, and transitions checked frame by frame.
- `.mov` (ProRes 4444, alpha), `.webm` (VP9, `alpha_mode=1`) and `.mp4` all encoded and checked with ffprobe.
- `?data=` loading and `window.__DATA__` injection both tested.
- **Not done:** a side-by-side check against the running app. There is no native build in the repo (Expo dev client),
  no simulator was booted, and the app sits behind a hard paywall, so the layout comes from reading the code.
  Not tested on Linux either; it is written for it (fonts bundled, `--with-deps`, apt ffmpeg).

## Known differences from the real app

1. **Studio photo:** the feature doesn't exist, so `studio.html` copy and layout are invented within the design system.
2. **Reel motion:** count-up, typing, reveals and the studio wipe are not app animations. Use `--motion app` for strict fidelity.
3. **System UI:** status bar, home indicator and `Alert` are drawn by hand with Inter standing in for SF Pro (not
   redistributable). The alert uses classic iOS 17/18 geometry. On iOS 26 the system alert looks different (Liquid Glass).
4. **Screen size:** layout is for an iPhone 16 Pro Max (440 × 956 pt). In `frame=full` the 9:16 canvas shows the top
   440 × 782 pt, so taller-screen content near the bottom sits closer together than on a phone (the scan tray sits right under the guide).
5. **Camera feed:** a still photo with a slight handheld drift stands in for the live feed; there is no autofocus or exposure change.
6. **Transitions:** iOS push is approximated (cubic-bezier(0.32,0.72,0,1), 0.5 s, −30% parallax, dimming). The scan
   modal → result `router.replace` is shown as a push (**inferred**).
7. **Hairlines** render at 0.5 pt instead of the device's 1 physical pixel.
8. **Scroll:** scroll positions are scripted, so there is no rubber-banding or scroll indicators.
9. **Text input carets** and the iOS keyboard are not drawn (the flow never shows the keyboard).
10. **Not replicated:** home, AI consent sheet, paywall, Room sweep, Buy or pass, Ledger.
