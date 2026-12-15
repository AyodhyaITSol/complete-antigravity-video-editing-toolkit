#!/usr/bin/env python3
"""Download a reference video (YouTube / YouTube Shorts / Instagram reel or post) for private study.

  python tools/fetch_reference.py "<URL>"                     # -> references/<platform>-<id>/
  python tools/fetch_reference.py "<URL>" --out references --frames 2
  python tools/fetch_reference.py "<IG URL>" --login <your-instagram-username>   # only if the post needs a login

YouTube: yt-dlp. Instagram: Instaloader first (anonymous, public posts), yt-dlp as fallback.
Then (if ffmpeg is on PATH) it writes audio.wav (16 kHz mono, for faster-whisper) and frames every
--frames seconds plus a contact sheet frames.jpg, so the agent can watch/analyse the reference.
Prints every saved path, one per line, prefixed with its kind (VIDEO / AUDIO / FRAMES / SHEET / META).
The reference is for study only: remake it as an original, never reuse its footage or audio.
Never commit references/ or Instagram session / cookie files."""
import argparse, glob, os, re, shutil, subprocess, sys
from urllib.parse import urlparse, parse_qs

VIDEO_EXT = (".mp4", ".mkv", ".webm", ".mov", ".m4v")

ap = argparse.ArgumentParser(description="Download a YouTube or Instagram reference for study.")
ap.add_argument("url", help="YouTube (watch / shorts / youtu.be), Instagram (reel / reels / p / tv) URL, or an Instagram shortcode")
ap.add_argument("--out", default="references", help="base folder (default: references, git-ignored)")
ap.add_argument("--frames", type=float, default=1.0, help="extract one frame every N seconds (default 1.0; 0 = no frames)")
ap.add_argument("--no-audio", action="store_true", help="do not extract audio.wav")
ap.add_argument("--login", metavar="USER", help="Instagram: use your own saved Instaloader session for USER "
                "(create it once with: instaloader --login USER). Only if anonymous download fails.")
ap.add_argument("--cookies", metavar="FILE", help="yt-dlp: Netscape cookies.txt exported from your own browser, "
                "for YouTube bot checks or Instagram login walls. Never commit it.")
ap.add_argument("--max-height", type=int, default=1080, help="YouTube: cap video height (default 1080)")
a = ap.parse_args()


def die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr); sys.exit(code)


def detect(u):
    u = u.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{5,20}", u) and "://" not in u and "." not in u:
        return "instagram", u
    p = urlparse(u if "://" in u else "https://" + u)
    host = (p.hostname or "").lower()
    if host.endswith("youtu.be"):
        vid = p.path.strip("/").split("/")[0]
        return ("youtube", vid) if vid else (None, None)
    if host.endswith("youtube.com") or host.endswith("youtube-nocookie.com"):
        q = parse_qs(p.query).get("v")
        if q: return "youtube", q[0]
        m = re.match(r"/(?:shorts|embed|live|v)/([A-Za-z0-9_-]{6,})", p.path)
        if m: return "youtube", m.group(1)
        return None, None
    if host.endswith("instagram.com") or host.endswith("instagr.am"):
        m = re.search(r"/(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", p.path)
        if m: return "instagram", m.group(1)
        return None, None
    return None, None


def run(cmd):
    print("+ " + " ".join(cmd), file=sys.stderr)
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def videos_in(d):
    return sorted(f for f in glob.glob(os.path.join(d, "**", "*"), recursive=True)
                  if f.lower().endswith(VIDEO_EXT) and os.path.isfile(f))


def ytdlp(url, d, errors):
    exe = shutil.which("yt-dlp")
    base = [exe] if exe else [sys.executable, "-m", "yt_dlp"]
    cmd = base + ["--no-playlist", "-f", "bv*[height<=%d]+ba/b[height<=%d]/b" % (a.max_height, a.max_height),
                  "--merge-output-format", "mp4", "-o", os.path.join(d, "%(id)s.%(ext)s"),
                  "--write-info-json", "--no-progress"]
    if a.cookies: cmd += ["--cookies", a.cookies]
    if not shutil.which("deno"):
        for rt in ("node", "bun"):
            if shutil.which(rt): cmd += ["--js-runtimes", rt]; break
    r = run(cmd + [url])
    if r.returncode != 0 or not videos_in(d):
        errors.append("yt-dlp: " + (r.stdout or "").strip().splitlines()[-1] if (r.stdout or "").strip() else "yt-dlp failed")
        return False
    return True


