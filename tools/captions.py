#!/usr/bin/env python3
"""Word-level captions for Remotion from the trimmed line files (tNN.wav written by assemble.py).
Usage: python tools/captions.py script.json work/voice work/segs.json --out src/data/captions.json [--model small]
Whisper gives the timing; the on-screen words come from each line's "show" field (so spelling and
Hinglish/Roman text stay exactly as written). Falls back to character-weighted timing if counts differ a lot."""
import argparse, json, os
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("voicedir"); ap.add_argument("segs")
ap.add_argument("--out", default="captions.json"); ap.add_argument("--model", default="small"); ap.add_argument("--lang", default="hi")
a = ap.parse_args()
L = json.load(open(a.script, encoding="utf-8")); segs = json.load(open(a.segs))
m = WhisperModel(a.model, device="cpu", compute_type="float32")
out = []
for sg, l in zip(segs, L):
    ss, _ = m.transcribe(os.path.join(a.voicedir, "t%02d.wav" % sg["i"]), language=a.lang, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    ww = [{"s": w.start + sg["start"], "e": w.end + sg["start"]} for s in ss for w in s.words]
    disp = l.get("show", l["tts"]).split(); n = len(disp); span = sg["end"] - sg["start"]
    words = []
    if ww and abs(len(ww) - n) <= 2:
        k = len(ww)
        for i, d in enumerate(disp):
            j0 = min(int(i * k / n), k - 1); j1 = min(int((i + 1) * k / n) - 1, k - 1); j1 = max(j0, j1)
            s = max(sg["start"], ww[j0]["s"]); e = min(sg["end"], max(ww[j1]["e"], s + 0.08))
            words.append({"text": d, "start": round(s, 3), "end": round(e, 3)})
    else:
        tot = sum(len(d) + 2 for d in disp); acc = 0
        for d in disp:
            s = sg["start"] + span * acc / tot; acc += len(d) + 2
            words.append({"text": d, "start": round(s, 3), "end": round(sg["start"] + span * acc / tot, 3)})
        print("line", sg["i"], "char-timing fallback (whisper %d words, show %d)" % (len(ww), n))
    out.append({"i": sg["i"], "start": sg["start"], "end": sg["end"], "words": words})
json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out), "caption lines ->", a.out)
