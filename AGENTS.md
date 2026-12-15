# Instructions for AI agents (Google Antigravity `agy` or Grok Bot)

Written for Antigravity (`agy`, free plan works with a weekly limit; Google AI Pro refreshes every 5 hours) or Grok Bot as the agent. No paid Claude plan is needed. Any other agent that reads AGENTS.md should be able to follow it too, but only the two named above have been tried.

You are working inside the **Complete Antigravity Video Editing Tool Kit**.

## Setup
- First time: run `./setup.sh` (`--all` when `scripts/gpu_check.sh` reports a GPU). It is idempotent; on failure read `runtime/logs/setup-*.log`, fix, re-run.
- Every shell: `source runtime/env.sh` (activates the venv, PATH, Chrome path for Playwright tools, loads `.env`).
- Done = `scripts/self_test.sh` prints `FAIL 0`.

## Where things are
- Our scripts: `tools/` (voice, assemble, timeline, mix, whisper_check, captions, beats, grain, autoclip).
- Remotion starter: `runtime/remotion-starter/`. Copy it to a NEW folder per video (`cp -R runtime/remotion-starter projects/<name>`, then `npm install` there).
- Upstream skills/style libraries: `runtime/repos/<name>/` - read their SKILL.md / README before using.
  Style sources: `lemo-opuscar` (99 film styles), `mg-styles-15`, `opus-motion-library`, `animation-styles`, `huashu-art-motion`, `anidoodle`.
- Prompt library: `prompts/`. Docs: `docs/`.
- Story-first workflow (true-story and explainer reels): `docs/WORKFLOW.md`, `docs/STORY-AND-FACTS.md`, prompt `prompts/13-true-story-reel.md`.
- Checks you can run any time (they only read): `scripts/check_env.py` (is this machine ready), `tools/script_gate.py` (story/script/shots), `tools/final_qa.py` (the final mp4), `tools/contact_sheet.py` (frames to look at).
- Sync sound to speech: `tools/events_to_timeline.py` pins SFX and picture hits to spoken words.

## Rules
1. Each video must have its own distinct visual style (palette, fonts, transitions, layout). Never reuse a previous video's look.
2. Code animation by default; AI images/video only if the user asks.
3. Audio recipe in docs/AUDIO.md (pace 1.1 / 1.08 punch, gaps 250 / ~290 / 500 ms before CTA, presence boost 2.5-6 kHz, music ducked 0.6 -> 0.2, SFX x0.33, peak 0.9).
4. Verify Hindi pronunciation with `tools/whisper_check.py` (large-v3-turbo) before delivering; respell words in the `tts` field.
5. Check frames (stills / contact sheet) before delivering. 1080x1920 for reels.
6. Music: original (tools/mix.py generates one) or copyright-free with a checked licence.
7. Never clone a voice without the owner's consent. Never re-upload others' videos.
8. Never print, log or commit API keys. Keys live only in `.env`.
9. Do not post or upload anywhere unless the user explicitly asks.
10. CPU-only machine: keep 3D light (software WebGL), use float32 for Hindi Whisper.
11. Facts first: write the fact sheet (every number, date, name with a source) before the script, run `tools/script_gate.py`, and get the script approved before generating any voice. A script change after the voice is locked costs a full re-time.
12. Lock the voice, then cut picture and sound to its word timings (`tools/captions.py`, `tools/events_to_timeline.py`). Never guess seconds.
13. Look at the frames yourself (`tools/contact_sheet.py`) and run `tools/final_qa.py` on the exact file you deliver. Say plainly that you reviewed stills, not motion, and could not hear the mix; list known weak points.
14. Report honestly: what you ran, what passed, what you could not check.
