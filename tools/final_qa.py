#!/usr/bin/env python3
"""Delivery check of the FINAL file (not the project): run it on the exact mp4 you are going to send or upload.

Usage: python tools/final_qa.py final.mp4 [--size 1080x1920] [--duration 40 --tol 2] [--lufs -14 --lufs-tol 2]
                                [--max-peak -1.0] [--json report.json]

Checks: file decodes without errors; one h264 video + one audio stream; size; duration (optional target);
audio/video length match; integrated loudness and true peak (ffmpeg ebur128; AAC encoding can add about 1 dB, so check the encoded file); black frames and frozen
picture inside the video (not just at the ends). Prints PASS / WARN / FAIL per line, exit code 1 on any FAIL.
It cannot judge pronunciation (use tools/whisper_check.py) or taste: still watch the film once yourself.
Needs ffmpeg + ffprobe. Pure standard library."""
import argparse, json, re, subprocess, sys


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("--size", default="1080x1920")
ap.add_argument("--duration", type=float, default=None); ap.add_argument("--tol", type=float, default=2.0)
ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--lufs-tol", type=float, default=2.0)
ap.add_argument("--max-peak", type=float, default=-1.0)
ap.add_argument("--json", default=None)
a = ap.parse_args()
rows = []


def add(level, name, msg):
    rows.append({"level": level, "check": name, "detail": msg})


pr = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", a.video])
if pr.returncode:
    print("FAIL probe  ffprobe could not read the file:", pr.stderr.strip()[:200]); sys.exit(1)
info = json.loads(pr.stdout)
V = [s for s in info["streams"] if s["codec_type"] == "video"]
A = [s for s in info["streams"] if s["codec_type"] == "audio"]
add("PASS" if len(V) == 1 and V[0]["codec_name"] == "h264" else "FAIL", "video stream", "%d video stream(s): %s" % (len(V), ",".join(s["codec_name"] for s in V)))
add("PASS" if len(A) == 1 else "FAIL", "audio stream", "%d audio stream(s): %s" % (len(A), ",".join(s["codec_name"] for s in A)))
if V:
    got = "%dx%d" % (V[0]["width"], V[0]["height"])
    add("PASS" if got == a.size else "FAIL", "size", "%s (want %s)" % (got, a.size))
    if V[0].get("pix_fmt") != "yuv420p":
        add("WARN", "pix_fmt", "%s: some phones/players need yuv420p" % V[0].get("pix_fmt"))
dur = float(info["format"]["duration"])
add("INFO", "duration", "%.2f s, %.1f MB" % (dur, float(info["format"].get("size", 0)) / 1e6))
if a.duration is not None:
    add("PASS" if abs(dur - a.duration) <= a.tol else "FAIL", "duration target", "%.2f s vs %.1f +-%.1f" % (dur, a.duration, a.tol))
if V and A and V[0].get("duration") and A[0].get("duration"):
    d = abs(float(V[0]["duration"]) - float(A[0]["duration"]))
    add("PASS" if d < 0.15 else "WARN", "A/V length", "video %.2f s, audio %.2f s (diff %.2f s)" % (float(V[0]["duration"]), float(A[0]["duration"]), d))

dec = run(["ffmpeg", "-v", "error", "-i", a.video, "-f", "null", "-"])
add("PASS" if not dec.stderr.strip() else "FAIL", "clean decode", "no decode errors" if not dec.stderr.strip() else dec.stderr.strip().splitlines()[0][:150])

if A:
    ld = run(["ffmpeg", "-nostats", "-i", a.video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"]).stderr
    summ = ld[ld.rfind("Summary:"):] if "Summary:" in ld else ""
    mi = re.search(r"I:\s+(-?[\d.]+) LUFS", summ); mp = re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ)
    if mi:
        i = float(mi.group(1))
        add("PASS" if abs(i - a.lufs) <= a.lufs_tol else "WARN", "loudness", "%.1f LUFS integrated (want %.0f +-%.0f)" % (i, a.lufs, a.lufs_tol))
    else:
        add("WARN", "loudness", "could not measure")
    if mp:
        p = float(mp.group(1))
        add("PASS" if p <= a.max_peak else ("WARN" if p <= 0 else "FAIL"), "true peak", "%.1f dBTP (target <= %.1f; above 0 = clipping)" % (p, a.max_peak))

bd = run(["ffmpeg", "-nostats", "-i", a.video, "-an", "-vf", "blackdetect=d=0.4:pic_th=0.98", "-f", "null", "-"]).stderr
blk = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", bd)
mid = [(s, e) for s, e in blk if float(s) > 0.2 and float(e) < dur - 0.2]
add("PASS" if not mid else "WARN", "black frames", "none inside the video" if not mid else "black at " + ", ".join("%s-%ss" % x for x in mid))
fz = run(["ffmpeg", "-nostats", "-i", a.video, "-an", "-vf", "freezedetect=n=0.001:d=2.5", "-f", "null", "-"]).stderr
frz = re.findall(r"freeze_start: ([\d.]+)", fz)
add("PASS" if not frz else "WARN", "frozen picture", "no 2.5 s freeze" if not frz else "frozen from " + ", ".join(frz) + " s (fine if it is a deliberate hold)")

for r in rows:
    print("%-4s %-16s %s" % (r["level"], r["check"], r["detail"]))
fails = sum(r["level"] == "FAIL" for r in rows)
print("RESULT: %d FAIL, %d WARN" % (fails, sum(r["level"] == "WARN" for r in rows)))
if a.json:
    json.dump(rows, open(a.json, "w"), indent=1)
sys.exit(1 if fails else 0)
