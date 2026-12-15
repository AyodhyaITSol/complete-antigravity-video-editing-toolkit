# QA before delivery

```
QA <final.mp4> against script.json:
- ffprobe: 1080x1920 (or agreed size), 30 fps, h264 + aac, duration matches the plan.
- Audio: tools/whisper_check.py --model large-v3-turbo -> list every differing word; peak <= 0.9 (-1 dBFS), voice clearly above music.
- Frames: contact sheet (ffmpeg fps=1, tile) + stills at every scene change: no blank frames, no clipped text, logo + handle present,
  Devanagari renders correctly, safe areas respected.
- Facts: every number/claim verified with a source.
- Style: different from every entry in styles-used.md.
- Rights: music original/CC with credit noted; no third-party footage; no cloned voice without consent.
Report PASS/FAIL per item and fix FAILs before delivering.
The final approved file must be in output/ (repo root).
```

**Style-uniqueness rule:** this video must have its OWN look — new palette, type pairing, transition family, layout and texture. Read `styles-used.md` (create it if missing) and pick something not listed; append this video's style when done. Never reuse a previous video's look or make it look template-made.
