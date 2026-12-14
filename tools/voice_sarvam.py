#!/usr/bin/env python3
"""Sarvam AI Bulbul TTS, one API call per script line (house voice recipe).
Usage: python tools/voice_sarvam.py script.json work/voice [--speaker shubh_enhi_ads] [--only 0 3]
Needs SARVAM_API_KEY in the environment (put it in .env; never commit it).
Script format: see examples/script.example.json  ({tts, show, pace, pause, role} per line).
Cached: an existing sNN.wav is not regenerated unless FORCE=1 (credits are money)."""
import argparse, base64, json, os, sys, urllib.error, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("outdir")
ap.add_argument("--speaker", default=os.environ.get("SARVAM_SPEAKER", "shubh_enhi_ads"))
ap.add_argument("--model", default="bulbul:v4-flash")
ap.add_argument("--lang", default="hi-IN")
ap.add_argument("--temperature", type=float, default=0.7)
ap.add_argument("--sample-rate", type=int, default=48000)
ap.add_argument("--only", type=int, nargs="*")
a = ap.parse_args()

key = os.environ.get("SARVAM_API_KEY")
if not key:
    sys.exit("SARVAM_API_KEY is not set (copy .env.example to .env and fill it, then source runtime/env.sh)")
L = json.load(open(a.script, encoding="utf-8"))
os.makedirs(a.outdir, exist_ok=True)
used = 0
for i in (a.only if a.only else range(len(L))):
    line = L[i]; out = os.path.join(a.outdir, "s%02d.wav" % i)
    if os.path.exists(out) and os.path.getsize(out) > 2000 and not os.environ.get("FORCE"):
        print(i, "cached"); continue
    body = {"text": line["tts"], "language_code": a.lang, "target_language_code": a.lang, "speaker": a.speaker,
            "model": a.model, "pace": line.get("pace", 1.1), "speech_sample_rate": a.sample_rate, "temperature": a.temperature}
    req = urllib.request.Request("https://api.sarvam.ai/text-to-speech", data=json.dumps(body).encode(),
                                 headers={"api-subscription-key": key, "Content-Type": "application/json"})
    try:
        r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode()[:400]); sys.exit(1)
    open(out, "wb").write(base64.b64decode(r["audios"][0])); used += len(line["tts"])
    print(i, "ok", os.path.getsize(out), "bytes")
print("characters billed this run:", used)
