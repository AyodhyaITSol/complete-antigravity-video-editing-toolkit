#!/usr/bin/env python3
"""Labelled contact sheet of a video, for the "look at the frames before delivering" step.

Usage:
  python tools/contact_sheet.py video.mp4 --out sheet.png                       # 12 evenly spaced frames
  python tools/contact_sheet.py video.mp4 --every 1 --cols 6 --out sheet.png    # one frame per second
  python tools/contact_sheet.py video.mp4 --shots shots.json --out sheet.png    # 3 frames per shot (start+2f, middle, end-2f)

shots.json: [{"id":"S1","start":0.0,"end":1.8}, ...] (seconds). Each tile is labelled with its time (and shot id).
Needs ffmpeg/ffprobe on PATH and Pillow. Frames are cut at 9:16 thumbnails (default 240 px wide).
An agent reviewing the sheet sees stills, not motion, and cannot hear the mix: say so in the delivery note."""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def grab(path, t, dest, width):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % t, "-i", path, "-frames:v", "1",
                    "-vf", "scale=%d:-2" % width, dest], check=True)


ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--out", default="sheet.png")
ap.add_argument("--shots", default=None); ap.add_argument("--every", type=float, default=None)
ap.add_argument("--count", type=int, default=12); ap.add_argument("--cols", type=int, default=6)
ap.add_argument("--width", type=int, default=240); ap.add_argument("--fps", type=float, default=30.0)
a = ap.parse_args()
D = duration(a.video)
items = []  # (time, label)
if a.shots:
    for s in json.load(open(a.shots)):
        f2 = 2.0 / a.fps
        for t in (s["start"] + f2, (s["start"] + s["end"]) / 2, max(s["start"], s["end"] - f2)):
            items.append((min(max(t, 0), D - 0.05), "%s %.2fs" % (s["id"], t)))
elif a.every:
    t = 0.0
    while t < D:
        items.append((t, "%.1fs" % t)); t += a.every
else:
    for k in range(a.count):
        t = (k + 0.5) * D / a.count
        items.append((t, "%.1fs" % t))
tmp = tempfile.mkdtemp()
tiles = []
for n, (t, lab) in enumerate(items):
    p = os.path.join(tmp, "f%03d.png" % n)
    grab(a.video, t, p, a.width)
    tiles.append((Image.open(p).convert("RGB"), lab))
tw, th = tiles[0][0].size
cols = a.cols if not a.shots else 3
rows = (len(tiles) + cols - 1) // cols
pad, lab_h = 4, 16
sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + lab_h + pad) + pad), (24, 24, 24))
dr = ImageDraw.Draw(sheet)
font = ImageFont.load_default()
for n, (im, lab) in enumerate(tiles):
    x = pad + (n % cols) * (tw + pad); y = pad + (n // cols) * (th + lab_h + pad)
    sheet.paste(im, (x, y + lab_h))
    dr.text((x + 2, y + 2), lab, fill=(255, 220, 80), font=font)
sheet.save(a.out)
print("%d tiles (%dx%d each) -> %s" % (len(tiles), tw, th, a.out))
