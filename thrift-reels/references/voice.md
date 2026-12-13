# Mia's voice (free, expressive)

Persona: Mia Collins (@miafinds.it), AI creator persona, US Gen Z thrifter. Faceless.

## Engine
Default: Gemini API from the workspace (scripts/gemini_tts.py, env GEMINI_KEY). Secondary: Cloud TTS on GitHub (tts.py).
The AI Studio browser steps below are the fallback.

### Fallback: AI Studio
Google AI Studio → Generate speech (aistudio.google.com/generate-speech), model Gemini 3.8 Flash TTS,
free with the user's Google login (account heropubgpro@gmail.com). Voice **Leda** (Youthful, Higher pitch).
Kokoro/other local TTS was rejected as flat. Do not use paid Voice Design.

Steps in the built-in browser:
1. Create new dialog → Speaker 1 → search "Leda" → select → close.
2. Style → custom box → paste the style below → Enter. Click away.
3. Click the text box, type the script (tags allowed: <gasp> <laugh> <sigh> <whisper>), Ctrl+Enter.
4. Download icon next to the player → user clicks Save (Downloads) → device_stage_files the
   "Generated Audio … .wav" → copy into the reel folder as vo/full.wav.
If the Gemini API key works (Generative Language API enabled), the same model + style can be called
directly instead; the key is never written into any file.

Style text:
> 21-year-old American Gen Z girl filming a thrift haul on her phone, talking to her best friend.
> Genuinely shocked and giddy, fast and casual, big natural ups and downs in pitch, little breathy
> laughs, slight vocal fry at line ends, flat and unimpressed on any skip item, whispers the big
> reveal then gets loud and excited. Not a narrator, not polished.
(Adjust only the emotional beats to the footage: e.g. calm and cozy for a slow glow-up.)

## Script rules
- 2.2–2.6 spoken words per second of reel. Write numbers as words ("two hundred and sixty dollars").
- Never say the app name. Say "the app" or nothing.
- Build the open loop: hook question → tease ("wait for the last one") → reveal at the end; last line loops into the hook.
- One reaction tag per item at most ([gasp] [laughing] [whispering] for Cloud TTS; <gasp> <laugh> in AI Studio). Short sentences, fragments ok ("Two bucks. Leave it.").
- Values spoken must match the result screen on screen at that moment.
- After download: `ffmpeg -i vo/full.wav -af silencedetect=n=-35dB:d=0.18 -f null -` → use the
  pause boundaries to time segments so each price line lands on its result screen.
