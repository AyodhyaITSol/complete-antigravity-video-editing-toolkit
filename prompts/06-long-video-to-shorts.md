# Long video -> shorts (OpusClip-style)

```
Source: <path to long video I own / have rights to>. Language: <hi/en>. Number of shorts: <5>.
1. Run: python tools/autoclip.py <video> --out clips --n 10 --min 20 --max 55 --lang <hi> --keywords "<hook words>"
2. Read clips/transcript.json and pick the <5> strongest self-contained moments (clear hook in first 3 s, payoff, no cut-off sentences).
   Re-cut with exact timestamps if needed (ffmpeg -ss/-to).
3. For each: 9:16 (crop on the speaker, or --pad blurred background), burned-in word-level captions in a caption theme
   (runtime/repos/remotion-captions-themes), a 1-line hook title for the first 2 s, loudness normalise.
4. Alternatives for fully automatic AI picks: runtime/repos/openshorts or runtime/repos/ai-youtube-shorts-generator (need an LLM key in .env).
5. Save the final clips in output/. Deliver clips + a table: start-end, hook title, why it works.
```

**Style-uniqueness rule:** this video must have its OWN look — new palette, type pairing, transition family, layout and texture. Read `styles-used.md` (create it if missing) and pick something not listed; append this video's style when done. Never reuse a previous video's look or make it look template-made.