def instaloader_dl(shortcode, d, errors):
    try:
        import instaloader
    except ImportError:
        errors.append("instaloader: not installed (pip install instaloader)"); return False
    L = instaloader.Instaloader(dirname_pattern=d, filename_pattern="{shortcode}", quiet=True,
                                download_comments=False, save_metadata=True, compress_json=False)
    if a.login:
        try:
            L.load_session_from_file(a.login)
        except FileNotFoundError:
            errors.append("instaloader: no saved session for %s (run: instaloader --login %s)" % (a.login, a.login))
            return False
    try:
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        L.download_post(post, target=d)
    except Exception as e:  # login walls, rate limits, removed posts
        errors.append("instaloader: %s: %s" % (type(e).__name__, str(e).strip().splitlines()[0] if str(e).strip() else ""))
        return False
    return bool(videos_in(d)) or bool(glob.glob(os.path.join(d, "**", "*.jpg"), recursive=True))


platform, ident = detect(a.url)
if not platform:
    die("not a YouTube or Instagram video URL: %r" % a.url, 2)
d = os.path.abspath(os.path.join(a.out, "%s-%s" % (platform, ident)))
os.makedirs(d, exist_ok=True)
errors, used = [], None
url = a.url if "://" in a.url else ("https://www.instagram.com/p/%s/" % ident if platform == "instagram" else "https://" + a.url)

if platform == "youtube":
    if ytdlp(url, d, errors): used = "yt-dlp"
else:
    if instaloader_dl(ident, d, errors): used = "instaloader"
    else:
        print("Instaloader did not get it, trying yt-dlp ...", file=sys.stderr)
        if ytdlp("https://www.instagram.com/p/%s/" % ident, d, errors): used = "yt-dlp"

if not used:
    for e in errors: print("  " + e, file=sys.stderr)
    hint = ("YouTube asked to confirm you are not a bot, or the video is private/age-restricted: retry later, "
            "or pass --cookies <your exported cookies.txt>." if platform == "youtube" else
            "Instagram needs a login for this post, or is rate-limiting: retry with --login <your username> "
            "(after: instaloader --login <your username>), or pass --cookies. If the post is private or "
            "audience-restricted, ask the user for the file.")
    die("download failed for %s. %s" % (url, hint))

vids = videos_in(d)
print("SOURCE %s via %s" % (url, used))
for v in vids: print("VIDEO " + v)
for m in sorted(glob.glob(os.path.join(d, "**", "*.json"), recursive=True) + glob.glob(os.path.join(d, "**", "*.txt"), recursive=True)):
    print("META " + m)
for im in sorted(glob.glob(os.path.join(d, "**", "*.jpg"), recursive=True)):
    if os.path.basename(im) != "frames.jpg": print("IMAGE " + im)

if vids and shutil.which("ffmpeg"):
    v = vids[0]
    if not a.no_audio:
        wav = os.path.join(d, "audio.wav")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vn", "-ac", "1", "-ar", "16000", wav])
        if r.returncode == 0: print("AUDIO " + wav)
    if a.frames > 0:
        fd = os.path.join(d, "frames"); os.makedirs(fd, exist_ok=True)
        for old in glob.glob(os.path.join(fd, "*.jpg")): os.remove(old)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=1/%g,scale=360:-2" % a.frames,
                        os.path.join(fd, "f_%03d.jpg")], check=False)
        n = len(glob.glob(os.path.join(fd, "*.jpg")))
        if n:
            print("FRAMES %s (%d frames, one every %g s)" % (fd, n, a.frames))
            cols = min(4, n)
            rows = -(-n // cols)
            sheet = os.path.join(d, "frames.jpg")
            # tile the already-extracted frames (tiling straight from the video repeated frames on some files)
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(fd, "f_%03d.jpg"),
                                "-vf", "scale=270:-2,tile=%dx%d" % (cols, rows), "-frames:v", "1", sheet])
            if r.returncode == 0: print("SHEET " + sheet)
elif vids:
    print("NOTE ffmpeg not found: skipped audio/frame extraction", file=sys.stderr)
