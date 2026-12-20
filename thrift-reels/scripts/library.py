#!/usr/bin/env python3
"""Clip library + usage ledger. Guarantees no second of footage is used in two reels.

library.json lives on the user's PC (E:\\Claude Content Studio\\library\\library.json);
stage it in at the start of a run and commit it back at the end.

  library.py LIB add ANALYSIS_DIR             register analysed clips (keeps existing notes)
  library.py LIB note CLIP_ID NOTES.json      store Claude's notes for a clip (see SKILL.md schema)
  library.py LIB reserve REEL_ID CLIP_ID T0 T1 [CLIP_ID T0 T1 ...]
                                               mark segments used; fails if any overlaps a used one
  library.py LIB release REEL_ID               drop a reel's reservations (when re-cutting it)
  library.py LIB free [CLIP_ID]               unused seconds per clip (>=0.5s windows)
  library.py LIB report                        clips, items, notes status, used/free seconds, reels
"""
import json, os, sys, datetime

PAD = 0.15  # seconds of slack around used segments so trims never touch


def load(p):
    if os.path.exists(p):
        return json.load(open(p))
    return {"schema": "thrift-library/1", "clips": {}, "reels": {}}


def save(p, lib):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    tmp = p + ".tmp"
    json.dump(lib, open(tmp, "w"), indent=1)
    os.replace(tmp, p)


def free_windows(clip):
    used = sorted((u["t0"] - PAD, u["t1"] + PAD) for u in clip.get("used", []))
    out, cur = [], 0.0
    for a, b in used:
        if a - cur >= 0.5:
            out.append([round(cur, 2), round(a, 2)])
        cur = max(cur, b)
    if clip["duration"] - cur >= 0.5:
        out.append([round(cur, 2), round(clip["duration"], 2)])
    return out


def main():
    p, cmd, *a = sys.argv[1:]
    lib = load(p)
    C = lib["clips"]
    if cmd == "add":
        an = json.load(open(os.path.join(a[0], "analysis.json")))
        for s in an:
            c = C.setdefault(s["clip_id"], {"used": [], "notes": None,
                                            "added": datetime.date.today().isoformat()})
            c.update({"file": s["file"], "duration": s["duration"], "size": [s["width"], s["height"]],
                      "steady_windows": s["steady_windows"], "hard_cuts": s["hard_cuts"],
                      "burned_text": s.get("burned_text", []),
                      "analysis_dir": os.path.join(os.path.abspath(a[0]), s["clip_id"])})
        save(p, lib)
        print(f"{len(an)} clips registered; library has {len(C)}")
    elif cmd == "note":
        C[a[0]]["notes"] = json.load(open(a[1]))
        save(p, lib)
        print("noted", a[0])
    elif cmd == "reserve":
        reel, segs = a[0], a[1:]
        assert len(segs) % 3 == 0, "give CLIP_ID T0 T1 triples"
        trip = [(segs[i], float(segs[i + 1]), float(segs[i + 2])) for i in range(0, len(segs), 3)]
        for cid, t0, t1 in trip:  # check everything first, then write
            c = C[cid]
            if c.get("status") in ("reference", "bad") or (c.get("status") == "retired" and not any(u["reel"] == reel for u in c["used"])):
                sys.exit(f"{cid} is {c['status']}: use its idea or memes, never its footage")
            if c.get("one_use") and any(u["reel"] != reel for u in c["used"]):
                sys.exit(f"{cid} is a downloaded video and was already used in a reel")
            if t1 > c["duration"] + 0.05 or t0 < 0 or t1 <= t0:
                sys.exit(f"bad range {cid} {t0}-{t1} (duration {c['duration']})")
            for u in c["used"]:
                if t0 < u["t1"] + PAD and t1 > u["t0"] - PAD:
                    sys.exit(f"OVERLAP: {cid} {t0}-{t1} already used {u['t0']}-{u['t1']} in {u['reel']}")
            others = [(x, y) for c2, x, y in trip if c2 == cid and (x, y) != (t0, t1)]
            for x, y in others:
                if t0 < y and t1 > x:
                    sys.exit(f"OVERLAP inside this reel: {cid} {t0}-{t1} vs {x}-{y}")
        for cid, t0, t1 in trip:
            C[cid]["used"].append({"reel": reel, "t0": t0, "t1": t1})
            if C[cid].get("one_use"):  # downloaded videos: footage goes into one story, then only its idea/memes
                C[cid]["status"] = "retired"
        lib["reels"][reel] = {"date": datetime.date.today().isoformat(),
                              "segments": [[c, t0, t1] for c, t0, t1 in trip]}
        save(p, lib)
        print(f"reserved {len(trip)} segments for {reel}")
    elif cmd == "release":
        for c in C.values():
            c["used"] = [u for u in c["used"] if u["reel"] != a[0]]
        lib["reels"].pop(a[0], None)
        save(p, lib)
        print("released", a[0])
    elif cmd == "free":
        for cid, c in C.items():
            if a and cid != a[0]:
                continue
            item = (c.get("notes") or {}).get("item", "?")
            print(f"{cid} [{item}] free: {free_windows(c)}")
    elif cmd == "report":
        tot = sum(c["duration"] for c in C.values())
        used = sum(u["t1"] - u["t0"] for c in C.values() for u in c["used"])
        print(f"clips {len(C)}  footage {tot:.0f}s  used {used:.0f}s  reels {len(lib['reels'])}")
        for cid, c in C.items():
            n = c.get("notes") or {}
            fw = sum(b - x for x, b in free_windows(c))
            print(f" - {cid}: {n.get('item', '(not watched yet)')} | {n.get('verdict', '')} | free {fw:.1f}s")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
