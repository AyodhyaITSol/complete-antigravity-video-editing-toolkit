# Audio: voices, house mix, pronunciation check

## House recipe (copy it for every video)
1. **Script**: short, punchy lines (Hinglish/Hindi). Tight total length.
2. **Voice**: one TTS call per line. Pace **1.1**, **1.08** on punch lines.
3. **Gaps** (`pause` in the script, ms after the line): **250** between lines, **~290** after the hook and before the outro, **500** before the CTA.
4. **Mix** (`tools/mix.py`): voice + **0.22 x bandpass 2.5-6 kHz** presence boost; music ducked under the voice **0.6 -> 0.2**; SFX on cuts **x0.33**; normalise to **peak 0.9**; 48 kHz.
5. **Check**: `tools/whisper_check.py` with `large-v3-turbo`; respell mispronounced words in Devanagari in `tts` and regenerate only those lines.

## Voice options
| Engine | Run | Cost / notes |
|---|---|---|
| **Sarvam Bulbul v4 flash** (default) | `python tools/voice_sarvam.py script.json work/voice --speaker shubh_enhi_ads` | Paid API (~Rs 2 per 1,000 chars). Model `bulbul:v4-flash`, temperature 0.7, 48 kHz, `hi-IN`. Devotional voice e.g. `ratan_hi_devotional`. Cached per line |
| **IndicF5** (AI4Bharat) | `runtime/venv-indicf5/bin/python tools/indicf5_tts.py --script script.json --ref-audio me.wav --ref-text "..." --out work/voice --i-have-consent` | Free, local. Voice comes from a reference clip: **only your own or consented voice**. Gated HF model (accept terms + HF_TOKEN). Slow on CPU (tens of seconds per line), fast on GPU |
| **Kokoro-82M** | `python tools/voice_kokoro.py script.json work/voice --voice hm_omega` | Free, offline, Apache-2.0. Hindi voices hm_omega, hm_psi, hf_alpha, hf_beta. Less natural than Sarvam |
| **edge-tts** | `python tools/voice_edge.py script.json work/voice --voice hi-IN-MadhurNeural` | Free, online (Microsoft). Good for drafts/tests |
| ElevenLabs | API (`ELEVENLABS_API_KEY`) | Paid; good for English/SFX |

## IndicF5 install and use
```bash
./setup.sh --with-indicf5          # or: bash scripts/install_indicf5.sh
# 1. https://huggingface.co/ai4bharat/IndicF5 -> log in -> accept the terms (gated, auto-approved)
# 2. put HF_TOKEN=... in .env
source runtime/env.sh
runtime/venv-indicf5/bin/python tools/indicf5_tts.py \
  --text "नमस्ते! आज हम एक नई कहानी सुनेंगे।" \
  --ref-audio my_voice_8s.wav --ref-text "exact words I said in the clip" \
  --out work/voice --pace 1.1 --i-have-consent
```
Reference clip: 5-10 s, clean, one speaker, no music. The output follows the reference's voice and style.

## Then
```bash
python tools/assemble.py script.json work/voice --out work/voice.wav --segs work/segs.json
python tools/whisper_check.py script.json work/voice.wav --model large-v3-turbo
python tools/timeline.py work/segs.json --out work/timeline.json        # edit SFX times to match visuals
python tools/mix.py --voice work/voice.wav --timeline work/timeline.json --out work/mix.wav [--music cc0_track.wav]
python tools/beats.py work/music.wav --out src/data/beats.json          # optional: cut on beats
```
Music: mix.py writes an original code-made score when `--music` is not given. External music must be
original or copyright-free (CC0 / CC BY with credit; search https://openverse.org with license_type=commercial).

## Whisper notes
- CPU: `compute_type float32` for Hindi (int8 gave garbage Hindi in WhisperX tests). GPU: float16.
- Models: `small` for captions timing, `large-v3-turbo` for QA. WhisperX adds wav2vec2 word alignment (Hindi: `theainerd/Wav2Vec2-large-xlsr-hindi`):
  `whisperx work/voice.wav --model small --language hi --device cpu --compute_type float32 --output_format json`
