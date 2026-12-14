#!/usr/bin/env python3
"""House audio mix (the "7-repos reel" recipe).
  voice + 0.22 x bandpass(2.5-6 kHz) presence boost
  music (your copyright-free file, or an original score generated in code) ducked under the voice: gain 0.6 -> 0.2
  SFX from timeline.json at x0.33
  whole mix normalised to peak 0.9, 48 kHz stereo wav

Usage:
  python tools/mix.py --voice work/voice.wav --timeline work/timeline.json --out work/mix_raw.wav
  options: --music my_track.wav (copyright-free only)  --bpm 96  --seed 11  --music-out work/music.wav
Then mux:  ffmpeg -i render.mp4 -i work/mix_raw.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final.mp4"""
import argparse, json, subprocess, wave
import numpy as np
from scipy.signal import butter, lfilter, sosfilt

ap = argparse.ArgumentParser()
ap.add_argument("--voice", required=True); ap.add_argument("--timeline"); ap.add_argument("--out", required=True)
ap.add_argument("--music"); ap.add_argument("--music-out"); ap.add_argument("--bpm", type=float, default=96)
ap.add_argument("--seed", type=int, default=11); ap.add_argument("--duration", type=float)
ap.add_argument("--music-gain", type=float, default=0.6, help="music gain when no voice (house: 0.6)")
ap.add_argument("--duck-gain", type=float, default=0.2, help="music gain under voice (house: 0.2)")
ap.add_argument("--sfx-gain", type=float, default=0.33); ap.add_argument("--presence", type=float, default=0.22)
ap.add_argument("--peak", type=float, default=0.9)
a = ap.parse_args()

SR = 48000
rng = np.random.default_rng(a.seed)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).astype(np.float64)
def save(p, x, ch=2):
    x = np.clip(x, -1, 1); pcm = (x * 32767).astype(np.int16)
    if ch == 2: pcm = np.repeat(pcm[:, None], 2, axis=1)
    with wave.open(p, "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def t_(d): return np.arange(int(d * SR)) / SR
def saw(f, t): return 2 * ((t * f) % 1) - 1
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def place(buf, sig, at, g=1.0):
    i = int(at * SR)
    if i < 0 or i >= len(buf): return
    sig = sig[: len(buf) - i]; buf[i:i + len(sig)] += g * sig

voice_raw = load(a.voice)
tl = json.load(open(a.timeline)) if a.timeline else {"sfx": []}
D = a.duration or tl.get("duration") or (len(voice_raw) / SR + 1.0)
N = int(D * SR)

# ---------- music: user file (copyright-free!) or original score made in code (D minor, Dm Bb F C)
if a.music:
    m = load(a.music); music = np.zeros(N); music[:min(N, len(m))] = m[:N]
else:
    beat = 60 / a.bpm; bar = 4 * beat; music = np.zeros(N + 2 * SR)
    chords = [[50, 53, 57], [46, 50, 53], [45, 48, 53], [48, 52, 55]]; roots = [38, 34, 41, 36]
    def piano(f, d=1.2):
        t = t_(d); s = sum((0.6 ** h) * np.sin(2 * np.pi * f * (h + 1) * t) for h in range(5))
        return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)
    def strings(notes, d):
        t = t_(d); s = sum(saw(mtof(n) * (1 + dt), t) for n in notes for dt in (-0.003, 0.0, 0.003)) / 9
        return lp(s, 900) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.5)
    for b in range(int(D / bar) + 2):
        c = chords[b % 4]; r = roots[b % 4]; t0 = b * bar
        place(music, strings([n - 12 for n in c] + [c[0]], bar + 0.4), t0, 0.22)
        tb = t_(bar); place(music, np.sin(2 * np.pi * mtof(r - 12) * tb) * np.minimum(1, tb / 0.05) * np.minimum(1, (bar - tb) / 0.1), t0, 0.20)
        arp = [c[0] + 12, c[1] + 12, c[2] + 12, c[1] + 12, c[0] + 24, c[2] + 12, c[1] + 12, c[2] + 12]
        for s in range(8): place(music, piano(mtof(arp[s])), t0 + s * beat / 2, 0.07)
        for k in range(4):
            tk = t_(0.4); f = 42 + 90 * np.exp(-tk * 25)
            if k in (0, 2): place(music, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 8), t0 + k * beat, 0.45)
            if k in (1, 3):
                tc = t_(0.25); place(music, bp(rng.standard_normal(len(tc)), 200, 1800) * np.exp(-tc * 14), t0 + k * beat, 0.16)
        for s in range(16):
            th = t_(0.03); place(music, hp(rng.standard_normal(len(th)), 6000) * np.exp(-th * 120), t0 + s * beat / 4, 0.05 if s % 2 else 0.08)
    music = music[:N]
