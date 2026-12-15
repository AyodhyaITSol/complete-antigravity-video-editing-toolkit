# Optional route: code-drawn cartoon shorts (Python -> SVG -> frames -> ffmpeg)

A different way to make a narrated vertical short without Remotion or any image/video generator: every picture is drawn by code.

1. Python writes each frame as **SVG** (characters, props, sets, captions).
2. `rsvg-convert` rasterises the SVG; numpy/OpenCV composite the layers (camera zoom, blur for focus, grain).
3. A local TTS voice is generated first; its **word timings** fix every shot start and sound-event frame.
4. Music and effects are synthesised in code on those same frames; ffmpeg encodes and muxes.

When it fits: stories told with a small repeating cast, props and lettering cards; no GPU; fully reproducible renders; no per-render credits.
When it does not: Hindi voice-over (the voice model we tried is English only; use `tools/voice_sarvam.py` instead), a new hero character (needs a drawing from the owner; characters designed purely in code were judged not good enough), or anything that needs real footage.
Our default for reels remains Remotion/Manim (see README). Use this route only when the owner asks for the cartoon-short look.

## What we tried (Dec 2026)

We ran a third-party "code-drawn cartoon shorts" project end to end on a CPU-only Debian 13 box (8 cores, 16 GB RAM, no GPU), driven by Grok Bot, with no agent subscription involved:

- Its setup checker passed (15 PASS, 12 WARN for stand-in fonts, 0 FAIL), including a frame render within 0.45/255 mean difference of its reference.
- A new 3-line, 6.8 s film (offline Kokoro English voice, code-made music and effects) rendered 163 frames of 1080x1920 at 24 fps in 60 s with 4 workers, a clean h264+aac file at about -14 LUFS integrated.
- `tools/final_qa.py` flagged one real thing: true peak -0.1 dBTP after AAC encoding (the mix was -1.3 dBTP before). Re-check peak on the **encoded** file, not the WAV.
- No root needed for the one missing system tool: `apt-get download librsvg2-bin && dpkg -x librsvg2-bin*.deb <folder>`, then set `RSVG_CONVERT=<folder>/usr/bin/rsvg-convert`.
- Its Whisper word-timing cross-check only runs on Apple Silicon; on Linux its own TTS-derived word timings are used unchecked. Run `tools/whisper_check.py` yourself.
- Cold caches are large (several GB); keep the project on a local Linux disk, not a Windows-mounted drive.

That project ships no licence file, so **nothing from it is included in this repository**; only the workflow ideas (fact-first stories, voice lock, word-anchored events, review loop, delivery QA) were re-written in our own words and tools. If you want that look, ask its author for permission or build your own cast and sets.
