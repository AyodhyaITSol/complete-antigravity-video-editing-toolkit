#!/usr/bin/env python3
"""Make 6 film-grain overlay PNG frames (270x480, loop them at low opacity over a reel).
Usage: python tools/grain.py public/img   -> public/img/grain0.png ... grain5.png"""
import os, subprocess, sys
import numpy as np
outdir = sys.argv[1] if len(sys.argv) > 1 else "public/img"; os.makedirs(outdir, exist_ok=True)
rng = np.random.default_rng(3)
for k in range(6):
    n = rng.normal(0, 1, (480, 270)); n = (n + np.roll(n, 1, 0) * 0.5 + np.roll(n, 1, 1) * 0.5) / 2
    v = np.clip(128 + n * 70, 0, 255).astype(np.uint8); img = np.dstack([v, v, v, np.full_like(v, 255)])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "270x480", "-i", "-",
                    os.path.join(outdir, "grain%d.png" % k)], input=img.tobytes(), check=True)
print("grain frames ->", outdir)
