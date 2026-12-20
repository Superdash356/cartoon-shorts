#!/usr/bin/env python3
"""Ask Gemini to break down a reference reel (it hears the audio): transcript, SFX, memes, cuts.
usage: gemini_video_notes.py VIDEO.mp4 OUT.md   (env GEMINI_KEY; video <= ~18 MB inline)"""
import base64, json, os, sys, urllib.request

PROMPT = """You are analysing a short-form vertical video (TikTok/Reels) so an editor can copy what makes it engaging.
Give a precise, timestamped breakdown (mm:ss.s):
1. FULL TRANSCRIPT of all speech with timestamps, and describe the voice (gender, age, energy, delivery, comedic timing).
2. EVERY sound effect and music cue with timestamp (e.g. vine boom, record scratch, cash register, whoosh, laugh track, meme audio clip) and what moment it punctuates.
3. EVERY meme insert / reaction clip / image / sticker / zoom-punch / freeze-frame with timestamp and what it is.
4. On-screen text with timestamps.
5. Cut list: timestamp of each cut and shot description; average shot length.
6. Story structure: hook (first 2s) -> setup -> twists -> payoff -> ending/CTA. Why would a viewer keep watching?
7. The 5 most transferable techniques for a thrift reel that promotes a resale-value scanner app.
Be concrete. No filler."""


def main():
    vid, out = sys.argv[1], sys.argv[2]
    data = base64.b64encode(open(vid, "rb").read()).decode()
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "video/mp4", "data": data}}, {"text": PROMPT}]}],
            "generationConfig": {"temperature": 0.2}}
    import time
    for model in ["gemini-3.8-flash", "gemini-3.5-flash-lite"] * 3:  # busy (503) is common: cycle with backoff
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                     data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_KEY"]})
        try:
            with urllib.request.urlopen(req, timeout=420) as r:
                txt = json.load(r)["candidates"][0]["content"]["parts"][0]["text"]
            open(out, "w").write(f"<!-- {model} -->\n" + txt)
            print("✓", out, model)
            return
        except urllib.error.HTTPError as e:
            print("…", model, e.code, e.read()[:200])
            time.sleep(20)
        except (TimeoutError, OSError) as e:
            print("…", model, "timeout/network", e)
    sys.exit("all models failed")


if __name__ == "__main__":
    main()
