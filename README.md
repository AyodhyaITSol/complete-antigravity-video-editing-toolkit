# Complete Antigravity Video Editing Tool Kit

A full **code-first video production kit** for reels, shorts and long videos: Remotion, Manim, three.js,
the best open-source motion/style libraries (incl. **Lemo Opuscar - 99 film styles**), Hindi/Indic voice
(Sarvam Bulbul, **AI4Bharat IndicF5**, Kokoro, edge-tts), a house audio mix, Whisper pronunciation checks,
long-video-to-shorts auto-clipping, a GPU test with GPU tools, and a ready-to-paste **prompt library**
for AI agents (Google Antigravity `agy` or Grok Bot; no paid Claude plan needed).

One command sets everything up on a new computer and finishes with a self-test that renders a tiny video.

> Status: the scripts were written and syntax-checked but have **not yet been run end-to-end** on a clean machine.
> Run them on a fresh machine/VM first and report problems.

---

## Quick start

```bash
git clone https://github.com/<you>/complete-antigravity-video-editing-toolkit.git
cd complete-antigravity-video-editing-toolkit
cp .env.example .env          # fill in only the keys you have (all optional)
./setup.sh                    # everything that runs on CPU + self-test
# or: ./setup.sh --all        # + IndicF5, GPU tools if a GPU is found, model downloads
source runtime/env.sh         # every new terminal
```

Windows: use WSL2 (Ubuntu) - run `setup.ps1` in PowerShell, it installs WSL if needed and runs `setup.sh` inside it. See [docs/WINDOWS.md](docs/WINDOWS.md).

### Let an AI agent do the setup
Paste this into Antigravity (`agy -p "..." --dangerously-skip-permissions `; the free plan works with a weekly limit, Google AI Pro refreshes every 5 hours) or Grok Bot, opened in the cloned folder:

