# Word-level animated captions

```
Add captions to <project>. Run tools/captions.py script.json work/voice work/segs.json --out <project>/src/data/captions.json.
Design a caption treatment unique to this video (font pairing, active-word highlight, motion), or adapt one theme from
runtime/repos/remotion-captions-themes. Rules: max 3-4 words on screen, active word highlighted, safe area (keep clear of the
bottom 20% and right 12% UI zones), Devanagari renders with a Devanagari font (Noto Sans Devanagari or a better display face).
Check timing on 5 random frames against the audio.
```

**Style-uniqueness rule:** this video must have its OWN look — new palette, type pairing, transition family, layout and texture. Read `styles-used.md` (create it if missing) and pick something not listed; append this video's style when done. Never reuse a previous video's look or make it look template-made.
