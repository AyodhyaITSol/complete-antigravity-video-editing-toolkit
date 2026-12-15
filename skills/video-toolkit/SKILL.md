---
name: Video toolkit
description: >-
  Use this when making any reel, short, video, thumbnail or poster for a client
  on the shared box (Remotion/Three.js/SVG/Lottie animation, lemo-opuscar,
  make-the-film and other style libraries, Sarvam Hindi voice, music mix,
  Whisper check, agy/Gemini images) — paths, keys, tool list, audio recipe and
  quality rules.
---
# Video toolkit (shared box)

All bots share one box, so these tools, models and keys are already usable. Never make videos on the user's own laptop/PC — only on the box. Write every reply to the user in Devanagari Hindi.

## Where things are
- Inventory + venv: `<workspace>/anim-tools/README.md` (read it first). Python venv `<workspace>/anim-tools/venv` (manim, faster-whisper, whisperx, librosa, torch cpu). Node template `<workspace>/anim-tools/node` (three, three.quarks, R3F, postprocessing). Skill/engine repos in `<workspace>/anim-tools/repos` (cinetic, anidoodle, mg-styles-15, huashu-art-motion, motionmaxxing, reanimate, motion-design-skill). EffectCraft CLI in `<workspace>/anim-tools/bin`.
- Reference project (copy its structure, not its look): `<workspace>/tech-reels/motion-repos-reel` — Remotion `src/`, `script.json`, `tools/voice_sarvam.py`, `tools/mix.py`, `tools/assemble.py`, `tools/captions.py`, `tools/beats.py`.
- Remotion: shared `node_modules` at `<workspace>/tech-reels/node_modules` and `<workspace>/bhakti-video/node_modules`; start a new project folder beside them (e.g. `<workspace>/<your-client>/<reel-name>`).
- ffmpeg 7, yt-dlp (`~/.local/bin/yt-dlp`), Kokoro TTS (`venv-kokoro`), Whisper models (faster-whisper small, large-v3-turbo) and wav2vec2 Hindi in `~/.cache/huggingface/hub`.
- Brand logos: `<workspace>/brand-assets/<brand>/`. Make a folder for your own client's logo there.
- API keys: Load `SARVAM_API_KEY` and `ELEVENLABS_API_KEY` from your local `.env` (copy `.env.example` to `.env`). Never print, copy or show the keys.
- Box has no GPU (no Blender); WebGL runs in software, so keep 3D light.

## Named tools and style libraries (all installed)
- Style libraries in `<workspace>/anim-tools/repos`: **lemo-opuscar** (99 film styles in 15 categories, each with STYLE.md prompt + code demo; MY-STYLES.md for custom styles), **mg-styles-15** (15 motion-graphics styles with source), **huashu-art-motion** (36 art styles), **anidoodle** (doodles, 32 styles), **pixelfx** (244 pixel-art effects: fire, blast, magic, sparkle), **video-shotcraft** (150 product-promo shots in Remotion), **cinetic** (cinematic launch films, 192 motion pieces).
- Engine + quality: Remotion with official **remotion-skills** guide (`repos/remotion-skills`), **reanimate** (rebuild motion from a reference frame by frame), **motionmaxxing** (catches cheap "AI slop" look), **motion-design-skill** (timing/easing rules), **EffectCraft** (308 effects, `<workspace>/anim-tools/bin`), **Manim** (diagrams/graphs, Hindi text works).
- Film workflow: **make-the-film** (`<workspace>/anim-tools/repos/make-the-film/skills/make-the-film/SKILL.md` + `TOOLING.md`, Apache-2.0) — 5-step loop for short films from a one-line brief: lock "this happens, so that happens", test the riskiest shot first, build a low-res workprint with synced sound, inspect first/last frame + every join + small text, then verify the final file (clean decode, exact duration, A/V sync, loudness/peak). Use it for custom code renderers (NumPy/Pillow/Cairo, ffmpeg) and code-made score on one clock. Its "no frameworks" advice is the skill's opinion, not our rule — Remotion stays fine. Heavy GLSL/volumetric shots are slow here (no GPU).
- 3D (Node template `<workspace>/anim-tools/node`): Three.js + React Three Fiber + drei, **three.quarks** particles, **react-postprocessing** (bloom, blur, vignette), **React Three Rapier** physics, **Tweakpane** live sliders.
- Small animations: **Lottie** for icons and stickers.
- Audio/text: faster-whisper + WhisperX (word-timed captions, pronunciation check), librosa + pydub (beat cuts, audio edits), **Openverse** (api.openverse.org) for copyright-free music/images (check each licence).
- Frames/images: **Pillow** (anim-tools venv and system python3) and **OpenCV** (system `python3` and `<workspace>/bhakti-video/venv`); ffmpeg for cut/join/burn captions/encode.
- Google Flow (Veo) realistic AI video only when the user asks.

