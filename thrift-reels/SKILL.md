---
name: thrift-reels
description: Turn real thrift-store clips (uploaded in chat or in E:\Claude Content Studio\library\inbox) into curiosity-driven Scan For Worth reels for @miafinds.it - watch every clip, cover captions, native lens reveal, Mia voice, render. Use for "make reels", "thrift reels", new clips.
---

# Thrift reels for Scan For Worth (v3: retention-first)

Real footage (a friend's thrift-store clips, hands only) → funnel reels that sell the iOS app
**Scan For Worth: Worth Estimate** (apps.apple.com/us/app/scan-for-worth-worth-estimate/id6756079295)
on Instagram persona **@miafinds.it** (Mia Collins, labelled AI creator, US audience).

When the user calls this skill with clips, start immediately. Don't ask what to do.
Read `references/formats.md` (curiosity + retention rules) and `references/meme_style.md` (current best style) before planning and `references/voice.md` before the voice step.
Footage with a burned-in caption (other creators' reels): cover it with ONE fixed plate in the same central spot on every shot (same box, same `max_size`), and never zoom, punch, shake or refocus those shots, because that moves the old text out from under the plate. If a shot only works zoomed, or shows other readable text or signs in the background, leave it out.
Price result: when the old caption sits low, use a compact `card_box` result card in the caption spot (lens keys `card_box`, `scan_box` on the item, `pill_top`), never a tall bottom sheet that covers the item; the scanner must stay visible on the item before the reveal.
Scan = photo snap: shutter flash + click, the frame freezes into a photo card, the scanner runs on that still (lens
`snap_at` on a sharp, centred frame of the item; default on). Never show the scanner over moving video.
**Default since 24 Dec 2026: no voiceover** (the user's choice). `"voice": []`, the captions carry the story, each caption stays up at least 0.7 s, and `scripts/make_bed.py` makes an original music bed under the SFX. Add a voice only when the user asks.
**Ending (from the angel reel's retention: flat at about 50% to 0:13, then 33% at 0:14 and under 10% by 0:17):** viewers leave once the price is out, so the price reveal is the last shot. Tease with "guess what it's worth…", show the app name in the scan pill (`scan_label: "Scan For Worth"`), bring the banner and "Scan For Worth · free to try" in at the same moment as the price, and end about 2 s later. No meme, extra line or separate download section after the reveal. Aim for 12-15 s in total.
**Links instead of files:** `scripts/fetch_links.sh OUTDIR URL...` (run in the cartoon-shorts clone) downloads public TikTok/Instagram links through GitHub Actions in about 2 minutes. The handover is encrypted to `dl/cert.pem`; if `~/.secrets/dl_key.pem` is missing, make a new key pair and commit the new cert. TikTok link = Instagram reel, Instagram link = TikTok reel. A linked video gives footage to one story only. If a link fails, ask the user for the file.
Reaction cutaways = real memes from `brand/memes/` (`type: "meme"` segments, always with a caption). Never emoji stickers.

## 0. Setup (each new workspace)
```bash
SK=<this skill dir>; bash $SK/scripts/setup.sh   # prints exports: run them
export CHROME_PATH=... SFW_KIT=...               # from setup output
W=~/thrift-work; mkdir -p $W/{clips,analysis,reels}
```
Make a task list: setup → analyse → plan (approval) → assets → voice → render → QA → deliver.

## 1. Collect clips + library
- Chat uploads: video files under /mnt/user-data/uploads/. Copy (never move) into $W/clips/.
- PC folder, if the device bridge is connected: `E:\Claude Content Studio\library\inbox\` (list with
  device_list_dir, stage with device_stage_files, ≤50 files/call). A `notes.txt` from the filmer
  (file | item | price | bought) may sit beside them. Read it.
- Library ledger: stage `E:\Claude Content Studio\library\library.json` if it exists and copy to
  $W/library.json. It holds earlier clips' notes and every second already used. Without the bridge, start a
  new one and send it back with the reels.

## 2. Watch every clip properly
```bash
python3 $SK/scripts/analyze_clips.py $W/analysis $W/clips
python3 $SK/scripts/library.py $W/library.json add $W/analysis
```
Then **Read every contact sheet of every clip** (`analysis/<id>/sheet_*.jpg`, a frame every 0.5s with
timestamps) and look at `frames/sNNN.jpg` full stills where detail matters (tags, brand marks, damage).
Use stats.json for steady windows, hard cuts and `burned_text` (caption boxes to cover with plates). For each clip write notes JSON and store it:
`python3 $SK/scripts/library.py $W/library.json note <clip_id> notes.json`
```json
{"item":"Fire-King jadeite mixing bowl","material":"milk glass","verdict":"keep|skip|maybe",
 "est_value":[45,85],"tag_price":3.99,"shots":[{"t0":0.0,"t1":2.1,"type":"reach|hold|tag|aisle|cart|reveal",
 "desc":"hand grabs bowl from low shelf","quality":"great|ok|bad"}],
 "lighting":"cool fluorescent","energy":"slow|fast","unusable":["4.2-5.0 shaky","face at 6s"],
 "hook_ideas":["curiosity: what is THIS doing at Goodwill"],"best_formats":["value-reveal","keep-skip"]}
```
Never use segments with faces, other people's text or logos, or heavy shake.

## 2b. Reference reels (when the user sends examples)
`GEMINI_KEY=... python3 $SK/scripts/gemini_video_notes.py ref.mp4 notes.md` gives a timestamped breakdown
(transcript, SFX, memes, cuts, story) because Gemini hears audio. Read it next to the contact sheets.

## 3. Plan reels, then get approval
Group items into reels using the format menu in references/formats.md. Fit format and hook to what
the footage shows. Rotate formats. Show only the app features that fit that format. Choose the platform by item
(or none). Mixing segments from different clips is encouraged when light and colour match.
Check free footage first (`library.py ... free`).
Send the plan with SendUserMessage as a short table per reel: format, hook text, items + values,
footage segments, app screens, platform, script draft. **Wait for approval** when the user is present
(they asked for approval at this step). If unattended, take the best plan and say so at the top.

## 4. Assets per item
- Photo: a sharp still from `frames/` (or ffmpeg at a chosen t) → `<item>.jpg` in the reel folder.
- `<item>.json`: copy `references/result_example.json` and rewrite `item` + `listing` for this item.
  Claude writes the appraisal. Keep values realistic for US sold prices (WebSearch comps when unsure).
  Use the filmer's tag price. Duds get demand "slow", grade C/D and low values. Set `ui.status_time`
  to a plausible time, `listing.platform` + top `platform` to the chosen platform, `photo` to the jpg.
- Do NOT use the studio-photo screen, full-screen app screens, phone mockups or the App Store banner
  (retention data: they read as an ad). The scan is a `"lens"` overlay on the real footage (see formats.md).
  `screens.py` stays only for a user who explicitly asks for app screens.
- Item json/appraisal still matters: the lens sheet's value, name and sub line come from it.

## 5. Voice (Gemini API from the workspace: default, no PC)
Write the script into `voice.json` {"text": ...} using the references/voice.md rules. It must fit the cut: about 2.3 words/s,
hook line first, the number on the reveal. Then:
`GEMINI_KEY=<key> python3 $SK/scripts/gemini_tts.py voice.json vo/` → vo/full.wav (leading/trailing silence
trimmed) + vo/pauses.json. Model gemini-3.8-flash-tts, voice Leda, Mia style as director's notes.
- The key is an AI Studio key (aistudio.google.com/apikey). Ask the user for it if not given in this chat.
  Keep it in ~/.secrets only. Never write it into any file, spec, commit or log.
- Time the edit to the voice: map each phrase to the pauses, then set segment durations so every
  lens reveal_at lands on the spoken number.
- Fallbacks: GitHub workflow "Thrift voice (Mia)" (secret GOOGLE_TTS_KEY, Cloud TTS) or AI Studio in the
  browser (references/voice.md; the user clicks Save).

## 6. Build + render
1. Reserve footage (fails on any reuse):
   `python3 $SK/scripts/library.py $W/library.json reserve <reel_id> <clip_id> t0 t1 ...`
   Reserve the source range each segment reads: start → start + dur×speed.
2. Write `spec.json` in the reel folder (see references/spec_example.json):
   - segments: `clip` {src,start,dur,speed,zoom,src_dur (max seconds of source to read; with speed<1
       always set it to the shot's length so it never runs into the next scene, last frame holds),
       plate: {box,text,t0?,t1?} covers a burned-in caption exactly (box from stats burned_text),
       lens: {name,value,sub,sheet_at,hidden|reveal_at,banner (payoff lens only),sfx_db} native scan
       overlay (brackets + sweeping line) + white estimate sheet; cha-ching auto on reveals} | `screen` (legacy app screens, only on request)
   - texts: hook {style "box", y 0.14, from 0.0} (or a plate when the clip has a caption there) and CTA
     {style "red", y 0.62 when a sheet is up / 0.80 otherwise, "Used Scan For Worth to scan (link in bio)",
     last 3s only}
   - voice [{file, t, caption:false}], ambience_db -16, voice_db 3, optional captions [[text,t0,t1]]
   - `src` may be absolute paths into $W/clips (mixing clips).
3. `python3 $SK/scripts/compose.py spec.json "<reel_id>.mp4"`. Each render takes about a minute.

### 6b. Render on GitHub instead (user asks, or the clips are Google Drive links)
Repo `Superdash356/cartoon-shorts` (public) has the skill at `thrift-reels/` and the workflow
`.github/workflows/thrift-render.yml`. Attach the repo with add_repo (push access), clone it, then:
- Make `thrift-jobs/<reel_id>/` with `job.json` (see `thrift-reels/examples/job_example.json`),
  spec.json (clip srcs `clips/<name>.mp4`, screen srcs `screens/<prefix>_<item>.png|mp4`), the item
  jsons + photos, `vo/full.wav`, and caption.txt.
- `job.json.clips` maps names to **Google Drive share links** ("Anyone with the link") or URLs.
  **Never commit footage to the repo**: it is public and the clips are the filmer's.
- Commit on a branch, merge or push to main. Pushing a job.json triggers the workflow, which
  renders and publishes release `thrift-<reel_id>` (opens in the GitHub app). It also sends the
  reel to Telegram when repo secrets TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID are set.
  Manual run: Actions → "Render thrift reel" → Run workflow (job blank = all unreleased jobs).
- Local dry run of the same job: `python3 $SK/scripts/run_job.py thrift-jobs/<reel_id>`.
Clips uploaded straight into the chat render faster in the workspace (step 6). Use this route only
when asked or when footage already lives on Drive.

## 7. QA (always)
`python3 $SK/scripts/qa_strip.py reel.mp4 qa.jpg t1 t2 ...` (one still per segment midpoint), Read it, and look:
frame 0 has motion + hook, lens sheets readable, no burned-in caption showing, red box only in the
last 3s, no repeated footage, no faces. Run the formats.md checklist.
Check that each spoken price lands on its result screen and that the total runs 9–26s. Fix and re-render.

## 8. Deliver
- Ask the user for the Instagram retention graph after posting; log it in references/retention_log.md.
- Caption file per reel, written for a US audience, one block per platform:
  Instagram: line 1 `App name is 'Scan For Worth' 🔍`, then one curiosity line with US search words (Goodwill,
  thrift flip, thrift store, flea market, resale, reseller, side hustle) ending in a question, then 5–6 hashtags.
  TikTok: one keyword-rich title line (TikTok search reads it) with "app is Scan For Worth", then 4–5 hashtags
  incl. #thrifttok. Pinned comment: "app is Scan For Worth, link in bio 🔍". Never promise more than the reveal shows.
  (#thrifting #goodwillfinds #thrifthaul #resell #thriftflip …). Mention: add trending audio in Instagram.
- Bridge connected: write reels + captions to `E:\Claude Content Studio\renders\<YYYY-MM-DD>\` and
  write library.json back (stage it first, commit with its mtime). Otherwise SendUserFile.
- Also send each reel with SendUserFile so it plays on the phone.
- Reply: one line per reel (format · hook · length) and footage left in the library.

## Gotchas
- Footage that is a posted reel (burned-in text, music): mute it (ambience_db -60) and cover every
  caption with a plate (never blur). Ask the filmer for raw files next time.
- Keep the red CTA above a visible lens sheet (y 0.62) so they don't overlap.
- render.mjs: always `--workers 1` (2 workers hang); screens.py already does this.
- Use the system Chrome (CHROME_PATH). Playwright's browser CDN is blocked.
- Clips without an audio stream: compose.py expects audio; add one with
  `ffmpeg -i in.mp4 -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac out.mp4`.
- Rotated phone videos: analyze_clips reports width/height after rotation. compose's scale/crop
  fills 1080x1920. Landscape clips get a centre crop, so check framing.
- Keep any API key out of every file.

## Daily automatic run
When a scheduled task asks for the daily run, follow `references/daily_run.md`.
