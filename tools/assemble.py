#!/usr/bin/env python3
"""Join per-line voice files into one voice track with the house gaps.
Usage: python tools/assemble.py script.json work/voice --out work/voice.wav --segs work/segs.json
Each line is trimmed (leading/trailing silence, inner silences capped at 0.28 s), normalised to 0.9,
then followed by its "pause" in ms. House gaps: 250 ms between lines, ~290 ms after the hook and
before the outro, 500 ms before the CTA. Also writes trimmed lines as tNN.wav (used by captions.py).
--make-test-tones script.json outdir : write tone-burst placeholder lines (self-test without TTS)."""
import argparse, json, os, subprocess, wave
import numpy as np

SR = 48000

def save(p, a, ch=1):
    with wave.open(p, "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())

def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("voicedir")
ap.add_argument("--out"); ap.add_argument("--segs"); ap.add_argument("--lead", type=float, default=0.12)
ap.add_argument("--make-test-tones", action="store_true")
a = ap.parse_args()
L = json.load(open(a.script, encoding="utf-8"))

if a.make_test_tones:
    os.makedirs(a.voicedir, exist_ok=True)
    for i, l in enumerate(L):
        d = 0.06 * len(l["tts"].split()) + 0.6; t = np.arange(int(d * SR)) / SR
        syl = (np.sin(2 * np.pi * 5 * t) > 0).astype(float)
        save(os.path.join(a.voicedir, "s%02d.wav" % i), 0.5 * np.sin(2 * np.pi * 180 * t) * syl)
    print("tones written"); raise SystemExit(0)

def find(i):
    for ext in ("wav", "mp3", "flac"):
        p = os.path.join(a.voicedir, "s%02d.%s" % (i, ext))
        if os.path.exists(p): return p
    raise SystemExit("missing voice file for line %d in %s" % (i, a.voicedir))

segs, clips, t = [], [], 0.0
for i, l in enumerate(L):
    x = load(find(i)); fr = 480; n = len(x) // fr
    rms = np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12); thr = rms.max() * 0.03
    nz = np.where(rms > thr)[0]
    if len(nz): x = x[max(0, nz[0] * fr - 960): min(len(x), (nz[-1] + 1) * fr + 2400)]
    n = len(x) // fr; rms = np.sqrt((x[:n * fr].reshape(n, fr) ** 2).mean(1) + 1e-12); quiet = rms < thr
    keep = np.ones(len(x), bool); j = 0
    while j < n:
        if quiet[j]:
            k = j
            while k < n and quiet[k]: k += 1
            ln = (k - j) * fr / SR
            if ln > 0.28:
                cut = int((ln - 0.28) * SR); s0 = j * fr + int(0.14 * SR); keep[s0:s0 + cut] = False
            j = k
        else:
            j += 1
    x = x[keep]; x = x / (np.abs(x).max() + 1e-9) * 0.9
    d = len(x) / SR; clips.append(x)
    segs.append({"i": i, "start": round(a.lead + t, 3), "end": round(a.lead + t + d, 3), "role": l.get("role", "body")})
    save(os.path.join(a.voicedir, "t%02d.wav" % i), x)
    t += d + l.get("pause", 250) / 1000
N = int((a.lead + t + 0.4) * SR); buf = np.zeros(N, np.float32)
for s, x in zip(segs, clips):
    o = int(s["start"] * SR); buf[o:o + len(x)] += x
out = a.out or os.path.join(os.path.dirname(a.voicedir.rstrip("/")) or ".", "voice.wav")
save(out, buf)
json.dump(segs, open(a.segs or os.path.join(os.path.dirname(out) or ".", "segs.json"), "w"), indent=1)
print("lines", len(segs), "total %.2fs" % (N / SR), "->", out)
