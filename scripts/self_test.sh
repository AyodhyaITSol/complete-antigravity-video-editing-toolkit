#!/usr/bin/env bash
# Self-test: renders a tiny test video with every installed tool and prints PASS / FAIL / SKIP per tool.
# Output: $AVT_HOME/selftest/ (final.mp4 = Remotion visuals + kit voice + house mix)
set -uo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
export AVT_HOME AVT_KIT="$KIT_DIR"
# shellcheck disable=SC1091
[ -f "$AVT_HOME/env.sh" ] && . "$AVT_HOME/env.sh"
OUT="$AVT_HOME/selftest"; mkdir -p "$OUT"
PY="$AVT_HOME/venv/bin/python"
REPORT="$OUT/report.txt"; : >"$REPORT"
NPASS=0; NFAIL=0; NSKIP=0

t() {  # t <name> <command...>
  local name="$1"; shift
  local start; start=$(date +%s)
  if "$@" >"$OUT/$name.log" 2>&1; then
    printf '  %-20s \033[1;32mPASS\033[0m  (%ss)\n' "$name" "$(( $(date +%s) - start ))"; echo "PASS $name" >>"$REPORT"; NPASS=$((NPASS+1))
  else
    printf '  %-20s \033[1;31mFAIL\033[0m  see %s\n' "$name" "$OUT/$name.log"; echo "FAIL $name" >>"$REPORT"; NFAIL=$((NFAIL+1))
  fi
}
skip() { printf '  %-20s \033[1;33mSKIP\033[0m  %s\n' "$1" "$2"; echo "SKIP $1 ($2)" >>"$REPORT"; NSKIP=$((NSKIP+1)); }
pyhas() { [ -x "$PY" ] && "$PY" -c "import $1" >/dev/null 2>&1; }

echo "=== Complete Antigravity Video Editing Tool Kit - self-test ==="
echo "output: $OUT"

t ffmpeg ffmpeg -v error -y -f lavfi -i "testsrc2=s=540x960:d=1:r=30" -c:v libx264 -pix_fmt yuv420p "$OUT/ffmpeg_test.mp4"
t python_core "$PY" -c "import numpy, scipy, soundfile, librosa, PIL; print('ok')"

if pyhas manim; then
  cat >"$OUT/manim_scene.py" <<'PY'
from manim import *
class SelfTest(Scene):
    def construct(self):
        t = Text("नमस्ते Video Kit", font="Noto Sans Devanagari", font_size=40)
        self.play(Write(t), run_time=0.8)
PY
  t manim "$PY" -m manim -ql --fps 15 --disable_caching --media_dir "$OUT/manim" "$OUT/manim_scene.py" SelfTest
else skip manim "not installed"; fi

t librosa_beats "$PY" "$KIT_DIR/tools/beats.py" --selftest

# voice: edge-tts (online) -> kokoro (offline) -> synthetic tone
VOICE_OK=0
if pyhas edge_tts; then
  if t voice_edge_tts "$PY" "$KIT_DIR/tools/voice_edge.py" "$KIT_DIR/examples/selftest_script.json" "$OUT/voice"; then VOICE_OK=1; fi
else skip voice_edge_tts "edge-tts not installed"; fi
if pyhas kokoro; then
  t voice_kokoro "$PY" "$KIT_DIR/tools/voice_kokoro.py" "$KIT_DIR/examples/selftest_script.json" "$OUT/voice_kokoro"
  if [ "$VOICE_OK" = 0 ] && [ -f "$OUT/voice_kokoro/s00.wav" ]; then rm -rf "$OUT/voice"; cp -R "$OUT/voice_kokoro" "$OUT/voice"; VOICE_OK=1; fi
else skip voice_kokoro "kokoro not installed (--no-kokoro?)"; fi
if [ "$VOICE_OK" = 0 ]; then
  t voice_synthetic "$PY" "$KIT_DIR/tools/assemble.py" --make-test-tones "$KIT_DIR/examples/selftest_script.json" "$OUT/voice"
fi

t assemble "$PY" "$KIT_DIR/tools/assemble.py" "$KIT_DIR/examples/selftest_script.json" "$OUT/voice" --out "$OUT/voice.wav" --segs "$OUT/segs.json"
t timeline "$PY" "$KIT_DIR/tools/timeline.py" "$OUT/segs.json" --out "$OUT/timeline.json"
t house_mix "$PY" "$KIT_DIR/tools/mix.py" --voice "$OUT/voice.wav" --timeline "$OUT/timeline.json" --out "$OUT/mix.wav" --music-out "$OUT/music.wav"

