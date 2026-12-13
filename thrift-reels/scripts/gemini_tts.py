#!/usr/bin/env python3
"""Mia's voice through the Gemini API (works from the Claude workspace; no PC, no browser).

  gemini_tts.py VOICE.json OUT_DIR
VOICE.json: {"text": "...", "style": optional, "voice": "Leda", "model": optional}
Writes OUT_DIR/full.wav (24 kHz mono) + OUT_DIR/pauses.json.
Key: env GEMINI_KEY (an AI Studio key, aistudio.google.com/apikey). Never write it into a file or log.
Tags in the text like AI Studio: <gasp> <laugh> <sigh> <whisper>.
"""
import base64, json, os, re, subprocess, sys, urllib.error, urllib.request

MIA_STYLE = ("Read this as a 21-year-old American Gen Z girl filming a thrift haul on her phone, talking to her best "
             "friend. Genuinely shocked and giddy, fast and casual, big natural ups and downs in pitch, little breathy "
             "laughs, slight vocal fry at line ends, teasing and suspenseful before reveals, whispers right before the "
             "big reveal then gets loud and excited. Not a narrator, not polished. Start talking immediately")
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"]


def synth(text, style, voice, model, key):
    prompt = ("# DIRECTOR'S NOTES (do not read these aloud)\n"
              f"Style: {style}\n"
              "Speak ONLY the transcript below, word for word, nothing else.\n\n"
              f"# TRANSCRIPT\n{text}")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=300) as r:
        part = json.load(r)["candidates"][0]["content"]["parts"][0]["inlineData"]
    rate = int(re.search(r"rate=(\d+)", part.get("mimeType", "")).group(1)) if "rate=" in part.get("mimeType", "") else 24000
    return base64.b64decode(part["data"]), rate


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    key = os.environ.get("GEMINI_KEY")
    if not key:
        sys.exit("GEMINI_KEY is not set")
    last = None
    for m in ([cfg["model"]] if cfg.get("model") else MODELS):
        try:
            pcm, rate = synth(cfg["text"], cfg.get("style", MIA_STYLE), cfg.get("voice", "Leda"), m, key)
            break
        except urllib.error.HTTPError as e:
            last = f"{m}: HTTP {e.code} {e.read()[:300].decode(errors='ignore')}"
            print("…", last)
    else:
        sys.exit(f"TTS failed. {last}")
    raw = os.path.join(out, "_raw.pcm")
    open(raw, "wb").write(pcm)
    wav = os.path.join(out, "full.wav")
    # trim leading/trailing silence so the voice starts at frame 0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", raw,
                    "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                           "silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                    "-ar", "24000", wav], check=True)
    os.remove(raw)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=n=-35dB:d=0.15", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                               capture_output=True, text=True).stdout)
    json.dump({"model": m, "duration": round(dur, 2), "pauses": [[round(a, 2), round(b, 2)] for a, b in zip(s, e)]},
              open(os.path.join(out, "pauses.json"), "w"), indent=1)
    print(f"✓ {wav} {dur:.1f}s via {m}")


if __name__ == "__main__":
    main()
