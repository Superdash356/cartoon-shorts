#!/usr/bin/env python3
"""Once-only ledger for links. Stores fingerprints only (the repo is public).
links.py LEDGER new  URL...            prints the URLs never used before, one per line (repeats in the list dropped)
links.py LEDGER seen VIDEO_FP          exit 0 if this video (fingerprint from fetch_links.sh) was already used
links.py LEDGER add  URL VIDEO_FP|- STATUS PLATFORM   STATUS: posted | failed | rejected"""
import datetime, hashlib, json, os, re, sys
from urllib.parse import urlparse

def norm(u):
    p = urlparse(u.strip()); host = re.sub(r"^(www|m)\.", "", p.netloc.lower())
    m = re.search(r"/(?:video|photo|reel|reels|p|tv)/([\w-]+)", p.path)
    return f"{host}:{m.group(1)}" if m else host + p.path.rstrip("/")
fp = lambda u: hashlib.sha256(norm(u).encode()).hexdigest()[:20]

led, cmd, *a = sys.argv[1:]
L = json.load(open(led)) if os.path.exists(led) else []
used = {x["link"] for x in L}
if cmd == "new":
    for u in a:
        if fp(u) not in used: used.add(fp(u)); print(u)
elif cmd == "seen":
    sys.exit(0 if any(x["video"] == a[0] for x in L) else 1)
elif cmd == "add":
    L.append({"link": fp(a[0]), "video": a[1], "status": a[2], "platform": a[3], "date": str(datetime.date.today())})
    json.dump(L, open(led, "w"), indent=0)
