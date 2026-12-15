#!/usr/bin/env python3
"""Light OpusClip-style auto-clipper (CPU): long video -> top N vertical shorts with SRT captions.
  1. faster-whisper transcript with timestamps
  2. sliding windows of --min..--max seconds on sentence boundaries, scored by speech density,
     questions/exclamations, numbers and your --keywords (hook words)
  3. ffmpeg cut + 9:16 centre crop (or --pad for blurred background) + per-clip .srt
Usage: python tools/autoclip.py long.mp4 --out clips/ --n 5 --min 20 --max 55 --lang hi --keywords "राम,secret,free"
For smarter picks: run it, then give clips/transcript.json to agy/Grok Bot and ask it to choose the best
moments (prompts/06-long-video-to-shorts.md). Full AI tools: repos/openshorts, repos/ai-youtube-shorts-generator.
Only clip videos you own or have rights to."""
import argparse, json, os, re, subprocess
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--out", default="clips")
ap.add_argument("--n", type=int, default=5); ap.add_argument("--min", type=float, default=20); ap.add_argument("--max", type=float, default=55)
ap.add_argument("--lang", default=None); ap.add_argument("--model", default="small"); ap.add_argument("--keywords", default="")
ap.add_argument("--pad", action="store_true", help="fit whole frame on a blurred 9:16 background instead of cropping")
a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
m = WhisperModel(a.model, device="cpu", compute_type="float32")
segs, info = m.transcribe(a.video, language=a.lang, beam_size=5, vad_filter=True)
S = [{"s": s.start, "e": s.end, "t": s.text.strip()} for s in segs]
json.dump(S, open(os.path.join(a.out, "transcript.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
kw = [k.strip().lower() for k in a.keywords.split(",") if k.strip()]
def score(win):
    text = " ".join(x["t"] for x in win).lower(); dur = win[-1]["e"] - win[0]["s"]
    words = len(text.split()); sc = words / max(dur, 1)
    sc += 0.8 * text.count("?") + 0.5 * text.count("!") + 0.3 * len(re.findall(r"\d+", text))
    sc += 1.5 * sum(text.count(k) for k in kw)
    return sc
cands = []
for i in range(len(S)):
    for j in range(i, len(S)):
        d = S[j]["e"] - S[i]["s"]
        if d > a.max: break
        if d >= a.min: cands.append((score(S[i:j + 1]), S[i]["s"], S[j]["e"], i, j))
cands.sort(reverse=True); picked = []
for c in cands:
    if all(c[2] <= p[1] or c[1] >= p[2] for p in picked): picked.append(c)
    if len(picked) >= a.n: break
picked.sort(key=lambda c: c[1])
def ts(x): h = int(x // 3600); mi = int(x % 3600 // 60); s = x % 60; return "%02d:%02d:%06.3f" % (h, mi, s)
vf = ("[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2"
      if a.pad else "crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale=1080:1920")
for k, (sc, s0, s1, i, j) in enumerate(picked):
    base = os.path.join(a.out, "clip%02d" % k)
    with open(base + ".srt", "w", encoding="utf-8") as f:
        for n, x in enumerate(S[i:j + 1], 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (n, ts(x["s"] - s0).replace(".", ","), ts(x["e"] - s0).replace(".", ","), x["t"]))
    flt = ["-filter_complex", vf] if a.pad else ["-vf", vf]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s0), "-to", str(s1), "-i", a.video] + flt +
                   ["-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", base + ".mp4"], check=True)
    print("clip%02d  %s-%s  score %.2f  %s" % (k, ts(s0), ts(s1), sc, " ".join(x["t"] for x in S[i:j + 1])[:90]))
