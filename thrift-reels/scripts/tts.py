#!/usr/bin/env python3
"""Mia's voice on the server: Google Cloud Text-to-Speech, Gemini-TTS, voice Leda.

  tts.py VOICE.json OUT_DIR
VOICE.json: {"text": "...script...", "style": "optional style prompt (default: Mia)",
             "voice": "Leda", "model": "optional model id"}
Writes OUT_DIR/full.wav (24 kHz mono) and OUT_DIR/pauses.json ([[start,end], ...] silences >=0.18s)
so the edit can be timed to the voice.

Key: env GOOGLE_TTS_KEY (a Google Cloud API key restricted to the Cloud Text-to-Speech API;
billed to the project's Cloud credits). Never write the key into a file or log.
Expressive tags use square brackets for Cloud Gemini-TTS: [laughing] [sigh] [whispering] [gasp] [short pause].
"""
import base64, json, os, re, subprocess, sys, urllib.error, urllib.request

MIA_STYLE = ("Read this as a 21-year-old American Gen Z girl filming a thrift haul on her phone, talking to "
             "her best friend. Genuinely shocked and giddy, fast and casual, big natural ups and downs in pitch, "
             "little breathy laughs, slight vocal fry at line ends, flat and unimpressed on any skip item, "
             "whispers the big reveal then gets loud and excited. Not a narrator, not polished.")
MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-pro-tts", "gemini-2.5-flash-tts"]
URL = "https://texttospeech.googleapis.com/v1/text:synthesize"


def synth(text, style, voice, model, key):
    body = {"input": {"prompt": style, "text": text},
            "voice": {"languageCode": "en-US", "name": voice, "modelName": model},
            "audioConfig": {"audioEncoding": "LINEAR16", "sampleRateHertz": 24000}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "X-Goog-Api-Key": key})
    with urllib.request.urlopen(req, timeout=180) as r:
        return base64.b64decode(json.load(r)["audioContent"])


def pauses(wav):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "silencedetect=n=-35dB:d=0.18", "-f", "null", "-"],
                       capture_output=True, text=True)
    s = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    e = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [[round(a, 2), round(b, 2)] for a, b in zip(s, e)]


def main():
    cfg = json.load(open(sys.argv[1]))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    key = os.environ.get("GOOGLE_TTS_KEY")
    if not key:
        sys.exit("GOOGLE_TTS_KEY is not set")
    models = [cfg["model"]] if cfg.get("model") else MODELS
    last = None
    for m in models:
        try:
            audio = synth(cfg["text"], cfg.get("style", MIA_STYLE), cfg.get("voice", "Leda"), m, key)
            break
        except urllib.error.HTTPError as e:
            last = f"{m}: HTTP {e.code} {e.read()[:300].decode(errors='ignore')}"
            print("…", last)
    else:
        sys.exit(f"TTS failed. {last}")
    wav = os.path.join(out, "full.wav")
    # LINEAR16 comes back as a WAV with header; normalise through ffmpeg to be safe
    raw = os.path.join(out, "_raw.wav")
    open(raw, "wb").write(audio)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ar", "24000", "-ac", "1", wav], check=True)
    os.remove(raw)
    p = pauses(wav)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                               capture_output=True, text=True).stdout)
    json.dump({"model": m, "duration": round(dur, 2), "pauses": p}, open(os.path.join(out, "pauses.json"), "w"), indent=1)
    print(f"✓ {wav} {dur:.1f}s via {m}, {len(p)} pauses")


if __name__ == "__main__":
    main()
