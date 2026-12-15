#!/usr/bin/env python3
"""Read-only environment check: "is this machine ready for the toolkit?" Installs nothing, writes nothing.

Usage: python3 scripts/check_env.py            (works before setup.sh; after it, run with runtime/venv python for module checks)

Prints PASS / WARN / FAIL with a fix hint on every non-PASS line. Exit code 1 only when a FAIL is present.
API keys: only reports whether a variable is SET in .env or the environment, never its value.
Agent CLIs: reports whether "agy" (Google Antigravity CLI) is on PATH; Grok Bot needs nothing installed here."""
import importlib.util, os, platform, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = []


def add(level, name, msg, fix=""):
    rows.append((level, name, msg, fix))


def out(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()
    except Exception as e:
        return ""


add("INFO", "os", "%s %s (%s)" % (platform.system(), platform.release(), platform.machine()))
if platform.system() == "Windows":
    add("FAIL", "os", "native Windows is not supported", "use WSL2 (Ubuntu): see docs/WINDOWS.md")
v = sys.version_info
add("PASS" if v >= (3, 10) else "FAIL", "python", "%d.%d.%d" % v[:3], "install Python 3.10+ (or let setup.sh fetch 3.12 through uv)")

ff = shutil.which("ffmpeg")
if not ff:
    add("FAIL", "ffmpeg", "not found", "sudo apt install -y ffmpeg   (macOS: brew install ffmpeg)")
else:
    ver = out(["ffmpeg", "-version"]).splitlines()[0]
    enc = out(["ffmpeg", "-hide_banner", "-encoders"])
    add("PASS" if "libx264" in enc else "FAIL", "ffmpeg", ver[:60] + (", libx264" if "libx264" in enc else ", NO libx264"), "install an ffmpeg build with libx264")
    add("PASS" if shutil.which("ffprobe") else "FAIL", "ffprobe", shutil.which("ffprobe") or "not found", "comes with ffmpeg")

node = shutil.which("node")
if node:
    m = re.search(r"v(\d+)", out(["node", "--version"]))
    add("PASS" if m and int(m.group(1)) >= 20 else "FAIL", "node", out(["node", "--version"]), "Node 20+ is needed for Remotion (setup.sh installs 22 if missing)")
    add("PASS" if shutil.which("npm") else "FAIL", "npm", shutil.which("npm") or "not found", "comes with Node")
else:
    add("WARN", "node", "not found", "needed for Remotion videos; setup.sh installs it, or use nodejs.org")
add("PASS" if shutil.which("uv") else "WARN", "uv", shutil.which("uv") or "not found", "setup.sh installs it: curl -LsSf https://astral.sh/uv/install.sh | sh")
add("PASS" if shutil.which("git") else "WARN", "git", shutil.which("git") or "not found", "sudo apt install -y git")

du = shutil.disk_usage(ROOT)
gb = du.free / 1e9
add("PASS" if gb >= 15 else ("WARN" if gb >= 6 else "FAIL"), "disk", "%.0f GB free where the kit lives" % gb, "setup + models need roughly 10-15 GB; free some space")
try:
    mem = int([l for l in open("/proc/meminfo") if l.startswith("MemTotal")][0].split()[1]) / 1e6
    add("PASS" if mem >= 7.5 else "WARN", "ram", "%.1f GB, %d CPUs" % (mem, os.cpu_count() or 0), "8 GB+ recommended; lower render concurrency on small machines")
except OSError:
    add("INFO", "ram", "%d CPUs (RAM unknown on this OS)" % (os.cpu_count() or 0))

if shutil.which("fc-list"):
    hi = out(["fc-list", ":lang=hi", "family"])
    add("PASS" if hi else "WARN", "fonts", "Devanagari font found" if hi else "no Devanagari font", "sudo apt install -y fonts-noto-core (Hindi text would render as boxes)")
else:
    add("WARN", "fonts", "fc-list not available: cannot check Devanagari fonts")
add("PASS" if shutil.which("rsvg-convert") else "INFO", "rsvg-convert", shutil.which("rsvg-convert") or "not found (only needed for the code-drawn SVG route, docs/CODE-DRAWN-CARTOON.md)", "sudo apt install -y librsvg2-bin")

for mod, why in (("numpy", "audio tools"), ("PIL", "contact_sheet.py"), ("faster_whisper", "whisper_check / captions"), ("soundfile", "audio tools"), ("librosa", "beats.py")):
    ok = importlib.util.find_spec(mod) is not None
    add("PASS" if ok else "INFO", "py:" + mod, "importable" if ok else "not importable in this python (%s)" % why, "after setup.sh: source runtime/env.sh and run with that python")

env = {}
envfile = ROOT / ".env"
if envfile.exists():
    for line in envfile.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, _, val = line.partition("=")
            env[k.strip()] = val.strip()
for key, why in (("SARVAM_API_KEY", "Hindi voice (Sarvam)"), ("ELEVENLABS_API_KEY", "optional ElevenLabs"), ("HF_TOKEN", "gated models such as IndicF5")):
    isset = bool(os.environ.get(key) or env.get(key))
    add("PASS" if isset else "INFO", "key:" + key, "set" if isset else "not set (%s)" % why, "copy .env.example to .env and fill in only what you have")

add("PASS" if shutil.which("agy") else "INFO", "agent: agy", "found on PATH" if shutil.which("agy") else "not installed (optional: Google Antigravity CLI, see docs/AGY.md)", "https://antigravity.google/docs/cli/getting-started")

w = max(len(r[1]) for r in rows)
for lvl, name, msg, fix in rows:
    print("%-4s %-*s  %s" % (lvl, w, name, msg))
    if lvl in ("WARN", "FAIL") and fix:
        print("%-4s %-*s  fix: %s" % ("", w, "", fix))
f = sum(r[0] == "FAIL" for r in rows)
print("RESULT: %d PASS, %d WARN, %d FAIL" % (sum(r[0] == "PASS" for r in rows), sum(r[0] == "WARN" for r in rows), f))
sys.exit(1 if f else 0)
