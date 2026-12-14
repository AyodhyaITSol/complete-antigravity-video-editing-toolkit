#!/usr/bin/env python3
"""Make a simple SFX timeline (timeline.json) from segs.json: impact on the hook, whoosh + click on
every cut, chime on the CTA. Edit the JSON by hand (or in code) to place more SFX on visual beats.
Usage: python tools/timeline.py work/segs.json --out work/timeline.json [--tail 1.0]
SFX types available in tools/mix.py: boom, whoosh, burn, shutter, stamp, key, pixel, thud, bell, projector."""
import argparse, json
ap = argparse.ArgumentParser(); ap.add_argument("segs"); ap.add_argument("--out", default="timeline.json")
ap.add_argument("--tail", type=float, default=1.0)
a = ap.parse_args()
segs = json.load(open(a.segs))
D = round(segs[-1]["end"] + a.tail, 2)
sfx = [{"t": 0.0, "type": "boom", "g": 1.0}]
for s in segs[1:]:
    sfx.append({"t": round(max(0, s["start"] - 0.3), 3), "type": "whoosh", "g": 0.8})
    sfx.append({"t": round(max(0, s["start"] - 0.05), 3), "type": "shutter", "g": 0.7})
last = segs[-1]
if last.get("role") == "cta" or len(segs) > 1:
    sfx.append({"t": round(last["start"] + 0.2, 3), "type": "bell", "g": 0.6})
json.dump({"duration": D, "segs": [{"start": s["start"], "end": s["end"]} for s in segs], "sfx": sfx}, open(a.out, "w"), indent=1)
print("duration", D, "sfx", len(sfx), "->", a.out)
