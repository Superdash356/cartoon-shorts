#!/usr/bin/env python3
"""Rough phrase timings for a voiceover: Gemini listens and returns each phrase's start/end, then each boundary
is snapped to the nearest silence in pauses.json. usage: gemini_align.py VO_DIR  -> VO_DIR/phrases.json"""
import base64, json, os, sys, time, urllib.request, urllib.error

d = sys.argv[1]
pz = json.load(open(os.path.join(d, "pauses.json")))
audio = base64.b64encode(open(os.path.join(d, "full.wav"), "rb").read()).decode()
prompt = ("Transcribe this voiceover and split it into short phrases (a sentence or a clause, 1-8 words). "
          "Return only JSON: a list of {\"text\": str, \"start\": seconds, \"end\": seconds} with times accurate to 0.1 s.")
body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": audio}}, {"text": prompt}]}],
        "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}
for model in ["gemini-3.8-flash", "gemini-3.5-flash-lite"] * 3:
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"]})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            ph = json.loads(json.load(r)["candidates"][0]["content"]["parts"][0]["text"])
        break
    except urllib.error.HTTPError as e:
        print("…", model, e.code); time.sleep(15)
    except (ValueError, KeyError, OSError) as e:  # broken JSON or a timeout: just ask again
        print("…", model, type(e).__name__); time.sleep(3)
else:
    sys.exit("align failed")
mids = [(a + b) / 2 for a, b in pz["pauses"]]
def snap(t):
    m = min(mids, key=lambda x: abs(x - t), default=t)
    return round(m, 2) if abs(m - t) < 0.45 else round(t, 2)
for p in ph:
    p["start"], p["end"] = snap(p["start"]), snap(p["end"])
json.dump(ph, open(os.path.join(d, "phrases.json"), "w"), indent=1)
for p in ph:
    print(f"{p['start']:6.2f}-{p['end']:6.2f}  {p['text']}")