music = music / (np.abs(music).max() + 1e-9) * 0.9
fade = np.ones(N); fi = min(N, int(0.3 * SR)); fo = min(N, int(1.5 * SR))
fade[:fi] = np.linspace(0, 1, fi); fade[N - fo:] = np.linspace(1, 0, fo); music *= fade
if a.music_out: save(a.music_out, music, ch=1)

# ---------- SFX library (all synthesised, no samples to license)
def whoosh(d=0.5, lo=300, hi=5000):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n); seg = 10
    for i in range(seg):
        s0, s1 = i * n // seg, (i + 1) * n // seg; fc = lo * (hi / lo) ** (i / seg)
        out[s0:s1] = bp(x[s0:s1], fc * 0.6, min(fc * 1.6, 20000))
    return out * np.sin(np.pi * np.arange(n) / n) ** 2
def boom():
    t = t_(1.6); f = 32 + 90 * np.exp(-t * 10)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + lp(rng.standard_normal(len(t)), 900) * np.exp(-t * 6) * 0.5
def shutter():
    out = np.zeros(int(0.12 * SR))
    for at in (0, 0.045):
        t = t_(0.03); place(out, hp(rng.standard_normal(len(t)), 1500) * np.exp(-t * 200), at)
    return out
def burn(): return whoosh(0.45, 6000, 400)
def stamp():
    t = t_(0.3); return np.sin(2 * np.pi * 80 * t) * np.exp(-t * 16) + lp(rng.standard_normal(len(t)), 2500) * np.exp(-t * 35) * 0.8
def key():
    t = t_(0.03); f = rng.uniform(1800, 3500)
    return bp(rng.standard_normal(len(t)), f * 0.7, f * 1.3) * np.exp(-t * 180) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 90) * 0.4
def pixel():
    out = np.zeros(int(0.8 * SR))
    for i in range(10):
        t = t_(0.06); place(out, np.sign(np.sin(2 * np.pi * (1600 - i * 120) * t)) * np.exp(-t * 30), i * 0.05, 1 - i / 12)
    return lp(out, 6000) + boom()[:len(out)] * 0.5
def thud():
    t = t_(0.25); f = 90 + 120 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) + bp(rng.standard_normal(len(t)), 300, 2000) * np.exp(-t * 40) * 0.5
def bell():
    t = t_(1.5); return sum(g * np.sin(2 * np.pi * f * t) for f, g in ((880, 1), (1320, .4), (2210, .25))) * np.exp(-t * 3)
def projector(d=None):
    d = d or D; out = np.zeros(int(d * SR))
    for k in range(int(d * 24)):
        t = t_(0.012); place(out, bp(rng.standard_normal(len(t)), 1500, 5000) * np.exp(-t * 400), k / 24, 0.5 + 0.5 * rng.random())
    return out * 0.25
FX = dict(boom=boom, whoosh=whoosh, shutter=shutter, burn=burn, stamp=stamp, key=key, pixel=pixel, thud=thud, bell=bell, projector=projector)
sfx = np.zeros(N)
for e in tl.get("sfx", []):
    s = FX[e["type"]](); s = s / (np.abs(s).max() + 1e-9)
    if e["type"] == "projector": s = s * 0.25
    place(sfx, s * e.get("g", 1.0) * a.sfx_gain, max(0, e["t"]))

# ---------- voice presence + ducking
voice = np.zeros(N); voice[:min(N, len(voice_raw))] = voice_raw[:N]
voice = voice + a.presence * bp(voice, 2500, 6000)
act = (lfilter([0.002], [1, -0.998], (np.abs(voice) > 0.02).astype(float)) > 0.15).astype(float)
duck = lfilter([0.0005], [1, -0.9995], act); duck = np.clip(duck / (duck.max() + 1e-9), 0, 1)
mgain = a.music_gain - (a.music_gain - a.duck_gain) * duck
mixd = voice + music * mgain + sfx
mixd = mixd / (np.abs(mixd).max() + 1e-9) * a.peak
save(a.out, mixd)
def db(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
sp = act > 0.5
print("duration %.2fs | voice %.1f dB | music under voice %.1f dB | sfx %.1f dB | peak %.2f -> %s" % (
    D, db(voice[sp]) if sp.any() else -99, db((music * mgain)[sp]) if sp.any() else -99, db(sfx), np.abs(mixd).max(), a.out))
