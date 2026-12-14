# Windows

The kit runs inside **WSL2 (Ubuntu)**; native Windows is not supported (Remotion, Manim, uv all work best on Linux).

1. PowerShell (as normal user): `Set-ExecutionPolicy -Scope Process Bypass; .\setup.ps1`
   - installs WSL2 + Ubuntu if missing (needs admin once, then a reboot), copies nothing, and runs `setup.sh` inside WSL on this folder.
2. Faster: clone the repo inside WSL (`~/complete-antigravity-video-editing-toolkit`) instead of `/mnt/c/...` - file access across the Windows boundary is slow.
3. NVIDIA GPU: install the normal Windows NVIDIA driver; CUDA then works inside WSL2 (`nvidia-smi` in Ubuntu should list the GPU).
4. Rendered videos: open `\\wsl$\Ubuntu\home\<you>\...` in Explorer.
