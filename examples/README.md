# Script format

A script is a JSON list, one object per spoken line:

| field | meaning |
|---|---|
| `tts` | what the TTS reads. Devanagari for Hindi words; respell here if Whisper shows a mispronunciation |
| `show` | on-screen caption text (Roman/Hinglish/Devanagari, exactly as you want it displayed) |
| `pace` | 1.1 normal, 1.08 on punch lines |
| `pause` | silence AFTER the line in ms: 250 between lines, ~290 after the hook and before the outro, 500 before the CTA, 0 on the last line |
| `role` | hook / body / punch / outro / cta (used by timeline.py) |

Pipeline: voice_*.py -> assemble.py -> timeline.py -> mix.py -> whisper_check.py -> captions.py -> Remotion render -> ffmpeg mux.
