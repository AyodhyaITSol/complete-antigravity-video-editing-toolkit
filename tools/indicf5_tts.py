#!/usr/bin/env python3
"""IndicF5 (AI4Bharat) Hindi/Indic TTS from text + a reference voice clip, one file per line -> outdir/sNN.wav.
Run with the IndicF5 venv:  runtime/venv-indicf5/bin/python tools/indicf5_tts.py ...

  --script script.json  (or --text "...")   --ref-audio me.wav  --ref-text "exact words spoken in me.wav"
  --out work/voice  --i-have-consent

CONSENT: the reference clip must be YOUR OWN voice or a voice whose owner explicitly agreed.
Never clone a third person's voice (celebrity, client, another creator) without written consent.
Model ai4bharat/IndicF5 is gated on Hugging Face: accept its terms and set HF_TOKEN first.
Ref clip: 5-10 s, clean, single speaker, 24 kHz mono wav is ideal. IndicF5 has no speed knob, so pace
(e.g. 1.1) is applied afterwards with ffmpeg atempo. GPU (CUDA/MPS) is used automatically when present."""
import argparse, json, os, subprocess, sys
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("--script"); ap.add_argument("--text")
ap.add_argument("--ref-audio", required=True); ap.add_argument("--ref-text", required=True)
ap.add_argument("--out", default="work/voice"); ap.add_argument("--pace", type=float, default=None)
ap.add_argument("--i-have-consent", action="store_true", help="confirm the reference voice is yours or consented")
a = ap.parse_args()
if not a.i_have_consent:
    sys.exit("Refusing: pass --i-have-consent to confirm the reference voice is your own or its owner consented.")
if not (a.script or a.text):
    sys.exit("give --script or --text")
lines = json.load(open(a.script, encoding="utf-8")) if a.script else [{"tts": a.text, "pace": a.pace or 1.1}]
os.makedirs(a.out, exist_ok=True)

import torch
from transformers import AutoModel
model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
dev = "cuda" if torch.cuda.is_available() else ("mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu")
try:
    model = model.to(dev)
except Exception:  # noqa: BLE001
    dev = "cpu"
print("device:", dev)
for i, line in enumerate(lines):
    out = os.path.join(a.out, "s%02d.wav" % i)
    if os.path.exists(out) and os.path.getsize(out) > 2000 and not os.environ.get("FORCE"):
        continue
    audio = model(line["tts"], ref_audio_path=a.ref_audio, ref_text=a.ref_text)
    audio = np.asarray(audio)
    if audio.dtype == np.int16:
        audio = audio.astype(np.float32) / 32768.0
    raw = out[:-4] + "_raw.wav"; sf.write(raw, audio.astype(np.float32), 24000)
    pace = float(a.pace or line.get("pace", 1.0))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "atempo=%.3f" % pace, "-ar", "48000", "-ac", "1", out], check=True)
    os.remove(raw); print(i, "ok", "pace", pace)
