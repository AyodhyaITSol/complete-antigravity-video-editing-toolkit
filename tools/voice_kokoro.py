#!/usr/bin/env python3
"""Kokoro-82M (Apache-2.0) offline TTS, one file per line -> outdir/sNN.wav.
Usage: python tools/voice_kokoro.py script.json work/voice [--voice hm_omega]
Hindi voices: hm_omega, hm_psi (male), hf_alpha, hf_beta (female). Model downloads from HF on first run (~330 MB)."""
import argparse, json, os
import numpy as np, soundfile as sf
from kokoro import KPipeline

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("outdir")
ap.add_argument("--voice", default="hm_omega")
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True)
L = json.load(open(a.script, encoding="utf-8"))
p = KPipeline(lang_code="h", repo_id="hexgrad/Kokoro-82M")
for i, line in enumerate(L):
    out = os.path.join(a.outdir, "s%02d.wav" % i)
    if os.path.exists(out) and os.path.getsize(out) > 2000:
        continue
    y = np.concatenate([np.asarray(au) for _, _, au in p(line["tts"], voice=a.voice, speed=float(line.get("pace", 1.0)))])
    sf.write(out, y, 24000); print(i, "ok", round(len(y) / 24000, 2), "s")
