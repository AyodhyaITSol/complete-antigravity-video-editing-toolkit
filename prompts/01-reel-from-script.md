# Reel from a script

```
Read AGENTS.md, docs/AUDIO.md and docs/STYLES.md. Make a 9:16 1080x1920 reel from this script:
<PASTE SCRIPT or path to script.json>
Brand: <NAME, @handle, logo path>. Length target: <25-45 s>.

1. Turn the script into script.json (examples/README.md format): short punchy lines, "tts" in Devanagari for Hindi words,
   pace 1.1 (1.08 punch lines), pause 250 / ~290 after hook and before outro / 500 before CTA / 0 last.
2. Voice: tools/voice_sarvam.py (speaker shubh_enhi_ads) — or voice_edge.py if no SARVAM_API_KEY. Then tools/assemble.py.
3. Run tools/whisper_check.py --model large-v3-turbo; respell any misheard word in "tts", regenerate only that line, repeat until clean.
4. tools/timeline.py, then edit timeline.json so SFX land on visual cuts; tools/mix.py (original score unless I give copyright-free music).
5. Copy runtime/remotion-starter to projects/<name>, build scenes synced to segs.json + captions (tools/captions.py). Code animation only.
6. Render, mux with ffmpeg, make a contact sheet, check every scene, logo + handle on the end card.
7. Save the final mp4 in output/ (e.g. output/<project-name>.mp4). Report: final path, duration, style used, whisper score.
```

**Style-uniqueness rule:** this video must have its OWN look — new palette, type pairing, transition family, layout and texture. Read `styles-used.md` (create it if missing) and pick something not listed; append this video's style when done. Never reuse a previous video's look or make it look template-made.
