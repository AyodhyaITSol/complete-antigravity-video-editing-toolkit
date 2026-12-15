#!/usr/bin/env python3
"""Turn an approved story.json into the script.json that the voice tools read (examples/script.example.json format).

Usage: python tools/story_to_script.py story.json --out script.json [--pace 1.1] [--punch-pace 1.08]

Per line it writes {tts, show, pace, pause, role}. 'tts' is the text spoken (respell hard words here), 'show' is
the on-screen caption text. Pauses (ms AFTER the line) follow the house recipe unless the line sets its own:
250 between lines, 290 after the hook and before the outro, 500 before the CTA, 0 after the last line.
Pure standard library."""
import argparse, json

ap = argparse.ArgumentParser()
ap.add_argument("story")
ap.add_argument("--out", default="script.json")
ap.add_argument("--pace", type=float, default=1.1)
ap.add_argument("--punch-pace", type=float, default=1.08)
a = ap.parse_args()
S = json.load(open(a.story, encoding="utf-8"))
L = S["script"]
out = []
for i, l in enumerate(L):
    role = l.get("role") or ("hook" if i == 0 else "cta" if i == len(L) - 1 and S.get("last_line_is_cta") else "body")
    nxt = L[i + 1].get("role") if i + 1 < len(L) else None
    if i == len(L) - 1:
        pause = 0
    elif nxt == "cta":
        pause = 500
    elif role == "hook" or nxt == "outro":
        pause = 290
    else:
        pause = 250
    out.append({
        "tts": l.get("tts") or l["text"],
        "show": l.get("show") or l["text"],
        "pace": l.get("pace") or (a.punch_pace if role == "punch" else a.pace),
        "pause": l.get("pause", pause),
        "role": role,
    })
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(out), "lines ->", a.out)