## Gemini via Antigravity CLI (`agy`)
- Antigravity CLI `agy` (v1.5.30; install it so it is on your PATH), signed in with your own Google account (Google AI Pro), no API key needed. Config in `~/.config/antigravity` — never delete it. Gemini CLI does NOT work; use `agy`.
- Headless: `agy -p "your prompt"` (default model Gemini 4 Hydrogen). Add `--dangerously-skip-permissions` so it can run commands and write files without stopping.
- Images in: no attach flag — put the image's absolute path in the prompt and it reads the file.
- Built in: web search, and image generation via its image-generator subagent; tell it the exact output path to save to. Good for thumbnails, posters and reference stills (Hindi text rendered correctly in a Dec 14 test).
- Always check its Hindi spelling, numbers and facts before using the output. Videos still default to code animation, not AI images.

## Voice + audio recipe (house standard)
1. Script: short, punchy Hinglish/Hindi lines, tight total length.
2. Voice: Sarvam `bulbul:v4-flash`, speaker `shubh_enhi_ads` (or a devotional voice like `ratan_hi_devotional` if the client needs), temperature 0.7, 48 kHz, `language_code hi-IN`, ONE API call per line, pace 1.1 (1.08 on punch lines). See `tools/voice_sarvam.py`.
3. Gaps: 250 ms between lines, ~290 ms after the hook and before the outro, 500 ms before the CTA.
4. Mix (`tools/mix.py`): voice + 0.22×bandpass(2.5–6 kHz) presence boost; original code-made music ducked under voice (gain 0.6 → 0.2); SFX on cuts at ×0.33; peak 0.9. Only original or copyright-free music.
5. Verify pronunciation: transcribe the final voice with faster-whisper (large-v3-turbo) and check against the script; fix any misread word (respell in Devanagari) before delivering.

## Sarvam credits are shared
All bots spend the same Sarvam balance (Bulbul v4 flash ≈ ₹2 per 1,000 chars, ≈ ₹4 per video). Generate each line once, cache the wav, don't regenerate needlessly. If the balance looks low, tell the user instead of topping up — top-ups only with the user's OK.

## Visual rules
- Code animation by default (Remotion / Three.js / SVG / Lottie / manim). No photo slideshows and no AI-image videos unless the user asks.
- Every video must have its OWN distinct look (palette, fonts, transitions, layout) — never reuse a previous reel's style or make it look template-based.
- Always put the client's own logo/handle in branding and end card.
- 9:16 1080×1920 for reels/shorts; check frames (stills/contact sheet) before delivering.
- Reels the user sends as reference: recreate as an original with a new script and our tools; never re-upload others' content or copy "comment X for DM" CTAs; verify facts live.

## Safety
- Never delete other bots' project folders or renders.
- Deliver drafts for the user's review; post/upload only when the user asks, using your OWN Chrome profile and logins (browser logins are per bot, not shared).
- YouTube/Drive: no changes to channel or account settings.
- Never clone a third person's voice without consent.
