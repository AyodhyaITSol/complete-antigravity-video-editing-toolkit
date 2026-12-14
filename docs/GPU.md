# GPU: test, tools, fallbacks

```bash
bash scripts/gpu_check.sh            # prints a table + BEST ACCELERATOR + advice; --json out.json
bash scripts/install_gpu_tools.sh nvidia|rocm|mps   # setup.sh calls this automatically when a GPU is found
```

What gpu_check tests: `nvidia-smi`, torch CUDA + device names, Apple MPS, ROCm (HIP / rocminfo), `/dev/dri` (VAAPI),
CTranslate2 CUDA devices (faster-whisper), ffmpeg hardware encoders with a real 1-second encode
(h264_nvenc, hevc_nvenc, h264_videotoolbox, h264_qsv, h264_vaapi, h264_amf), and Chrome WebGL via `npx remotion gpu`.

| Tool | With GPU | CPU fallback |
|---|---|---|
| torch (WhisperX, IndicF5, Kokoro) | CUDA wheels (cu128) / ROCm wheels / MPS automatically | CPU wheels |
| faster-whisper | `device="cuda", compute_type="float16"` (needs cuBLAS + cuDNN 9, installed by install_gpu_tools.sh) | `cpu` + `float32` (Hindi) |
| IndicF5 / F5-TTS | seconds per line on CUDA/MPS | tens of seconds per line |
| ffmpeg encode | `-c:v h264_nvenc -preset p5 -cq 19`, Mac `-c:v h264_videotoolbox -b:v 12M` | `-c:v libx264 -crf 18` |
| Remotion / three.js | `Config.setChromiumOpenGlRenderer('angle')` (or `'vulkan'`) for hardware WebGL | `'swangle'` software WebGL (keep 3D light) |
| Blender | Cycles with OptiX/CUDA, HIP, Metal; `repos/blender-skills` + `repos/mcp-for-blender` | Eevee/Cycles CPU is slow; prefer three.js |
| ComfyUI + Wan 2.2 / LTX-Video / LTX-2 | `./setup.sh --with-comfyui`, 12-24 GB+ VRAM | not practical |

Blender headless render: `blender -b scene.blend -E CYCLES -o //frames/f_#### -a -- --cycles-device OPTIX`.
NVENC missing in your ffmpeg? Use a build with it (e.g. https://github.com/BtbN/FFmpeg-Builds/releases).
AI video (Wan/LTX) output counts as realistic AI video: disclose it where platforms require.
