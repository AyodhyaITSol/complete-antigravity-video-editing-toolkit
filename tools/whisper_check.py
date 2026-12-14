#!/usr/bin/env python3
"""Pronunciation / script check: transcribe the voice with faster-whisper and compare with the script.
Usage: python tools/whisper_check.py script.json work/voice.wav [--model large-v3-turbo] [--report check.json]
Use large-v3-turbo for real QA (small/tiny for quick tests). On CPU use compute_type float32 for Hindi
(int8 produced garbage Hindi in our tests). Words that differ are listed; respell them in Devanagari in
the "tts" field (keep "show" as the on-screen text) and regenerate only those lines."""
import argparse, difflib, json, re, sys
from faster_whisper import WhisperModel

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("audio")
ap.add_argument("--model", default="large-v3-turbo"); ap.add_argument("--lang", default="hi")
ap.add_argument("--device", default="auto"); ap.add_argument("--compute-type", default=None)
ap.add_argument("--report"); ap.add_argument("--min-score", type=float, default=0.8)
a = ap.parse_args()
dev = a.device
if dev == "auto":
    try:
        import ctranslate2; dev = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
    except Exception:  # noqa: BLE001
        dev = "cpu"
ct = a.compute_type or ("float16" if dev == "cuda" else "float32")
m = WhisperModel(a.model, device=dev, compute_type=ct)
segs, info = m.transcribe(a.audio, language=a.lang, beam_size=5, vad_filter=False, condition_on_previous_text=False)
heard = " ".join(s.text.strip() for s in segs)
L = json.load(open(a.script, encoding="utf-8"))
want = " ".join(l["tts"] for l in L)
def norm(s):
    s = re.sub(r"[\u0964\u0965,.!?;:\"'()\-\u2026\u2014]", " ", s.lower())
    s = s.replace("\u093c", "")  # nukta: फ़ == फ
    return s.split()
w1, w2 = norm(want), norm(heard)
sm = difflib.SequenceMatcher(a=w1, b=w2)
score = sm.ratio(); char_score = difflib.SequenceMatcher(a=" ".join(w1), b=" ".join(w2)).ratio()
diffs = [{"script": " ".join(w1[i1:i2]), "heard": " ".join(w2[j1:j2])} for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
print("model %s on %s/%s" % (a.model, dev, ct))
print("SCRIPT:", want); print("HEARD: ", heard)
print("word score %.2f | char score %.2f" % (score, char_score))
for d in diffs: print("  differs:", d["script"] or "-", "->", d["heard"] or "-")
if a.report:
    json.dump({"score": score, "char_score": char_score, "heard": heard, "diffs": diffs}, open(a.report, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sys.exit(0 if max(score, char_score) >= a.min_score else 1)
