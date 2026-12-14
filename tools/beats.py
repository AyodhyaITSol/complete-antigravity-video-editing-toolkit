#!/usr/bin/env python3
"""Beat / tempo / energy analysis with librosa -> beats.json for cutting animation on the beat.
Usage: python tools/beats.py music.wav --out src/data/beats.json [--fps 30]
       python tools/beats.py --selftest"""
import argparse, json
import numpy as np, librosa

ap = argparse.ArgumentParser(); ap.add_argument("audio", nargs="?"); ap.add_argument("--out", default="beats.json")
ap.add_argument("--fps", type=int, default=30); ap.add_argument("--selftest", action="store_true")
a = ap.parse_args()
if a.selftest:
    sr = 22050; y = np.zeros(sr * 8)
    for k in range(16):  # 120 BPM click track
        i = int(k * 0.5 * sr); t = np.arange(int(0.05 * sr)) / sr; y[i:i + len(t)] += np.sin(2 * np.pi * 1000 * t) * np.exp(-t * 80)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    tempo = float(np.atleast_1d(tempo)[0]); print("tempo", round(tempo, 1), "beats", len(beats))
    ok = any(abs(tempo - x) < 6 for x in (60, 120, 240))
    raise SystemExit(0 if ok else 1)
y, sr = librosa.load(a.audio, sr=22050)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
bt = librosa.frames_to_time(beats, sr=sr)
on = librosa.onset.onset_strength(y=y, sr=sr); ot = librosa.times_like(on, sr=sr)
tt = np.arange(0, len(y) / sr, 1 / a.fps)
env = np.interp(tt, ot, on); env = env / (env.max() + 1e-9)
rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]; rt = librosa.times_like(rms, sr=sr, hop_length=512)
wav = np.interp(tt, rt, rms); wav = wav / (wav.max() + 1e-9)
json.dump({"tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b), 3) for b in bt],
           "env": [round(float(x), 3) for x in env], "wav": [round(float(x), 3) for x in wav]}, open(a.out, "w"))
print("tempo", np.atleast_1d(tempo)[0], "beats", len(bt), "->", a.out)