> Read AGENTS.md and README.md. Run ./setup.sh (add --all if gpu_check finds a GPU). If any step fails,
> read runtime/logs/*.log, fix the cause, and re-run (setup is idempotent). Finish when
> scripts/self_test.sh prints FAIL 0, then show me runtime/selftest/final.mp4 and the PASS/FAIL table.

---

## हिंदी में क्विक-स्टार्ट

1. यह फ़ोल्डर अपने कंप्यूटर पर डाउनलोड या `git clone` करें।
2. `.env.example` की कॉपी `.env` नाम से बनाएँ और जो API keys आपके पास हैं (Sarvam, ElevenLabs, Hugging Face) वही भरें। यह फ़ाइल कभी GitHub पर न डालें।
3. टर्मिनल में `./setup.sh` चलाएँ। यह एक ही बार में सारे टूल, लाइब्रेरी और स्टाइल रिपॉज़िटरी इंस्टॉल करेगा और आख़िर में एक छोटा टेस्ट वीडियो बनाकर हर टूल का PASS/FAIL दिखाएगा।
4. GPU है तो `./setup.sh --all` चलाएँ। GPU की जाँच अलग से `scripts/gpu_check.sh` से कर सकते हैं।
5. Windows पर PowerShell में `setup.ps1` चलाएँ (यह WSL2 में सेटअप करता है)।
6. वीडियो बनाने के लिए `prompts/` फ़ोल्डर से सही प्रॉम्प्ट कॉपी करके अपने AI एजेंट (Antigravity `agy` या Grok Bot) को दें। इसके लिए किसी paid Claude plan की ज़रूरत नहीं है।
7. नियम: हर वीडियो का लुक अलग हो, संगीत सिर्फ़ अपना या कॉपीराइट-फ़्री हो, और किसी की आवाज़ उसकी अनुमति के बिना क्लोन न करें। हिंदी आवाज़ का उच्चारण हर बार Whisper से जाँचें।
8. हर final output `output/` फ़ोल्डर में ही रखें। Prompt में YouTube या Instagram का reference link हो तो पहले `python tools/fetch_reference.py "<URL>"` से उसे डाउनलोड करके देखें; reference सिर्फ़ पढ़ने/समझने के लिए है, उसे original की तरह नए script और नए look से बनाएँ।

---

## What is inside

| Path | What |
|---|---|
| `setup.sh` | One-shot installer (Linux / macOS / WSL2). Idempotent. `--help` for options |
| `setup.ps1` | Windows launcher (WSL2) |
| `scripts/gpu_check.sh/.py` | GPU test: nvidia-smi, CUDA (torch), Apple MPS, ROCm, VAAPI, ffmpeg NVENC/VideoToolbox/QSV test encodes, Chrome WebGL |
| `scripts/install_gpu_tools.sh` | CUDA torch, faster-whisper on GPU, Blender + Blender skills/MCP, NVENC notes, optional ComfyUI (Wan 2.2 / LTX) |
| `scripts/install_indicf5.sh` | IndicF5 in its own venv (+ Hugging Face gating notes) |
| `scripts/self_test.sh` | Renders a tiny test video and prints PASS / FAIL / SKIP per tool |
| `scripts/clone_repos.sh` + `repos.txt` | Clones the upstream open-source repos (not vendored) |
| `tools/` | Our pipeline scripts: `voice_sarvam.py`, `voice_edge.py`, `voice_kokoro.py`, `indicf5_tts.py`, `assemble.py`, `timeline.py`, `mix.py`, `whisper_check.py`, `captions.py`, `beats.py`, `grain.py`, `autoclip.py`, `fetch_reference.py` |
| `output/` | Every final output (final video, thumbnail, poster, delivered files). Contents are git-ignored; only `.gitkeep` is committed |
| `references/` | Downloaded reference videos for study (created on demand, git-ignored) |
| `templates/` | Remotion starter (9:16) and the three.js/R3F package template |
| `prompts/` | Agent prompt library for whole workflows |
| `docs/` | `AUDIO.md`, `GPU.md`, `AGY.md`, `STYLES.md`, `TOOLS.md`, `WINDOWS.md` |
| `skills/video-toolkit/SKILL.md` | The original agent skill this kit was built from (paths there refer to the original shared Linux box) |
| `AGENTS.md` / `GEMINI.md` / `CLAUDE.md` | Instructions an agent reads automatically (all three point to `AGENTS.md`; no Claude plan is needed) |
| `THIRD_PARTY.md` | Every upstream project, URL and licence |

Everything installs under `runtime/` (or `$AVT_HOME`): `venv/`, `venv-indicf5/`, `node/`, `remotion-starter/`, `repos/`, `effectcraft/`, `bin/`, `logs/`, `selftest/`. Delete `runtime/` to uninstall.

## What setup.sh installs

- **System**: git, curl, ffmpeg, cairo/pango (Manim), Noto Devanagari fonts, espeak-ng, Node.js 22 (if < 20), [uv](https://github.com/astral-sh/uv) (it fetches Python 3.12 itself).
- **Python venv**: Manim, faster-whisper, WhisperX + torch (CPU wheels unless NVIDIA), librosa, edge-tts, Kokoro, yt-dlp, Instaloader, Playwright, jiwer.
- **Node**: three, three.quarks, @react-three/fiber, drei, postprocessing, rapier, tweakpane; a Remotion 4 starter + Remotion's headless Chrome.
- **EffectCraft** 0.26.0 prebuilt release (Linux x86_64/aarch64, macOS CLI).
- **Repos** (groups `core,styles,clip` by default; `gpu` with `--all`): see the table below.
- **Optional**: IndicF5 (`--with-indicf5`), GPU tools (auto), ComfyUI (`--with-comfyui`), Whisper large-v3-turbo + Hindi wav2vec2 (`--with-models`).
- **Antigravity CLI (`agy`)** is detected, not installed: get it from https://antigravity.google/docs/cli/getting-started and sign in once.

## Upstream libraries (cloned by the script)

All URLs verified on GitHub on 14 Dec 2026. Licences in [THIRD_PARTY.md](THIRD_PARTY.md).

| Library | URL | Use |
|---|---|---|
| Lemo Opuscar | https://github.com/lemomo-ai/lemo-opuscar | 99 film styles in code (style prompts + demo films) |
| opus-motion-library | https://github.com/GovinduSasanka/opus-motion-library | 615+ motion graphics components |
| animation-styles | https://github.com/deenukhan/animation-styles | 39 Remotion animation styles |
| remotion-captions-themes | https://github.com/vshukla7/remotion-captions-themes | Word-level animated caption themes |
| mg-styles-15 | https://github.com/Vincentwei1021/mg-styles-15 | 15 motion-graphics styles |
| video-shotcraft | https://github.com/Vincentwei1021/video-shotcraft | Product promo shot recipes for Remotion |
| cinetic | https://github.com/Leonxlnx/cinetic | Cinematic launch films in Remotion |
| huashu-art-motion | https://github.com/alchaincyf/huashu-art-motion | Art-style animation engine |
| anidoodle | https://github.com/alexgreensh/anidoodle | Hand-drawn doodle animation |
| motionmaxxing | https://github.com/Tejashmakwana/motionmaxxing | Motion QA gates (anti "AI slop") |
| reanimate | https://github.com/NiazMorshed2007/reanimate | Rebuild a reference animation in code |
| motion-design-skill | https://github.com/LottieFiles/motion-design-skill | Timing/easing principles |
| pixelfx | https://github.com/patch-gg/pixelfx | 244 pixel-art VFX |
| Remotion skills | https://github.com/remotion-dev/skills | Official Remotion agent skills |
| make-the-film | https://github.com/JamesDimachkie/make-the-film | Agent skill: five-step workflow for short films made end to end (Apache-2.0) |
| EffectCraft | https://github.com/storytold/effectcraft | Rust compositing/effects (prebuilt release) |
| openshorts | https://github.com/mutonby/openshorts | AI long-video -> shorts (OpusClip alternative, active) |
| AI-Youtube-Shorts-Generator | https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator | OpusClip-style shorts generator (active) |
| ClipsAI | https://github.com/ClipsAI/clipsai | Clip-finding library (last commit Jan 2024) |
| blender-skills (gpu) | https://github.com/arjun988/blender-skills | 94 Blender agent skills |
| mcp-for-blender (gpu) | https://github.com/ahujasid/mcp-for-blender | Blender MCP (GPL-3.0) |
| F5-TTS (gpu) | https://github.com/SWivid/F5-TTS | Base model code of IndicF5 |

Python/npm packages: Remotion, Manim, faster-whisper, WhisperX, librosa, Kokoro, edge-tts, IndicF5, three.js ecosystem, yt-dlp, Instaloader - links in THIRD_PARTY.md.

## The pipeline (short)

```bash
source runtime/env.sh
P=work/myreel; mkdir -p $P
python tools/voice_sarvam.py script.json $P/voice          # or voice_edge.py / voice_kokoro.py / indicf5_tts.py
python tools/assemble.py script.json $P/voice --out $P/voice.wav --segs $P/segs.json
python tools/whisper_check.py script.json $P/voice.wav      # fix mispronounced words, regenerate those lines
python tools/timeline.py $P/segs.json --out $P/timeline.json
python tools/mix.py --voice $P/voice.wav --timeline $P/timeline.json --out $P/mix.wav
python tools/captions.py script.json $P/voice $P/segs.json --out <remotion-project>/src/data/captions.json
# build the visuals in a NEW Remotion project with its own look, render, then:
mkdir -p output
ffmpeg -i render.mp4 -i $P/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest output/myreel.mp4
```

Details: [docs/AUDIO.md](docs/AUDIO.md), [docs/TOOLS.md](docs/TOOLS.md), prompts in [prompts/](prompts/).

## Reference links (YouTube / Instagram)

When a prompt gives a YouTube or Instagram link as a reference, download it and watch/analyse it before writing the script:

```bash
source runtime/env.sh
python tools/fetch_reference.py "https://www.youtube.com/shorts/<ID>"        # YouTube: yt-dlp
python tools/fetch_reference.py "https://www.instagram.com/reel/<CODE>/"     # Instagram: Instaloader (yt-dlp fallback)
instaloader -- -Dg7RiYWiY5_                                                  # Instaloader directly: single reel by shortcode
```

`tools/fetch_reference.py` detects YouTube vs Instagram, saves into `references/<platform>-<id>/` and, with ffmpeg, also writes `audio.wav` (for a faster-whisper transcript), `frames/` (one frame per second) and a contact sheet `frames.jpg`. It prints every saved path.

- Public posts download anonymously. Instagram may ask for a login, rate-limit, or restrict a post to certain audiences; then retry with `--login <your-instagram-username>` (create your own session once with `instaloader --login <your-instagram-username>`), or pass `--cookies <cookies.txt>`.
- YouTube sometimes answers "Sign in to confirm you're not a bot"; retry, or pass `--cookies <cookies.txt>` exported from your own browser.
- Session files and cookies are git-ignored. Never commit or share them, and never put passwords in the repo.
- References are for study only: remake them as originals (new script, new look, our tools). Never reuse their footage or audio.

## House rules (baked into the prompts)

1. **Every video gets its own look** - palette, fonts, layout, transitions. Never reuse a previous video's style; never look template-made.
2. Code animation by default (Remotion / three.js / SVG / Lottie / Manim). AI-generated images/video only when asked.
3. Only original or copyright-free music; check each licence.
4. Hindi voice: verify pronunciation with Whisper before delivering.
5. Voice cloning (IndicF5 / F5 / XTTS) only with your own voice or the speaker's consent.
6. Reference reels: recreate as an original (new script, our tools). Never re-upload someone else's video.
7. Keys only in `.env`, never in code or commits.
8. **Every final output goes into `output/`** (repo root), e.g. `output/<project-name>.mp4`.
9. Reference links: download with `tools/fetch_reference.py`, watch before scripting, study only.

## Secrets

`.env` is git-ignored. Only `.env.example` (empty placeholders) is committed. Variables: `SARVAM_API_KEY`, `ELEVENLABS_API_KEY`, `HF_TOKEN` (+ optional `OPENAI_API_KEY` / `GEMINI_API_KEY` for the auto-clipping repos that need an LLM).

## Licence

Our own files: MIT ([LICENSE](LICENSE)). Upstream projects keep their own licences ([THIRD_PARTY.md](THIRD_PARTY.md)); note Remotion's company licence and Lemo Opuscar's CC BY-NC docs.
