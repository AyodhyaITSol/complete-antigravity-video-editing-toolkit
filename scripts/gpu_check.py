#!/usr/bin/env python3
"""GPU availability test for the video kit.
Checks: NVIDIA (nvidia-smi, CUDA via torch), Apple Silicon (MPS), AMD ROCm, Intel/VAAPI,
ffmpeg hardware encoders (NVENC / VideoToolbox / QSV / VAAPI / AMF, with a real 1 s test encode)
and browser WebGL (Remotion's headless Chrome via "npx remotion gpu" when available).
Usage: python scripts/gpu_check.py [--json out.json]   (works with plain system python too)"""
import json, os, platform, shutil, subprocess, sys, tempfile

def run(cmd, timeout=60, cwd=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except Exception as e:  # noqa: BLE001
        return 1, str(e)

R = {"os": platform.system(), "arch": platform.machine(), "python": platform.python_version()}

# NVIDIA
if shutil.which("nvidia-smi"):
    rc, out = run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
    R["nvidia_smi"] = out.strip() if rc == 0 else "error: " + out.strip()[:200]
else:
    R["nvidia_smi"] = None

# torch: CUDA / MPS / ROCm
try:
    import torch  # type: ignore
    R["torch"] = torch.__version__
    R["cuda"] = bool(torch.cuda.is_available())
    R["cuda_devices"] = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())] if R["cuda"] else []
    R["rocm_hip"] = getattr(torch.version, "hip", None)
    R["mps"] = bool(getattr(torch.backends, "mps", None) and torch.backends.mps.is_available())
except Exception as e:  # noqa: BLE001
    R["torch"] = None; R["torch_note"] = "torch not importable here (%s)" % type(e).__name__
    R["cuda"] = False; R["mps"] = False; R["rocm_hip"] = None; R["cuda_devices"] = []
R["rocminfo"] = shutil.which("rocminfo") is not None
R["vaapi_device"] = os.path.exists("/dev/dri/renderD128")
if R["os"] == "Darwin" and R["arch"] == "arm64":
    R["apple_silicon"] = True

# ctranslate2 (faster-whisper backend) CUDA
try:
    import ctranslate2  # type: ignore
    R["ctranslate2_cuda_devices"] = ctranslate2.get_cuda_device_count()
except Exception:  # noqa: BLE001
    R["ctranslate2_cuda_devices"] = None

# ffmpeg hardware encoders (listed AND a real test encode)
R["ffmpeg_hw_encoders"] = {}
if shutil.which("ffmpeg"):
    rc, enc = run(["ffmpeg", "-hide_banner", "-encoders"])
    for name in ["h264_nvenc", "hevc_nvenc", "h264_videotoolbox", "hevc_videotoolbox", "h264_qsv", "h264_vaapi", "h264_amf"]:
        if name not in enc:
            continue
        tmp = os.path.join(tempfile.gettempdir(), "avt_gpu_%s.mp4" % name)
        args = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=640x360:d=1"]
        if name == "h264_vaapi":
            args += ["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload"]
        rc2, out2 = run(args + ["-c:v", name, tmp], timeout=60)
        R["ffmpeg_hw_encoders"][name] = "works" if rc2 == 0 else "listed, test failed"
        if os.path.exists(tmp):
            os.remove(tmp)
else:
    R["ffmpeg"] = None

# Browser WebGL through Remotion (only if the starter is installed)
home = os.environ.get("AVT_HOME") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runtime")
starter = os.path.join(home, "remotion-starter")
if os.path.isdir(os.path.join(starter, "node_modules", "@remotion", "cli")) and shutil.which("npx"):
    rc, out = run(["npx", "remotion", "gpu"], timeout=120, cwd=starter)
    lines = [l.strip() for l in out.splitlines() if any(k in l for k in ("WebGL", "Canvas", "Rasterization", "Video Decode", "Video Encode"))]
    R["chrome_gpu"] = lines[:8] if lines else out.strip()[-300:]
    R["webgl_hardware"] = any("WebGL" in l and "Hardware accelerated" in l for l in lines)
else:
    R["chrome_gpu"] = "skipped (Remotion starter not installed)"
    R["webgl_hardware"] = False

if R.get("cuda") or (R["nvidia_smi"] and not str(R["nvidia_smi"]).startswith("error")):
    best = "nvidia"
elif R.get("rocm_hip") or R["rocminfo"]:
    best = "rocm"
elif R.get("mps") or R.get("apple_silicon"):
    best = "mps"
else:
    best = "cpu"
R["best"] = best

print("=== GPU check ===")
for k in ["os", "arch", "nvidia_smi", "torch", "cuda", "cuda_devices", "mps", "rocm_hip", "rocminfo", "vaapi_device", "ctranslate2_cuda_devices", "ffmpeg_hw_encoders", "webgl_hardware", "chrome_gpu"]:
    if k in R:
        print("%-24s %s" % (k, R[k]))
print("%-24s %s" % ("BEST ACCELERATOR", best.upper()))
advice = {
    "nvidia": "Run scripts/install_gpu_tools.sh nvidia: CUDA torch, faster-whisper/WhisperX on cuda, IndicF5 on GPU, NVENC, Blender (Cycles OptiX).",
    "rocm": "Use ROCm torch wheels (https://pytorch.org) for IndicF5/WhisperX; faster-whisper stays on CPU; Blender HIP works.",
    "mps": "Apple Silicon: torch uses mps automatically (IndicF5, Kokoro); faster-whisper runs on CPU (int8/float32); use h264_videotoolbox; Blender Metal.",
    "cpu": "No GPU: everything in the kit still works on CPU. Use faster-whisper float32 for Hindi, keep 3D light (software WebGL), skip Blender/ComfyUI/Wan/LTX.",
}
print("advice:", advice[best])
if "--json" in sys.argv:
    p = sys.argv[sys.argv.index("--json") + 1]
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    json.dump(R, open(p, "w"), indent=1)