if pyhas faster_whisper && [ "$VOICE_OK" = 1 ]; then
  t whisper_check "$PY" "$KIT_DIR/tools/whisper_check.py" "$KIT_DIR/examples/selftest_script.json" "$OUT/voice.wav" --model "${AVT_TEST_WHISPER:-small}" --report "$OUT/whisper_check.json" --min-score 0.5
else skip whisper_check "needs faster-whisper + a real voice"; fi

if pyhas whisperx; then t whisperx_import "$PY" -c "import whisperx; print('ok')"; else skip whisperx_import "not installed (--no-ml?)"; fi
if pyhas torch; then t torch "$PY" -c "import torch; print(torch.__version__, 'cuda', torch.cuda.is_available())"; else skip torch "not installed"; fi

if [ -d "$AVT_HOME/node/node_modules/three.quarks" ]; then
  t node_three bash -c "cd '$AVT_HOME/node' && node --input-type=module -e \"import * as T from 'three'; import * as Q from 'three.quarks'; await import('@react-three/fiber'); await import('tweakpane').catch(()=>{}); await import('@dimforge/rapier3d-compat'); console.log('three', T.REVISION, 'quarks', Object.keys(Q).length)\""
else skip node_three "node template not installed"; fi

R="$AVT_HOME/remotion-starter"
if [ -d "$R/node_modules/remotion" ]; then
  t remotion_render bash -c "cd '$R' && npx remotion render src/index.ts SelfTest '$OUT/remotion.mp4' --frames=0-44 --log=error"
else skip remotion_render "Remotion starter not installed"; fi

if [ -f "$OUT/remotion.mp4" ] && [ -f "$OUT/mix.wav" ]; then
  t final_video bash -c "ffmpeg -v error -y -i '$OUT/remotion.mp4' -i '$OUT/mix.wav' -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest '$OUT/final.mp4' && ffprobe -v error -show_entries stream=codec_type -of csv=p=0 '$OUT/final.mp4' | sort | tr '\n' ' ' | grep -q 'audio video'"
elif [ -f "$OUT/ffmpeg_test.mp4" ] && [ -f "$OUT/mix.wav" ]; then
  t final_video bash -c "ffmpeg -v error -y -i '$OUT/ffmpeg_test.mp4' -i '$OUT/mix.wav' -map 0:v -map 1:a -c:v copy -c:a aac -shortest '$OUT/final.mp4'"
else skip final_video "needs a video + mix"; fi

t yt_dlp "$PY" -m yt_dlp --version

if [ -d "$AVT_HOME/repos" ]; then
  t repos bash -c "n=\$(find '$AVT_HOME/repos' -mindepth 2 -maxdepth 2 -name .git | wc -l); echo \"\$n repos\"; [ \"\$n\" -ge 1 ]"
else skip repos "not cloned (--no-repos)"; fi

if [ -x "$AVT_HOME/bin/effectcraft-cli" ]; then
  t effectcraft bash -c "'$AVT_HOME/bin/effectcraft-cli' --help >/dev/null 2>&1 || '$AVT_HOME/bin/effectcraft-cli' --version"
else skip effectcraft "not installed"; fi

AGY="$(command -v agy || true)"; [ -z "$AGY" ] && [ -x "$HOME/.local/bin/agy" ] && AGY="$HOME/.local/bin/agy"
if [ -n "$AGY" ]; then t agy_cli "$AGY" --version; else skip agy_cli "Antigravity CLI not installed (optional)"; fi

if [ -x "$AVT_HOME/venv-indicf5/bin/python" ]; then
  t indicf5_package "$AVT_HOME/venv-indicf5/bin/python" -c "import f5_tts, transformers; print('ok')"
else skip indicf5_package "not installed (use --with-indicf5)"; fi

t gpu_check "$PY" "$KIT_DIR/scripts/gpu_check.py" --json "$OUT/gpu.json"
grep -E "BEST ACCELERATOR|advice" "$OUT/gpu_check.log" | sed 's/^/  /'

echo "---------------------------------------------------------------"
echo "  PASS $NPASS   FAIL $NFAIL   SKIP $NSKIP      report: $REPORT"
[ -f "$OUT/final.mp4" ] && echo "  test video: $OUT/final.mp4"
[ "$NFAIL" = 0 ]
