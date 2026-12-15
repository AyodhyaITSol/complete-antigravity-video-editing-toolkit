# Tool cheat-sheet (after `source runtime/env.sh`)

| Tool | Command |
|---|---|
| Manim | `manim -qh -r 1080,1920 --fps 30 scene.py SceneName` (Devanagari via Pango `Text(..., font="Noto Sans Devanagari")`; LaTeX not installed by default) |
| Remotion | `cp -R runtime/remotion-starter projects/my-reel && cd projects/my-reel && npm install && npx remotion studio`; render `npx remotion render src/index.ts Reel out.mp4` |
| three.js stack | in a project: `npm install three three.quarks @react-three/fiber @react-three/drei @react-three/postprocessing postprocessing @react-three/rapier tweakpane` (never symlink node_modules between projects) |
| three.quarks | update through a BatchedRenderer; emitter inside the scene; v0.18 wants ConstantValue / ConstantColor |
| Rapier in Remotion | step physics with a fixed dt per frame for deterministic renders |
| Tweakpane | Studio/preview only, not in rendered frames |
| EffectCraft | `effectcraft-cli render --out out.mp4 --start 0 --end 2`, `effectcraft-cli render-frame --time 1 --out f.png` |
| lemo-opuscar / anidoodle / mg-styles | use `$AVT_CHROME` (exported as PLAYWRIGHT_CHROME / MG_CHROME) |
| motionmaxxing | `node runtime/repos/motionmaxxing/scripts/render.mjs film/index.html out.mp4`; lint for slop |
| make-the-film (agent skill) | Docs only, nothing to install or run. For a short film / motion piece made end to end, read `runtime/repos/make-the-film/skills/make-the-film/SKILL.md` (57-line five-step workflow: find what happens, proof the biggest doubt, workprint with synced sound, look/name/change, deliver verified) and `TOOLING.md` beside it (GPU notes, ffmpeg decode/loudness/contact-sheet checks). Example briefs: `examples/prompts.md`. Check: `python3 runtime/repos/make-the-film/.github/scripts/check_skill.py` |
| pixelfx | `cd runtime/repos/pixelfx && node tools/list.mjs fire && node tools/render.mjs fire/torch --sheet` |
| librosa beats | `python tools/beats.py music.wav --out src/data/beats.json` |
| Captions | `python tools/captions.py script.json work/voice work/segs.json --out src/data/captions.json` |
| Auto-clip | `python tools/autoclip.py long.mp4 --out clips --n 5 --lang hi` (or repos/openshorts) |
| yt-dlp | `yt-dlp -f "bv*+ba/b" URL` (only for content you have rights to, or as a private reference) |
| Film grain | `python tools/grain.py public/img` |
| Openverse music/SFX | `curl "https://api.openverse.org/v1/audio/?q=flute&license_type=commercial&page_size=5"` |
| Contact sheet QA | `ffmpeg -i out.mp4 -vf "fps=1,scale=270:-1,tile=6x3" -frames:v 1 sheet.png` |
| Story gate | `python tools/script_gate.py story.json` (facts, script, shots; `--strict` fails on warnings); `python tools/story_to_script.py story.json --out script.json` |
| Sound on words | `python tools/events_to_timeline.py work/captions.json events.json --out work/timeline.json --frames-out work/events_frames.json` |
| Review frames | `python tools/contact_sheet.py out.mp4 --out sheet.png` (`--every 1`, or `--shots shots.json` for 3 frames per shot) |
| Final delivery check | `python tools/final_qa.py final.mp4 [--duration 40]` (decode, streams, size, loudness, true peak, black/frozen frames) |
| Environment check | `python3 scripts/check_env.py` (read-only, works before setup.sh) |