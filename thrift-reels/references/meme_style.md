# Meme-glow-up style (v4) — from 4 viral thrift reels (Value Village/GTA 6 series, lost-media vinyl)

What those reels do (Gemini breakdowns, Dec 2026):
- Deadpan male narrator, very few words, joke rhythm: setup → price → reaction. "bones" slang ("20 bones").
- A reaction every 1–2 s: black-and-white deep-fried freeze/zoom, giant emoji, snap zoom onto the price tag.
- SFX on every beat: whoosh on cuts, vine boom on the price, record scratch on the reaction, gross buzz on the flaw,
  phonk beat drop on the payoff, cha-ching on the money.
- Story: pain point (thrift overpricing / "is this junk?") → inspect the flaw → the app settles it → celebration joke.
  Topical anchors work (GTA 6 money, "Lucia we eating good tonight").
- Captions: white bold with black outline (style "caption"), no boxes. CTA only at the end.
- Avg shot ≈ 1.8–2.3 s; montage cuts 0.35–0.45 s.
We do NOT use real people's meme clips/photos (copyright + likeness). Our meme layer = our own footage made
meme-like (deepfry/shake/punch) + Noto emoji stickers (Apache-2.0) + synthesized SFX (brand/sfx).

## Template (22 s, teapot example in examples/spec_meme_glowup.json)
| beat | footage | fx | sfx | caption | voice |
|---|---|---|---|---|---|
| 0–1 | item on shelf | punch 0.35 | whoosh | pain-point line w/ price | "Goodwill wants twenty bones for this crusty teapot." |
| 1–4 | lift + flaw close-up | zoom 1.9 + focus | whoosh | (same) | |
| 4–5.5 | price tag | zoom 2.2 + focus on tag + punch 0.5 | vine_boom | "$20.00 💀" | "Twenty." |
| 5.5–7 | freeze frame | deepfry + shake + emoji sticker | record_scratch | joke ("literally haunted") | joke |
| 7–10.5 | item | lens scan → sheet "$???" hidden | gross_buzz + 🤢 | "not like this" | "yeah, not like this." |
| 10.5–14.5 | process montage, 10 × 0.38 s | — | impact + phonk_loop (-15 dB) + whoosh per cut | "glow up time ✨" | "Okay. Glow up time." |
| 14.5–17 | finished item | lens reveal + banner + 🤑 | cha-ching (auto) | — | "Scan it again… ninety dollars?!" |
| 17–19.5 | ironic use | sticker | — | deadpan joke | "Anyway, I'm making tea in it." |
| 19.5–22.6 | hold | banner_at 0 | ding | red: "Download Scan For Worth · free to try 🔍" | "Scan your thrift finds with Scan For Worth. It's free to try." |

Voice: gemini_tts.py with {"voice": "Zubenelgenubi", "style": "a dry, deadpan 24-year-old American guy filming a thrift
TikTok, unimpressed and sarcastic, short pauses for comedic timing, then genuinely shocked and hyped at the price reveal"}.
Female Mia (Leda) stays for the price-verdict format.

## Spec keys added for this style (compose.py, clip segments)
- `punch`: extra zoom snapping back in 0.18 s. `zoom` + `focus:[fx,fy]` zooms toward a point (e.g. the tag).
- `deepfry: true` B&W crushed meme look. `shake: px`. `src_dur: 0.04` = freeze frame.
- `stickers: [{emoji:"1F47B", x, y, size, rot, t0, t1}]` (PNG from brand/emoji_big; add more with make_emoji.py).
- `banner_at: t` App Store banner on a plain clip (end card). Spec-level `sfx: [{file, t, db}]`.
- Emoji ZWJ sequences (😮‍💨, 🏃‍♂️) don't render inside captions: use them as stickers or pick a single emoji.

## Real meme library (v5) — use these, not emoji stickers
The user rejected emoji stickers as "cheap". Reaction cutaways now come from `brand/memes/` (18 real meme inserts
cut from the reference reels, captions inpainted out, original meme audio kept). Index: `brand/memes/memes.json`
(id, duration, mood tags, `use`, `real_person`, `caption_boxes`). Contact sheet: run `scripts/make_meme_library.py`.

Spec: `{"type": "meme", "meme": "speed_hands_mouth", "dur": 1.0, "start": 0.3, "caption": "NINETY DOLLARS?! 😭"}`
- ALWAYS give a `caption`: it sits exactly where the meme's own caption was (TikTok-native white text, dark outline),
  and it hides any inpainting residue. Style override: `caption_style: "bar"` (black strip) — avoid over faces.
- Meme audio is boosted +11 dB over the quiet ambience (`audio_db` to change). Add an impact / vine boom / record
  scratch on the cut in.
- 0.6–1.2 s per meme. One meme per beat: price-shock → shock meme, gross/flaw → nose_pinch / beanie_what,
  reveal → speed_hands_mouth / durag_shocked, win → gosling_water / speed_dance / usher_dance, ending question → hold_up_woman.
- Swap a slice of an existing shot for the meme so the total length (and voice sync) stays the same.
- Never reuse the same meme twice in a reel; rotate across reels (log in library.json notes).
- Adding memes: put new reference reels in refs/, find cuts with `ffmpeg -vf scdet`, add entries to a manifest,
  `make_meme_library.py manifest.json brand/memes`, then `clean_meme.py` each file with its caption box.

Risk note: 16 of 18 show real people (celebrities/streamers) from copyrighted footage (`real_person: true`). In a paid
app promo this can bring copyright claims or likeness complaints; memes on TikTok/IG are widely tolerated but not safe.
`hollow_emoji` and `creepy_eyes` are the two without a real person.
The meme files are NOT committed to the public GitHub repo (same rule as footage); they ship in the .skill package.
