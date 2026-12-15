#!/usr/bin/env python3
"""Pin sound effects (and picture hits) to SPOKEN WORDS instead of guessed seconds.

Usage: python tools/events_to_timeline.py captions.json events.json --out timeline.json [--merge timeline.json] [--fps 30]
                                          [--frames-out events_frames.json]

captions.json  from tools/captions.py ([{i,start,end,words:[{text,start,end}]}]).
events.json    [{"id":"stamp1","type":"stamp","line":3,"word":"free","edge":"start","offset":-0.05,"g":0.8,"nth":0}]
               line   index of the script line (0-based, as in captions.json "i")
               word   a word index (int) in that line, or text to find (case-insensitive, punctuation ignored)
               nth    which match if the text occurs more than once (default 0)
               edge   "start" or "end" of that word (default "start")
               offset seconds added to the edge (negative = just before the word; default 0)
               type   an SFX name from tools/mix.py (boom, whoosh, burn, shutter, stamp, key, pixel, thud, bell, projector)
                      or omit it for a picture-only hit
Output: timeline.json with the SFX added to "sfx" (kept sorted; existing entries are preserved with --merge) and,
with --frames-out, {"<id>": frame} so Remotion/Manim code can land a visual hit on exactly the same frame
(frame = round(t * fps)). Lock the voice first: if the voice is re-recorded, run this again.
Pure standard library."""
import argparse, json, re


def norm(s):
    return re.sub(r"[^\w]", "", s.lower())


def find_time(cap, ev):
    line = next((c for c in cap if c["i"] == ev["line"]), None)
    if line is None:
        raise SystemExit("event %s: line %s not in captions" % (ev.get("id"), ev["line"]))
    W = line["words"]
    w = ev.get("word", 0)
    if isinstance(w, int):
        if not 0 <= w < len(W):
            raise SystemExit("event %s: word index %d out of range (line has %d words)" % (ev.get("id"), w, len(W)))
        word = W[w]
    else:
        hits = [x for x in W if norm(x["text"]) == norm(w)] or [x for x in W if norm(w) and norm(w) in norm(x["text"])]
        n = ev.get("nth", 0)
        if len(hits) <= n:
            raise SystemExit("event %s: word %r (nth %d) not found in line %s: %s" % (ev.get("id"), w, n, ev["line"], " ".join(x["text"] for x in W)))
        word = hits[n]
    t = word["end"] if ev.get("edge", "start") == "end" else word["start"]
    return max(0.0, t + ev.get("offset", 0.0)), word["text"]


ap = argparse.ArgumentParser()
ap.add_argument("captions"); ap.add_argument("events")
ap.add_argument("--out", default="timeline.json"); ap.add_argument("--merge", default=None)
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--frames-out", default=None)
a = ap.parse_args()
cap = json.load(open(a.captions, encoding="utf-8"))
evs = json.load(open(a.events, encoding="utf-8"))
tl = json.load(open(a.merge)) if a.merge else {}
sfx = [s for s in tl.get("sfx", []) if not s.get("event")]
frames = {}
for ev in evs:
    t, shown = find_time(cap, ev)
    frames[ev["id"]] = round(t * a.fps)
    if ev.get("type"):
        sfx.append({"t": round(t, 3), "type": ev["type"], "g": ev.get("g", 0.8), "event": ev["id"]})
    print("%-14s line %-2s %-12s %-5s %+.2fs -> t=%.3f  frame %d  %s" % (
        ev["id"], ev["line"], shown, ev.get("edge", "start"), ev.get("offset", 0.0), t, frames[ev["id"]], ev.get("type", "(picture only)")))
sfx.sort(key=lambda s: s["t"])
tl["sfx"] = sfx
if "duration" not in tl and cap:
    tl["duration"] = round(cap[-1]["end"] + 1.0, 2)
if "segs" not in tl:
    tl["segs"] = [{"start": c["start"], "end": c["end"]} for c in cap]
json.dump(tl, open(a.out, "w"), indent=1)
if a.frames_out:
    json.dump(frames, open(a.frames_out, "w"), indent=1)
print("%d events -> %s" % (len(evs), a.out))
