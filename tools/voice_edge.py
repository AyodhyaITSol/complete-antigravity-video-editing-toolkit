#!/usr/bin/env python3
"""Free online TTS with Microsoft Edge voices (edge-tts). One file per line -> outdir/sNN.wav (48 kHz mono).
Usage: python tools/voice_edge.py script.json work/voice [--voice hi-IN-MadhurNeural]
Hindi voices: hi-IN-MadhurNeural (male), hi-IN-SwaraNeural (female). Needs internet."""
import argparse, asyncio, json, os, subprocess
import edge_tts

ap = argparse.ArgumentParser(); ap.add_argument("script"); ap.add_argument("outdir")
ap.add_argument("--voice", default="hi-IN-MadhurNeural")
a = ap.parse_args()
L = json.load(open(a.script, encoding="utf-8")); os.makedirs(a.outdir, exist_ok=True)

async def gen(i, line):
    mp3 = os.path.join(a.outdir, "s%02d.mp3" % i); wav = mp3[:-4] + ".wav"
    if os.path.exists(wav) and os.path.getsize(wav) > 2000:
        return
    rate = "%+d%%" % round((float(line.get("pace", 1.0)) - 1.0) * 100)
    for attempt in range(5):
        try:
            await edge_tts.Communicate(line["tts"], a.voice, rate=rate).save(mp3); break
        except Exception as e:  # noqa: BLE001
            print("retry", i, e); await asyncio.sleep(3 + 4 * attempt)
    else:
        raise SystemExit("edge-tts failed (network?)")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "48000", "-ac", "1", wav], check=True)
    os.remove(mp3); print(i, "ok", rate)

async def main():
    for i, line in enumerate(L):
        await gen(i, line)
asyncio.run(main())
