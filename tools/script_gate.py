#!/usr/bin/env python3
"""Script gate: check a story file (story.json) BEFORE any voice is generated or anything is drawn.

Usage: python tools/script_gate.py story.json [--wps 2.9] [--max-hook-seconds 4] [--strict] [--json report.json]

Why: a script change after the voice is locked costs a full re-time, so catch problems first.
Checks (see docs/STORY-AND-FACTS.md for the format):
  facts   every fact has a source and a status; no "unverified"; every number spoken in the script is backed by a fact
  script  word count and estimated length, hook length, numbers per 100 words, tts-unfriendly characters
  shots   required keys, every script line has a shot, no 3 equal framings in a row, few static camera moves,
          on-screen lettering is short, average shot length
Exit code: 0 = no FAIL (WARN allowed), 1 = at least one FAIL (with --strict a WARN also fails).
Pure standard library. The words-per-second default is an English figure: calibrate it with a real voice take
(words in the take / seconds of speech) and pass --wps, especially for Hindi / Hinglish.
"""
import argparse, json, re, sys

REQ_FACT = ("claim", "source", "status")
OK_STATUS = {"verified", "safe-wording", "removed"}
REQ_SHOT = ("id", "line", "words", "framing", "on_screen", "camera")  # optional: lettering (list of strings), action, set
DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
NUM_RE = re.compile(r"\d[\d,.]*")


def words(text):
    return [w for w in re.split(r"\s+", text.strip()) if w]


def numbers(text):
    out = set()
    for m in NUM_RE.findall(text.translate(DEV_DIGITS)):
        n = m.replace(",", "").strip(".")
        if n:
            out.add(n)
    return out


class Report:
    def __init__(self):
        self.rows = []

    def add(self, level, area, msg):
        self.rows.append((level, area, msg))

    def count(self, level):
        return sum(1 for r in self.rows if r[0] == level)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--wps", type=float, default=None, help="spoken words per second (default: story.words_per_second or 2.9)")
    ap.add_argument("--max-hook-seconds", type=float, default=4.0)
    ap.add_argument("--max-lettering-words", type=int, default=4)
    ap.add_argument("--max-static", type=int, default=2)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    S = json.load(open(a.story, encoding="utf-8"))
    R = Report()
    wps = a.wps or S.get("words_per_second") or 2.9
    lines = S.get("script", [])
    shots = S.get("shots", [])
    facts = S.get("facts", [])

    # ---- facts
    if not facts:
        R.add("FAIL", "facts", "no facts[] list: write the fact sheet before the script")
    fact_text = []
    for i, f in enumerate(facts):
        missing = [k for k in REQ_FACT if not f.get(k)]
        if f.get("status") == "removed":
            continue
        if missing:
            R.add("FAIL", "facts", "fact %d missing %s" % (i, ", ".join(missing)))
        if f.get("status") not in OK_STATUS:
            R.add("FAIL", "facts", "fact %d is '%s': verify it, switch to safe wording, or remove it (%s)"
                  % (i, f.get("status"), str(f.get("claim", ""))[:60]))
        fact_text.append(" ".join(str(f.get(k, "")) for k in ("claim", "safe_wording", "note")))
    backed = set()
    for t in fact_text:
        backed |= numbers(t)
    spoken = " ".join(l.get("text", "") for l in lines)
    for n in sorted(numbers(spoken)):
        if n not in backed:
            R.add("WARN", "facts", "number %s is spoken but appears in no fact entry (add it with a source, or reword)" % n)
    if not S.get("fact_check", {}).get("verdict"):
        R.add("WARN", "facts", "fact_check.verdict is empty: record the date and the verdict of the check")

    # ---- script
    if not lines:
        R.add("FAIL", "script", "script[] is empty")
    total = sum(len(words(l.get("text", ""))) for l in lines)
    pauses = sum(l.get("pause", 250) for l in lines) / 1000.0
    est = total / wps + pauses
    R.add("INFO", "script", "%d lines, %d words, estimated %.1f s (wps %.2f, pauses %.1f s)" % (len(lines), total, est, wps, pauses))
    tgt = S.get("target_seconds")
    if tgt and abs(est - tgt) > max(4, tgt * 0.15):
        R.add("WARN", "script", "estimated %.0f s is far from target_seconds %s" % (est, tgt))
    if lines:
        hook = words(lines[0].get("text", ""))
        hook_s = len(hook) / wps
        if hook_s > a.max_hook_seconds:
            R.add("WARN", "script", "hook is %d words = about %.1f s (limit %.1f s): shorten line 1" % (len(hook), hook_s, a.max_hook_seconds))
        if lines[0].get("role", "hook") != "hook":
            R.add("WARN", "script", "line 1 role is '%s', expected 'hook'" % lines[0].get("role"))
    if total:
        nums = sum(1 for w in words(spoken) if re.search(r"\d", w.translate(DEV_DIGITS)))
        per100 = nums * 100.0 / total
        if per100 < 2:
            R.add("WARN", "script", "only %.1f numbers per 100 words (digits are counted): add hard numbers (price, count, year)" % per100)
    for i, l in enumerate(lines):
        t = l.get("text", "")
        if re.search(r"[\[\]{}<>#*_/\\|]", t):
            R.add("WARN", "script", "line %d has characters a TTS may read aloud ([]{}<>#*_/\\|): %r" % (i, t[:40]))
        if len(words(t)) > 22:
            R.add("WARN", "script", "line %d has %d words: split it, short lines read better" % (i, len(words(t))))
        if not l.get("show"):
            R.add("INFO", "script", "line %d has no 'show' text: captions will use the spoken text" % i)
    roles = [l.get("role") for l in lines]
    if lines and "cta" not in roles and not S.get("end_card"):
        R.add("WARN", "script", "no cta line and no end_card")

    # ---- shots
    if not shots:
        R.add("FAIL", "shots", "shots[] is empty")
    covered = set()
    static = 0
    prev = []
    for i, s in enumerate(shots):
        miss = [k for k in REQ_SHOT if k not in s]
        if miss:
            R.add("FAIL", "shots", "shot %s missing %s" % (s.get("id", i), ", ".join(miss)))
            continue
        if not 0 <= s["line"] < max(1, len(lines)):
            R.add("FAIL", "shots", "shot %s points at line %s which does not exist" % (s["id"], s["line"]))
        covered.add(s["line"])
        cam = str(s["camera"]).lower()
        if re.match(r"\s*(static|still|locked)", cam):
            static += 1
        fr = str(s["framing"]).lower().split(",")[0].strip()
        prev.append(fr)
        if len(prev) >= 3 and prev[-1] == prev[-2] == prev[-3]:
            R.add("WARN", "shots", "shots %s..%s use the same framing '%s' three times in a row" % (shots[i - 2].get("id"), s["id"], fr))
        for lt in s.get("lettering", []):
            if len(words(lt)) > a.max_lettering_words:
                R.add("WARN", "shots", "shot %s lettering '%s' is longer than %d words" % (s["id"], lt, a.max_lettering_words))
    for i in range(len(lines)):
        if shots and i not in covered:
            R.add("FAIL", "shots", "script line %d has no shot" % i)
    if static > a.max_static:
        R.add("WARN", "shots", "%d static-camera shots (limit %d): move the camera or mark deliberate holds" % (static, a.max_static))
    if shots and est:
        avg = est / len(shots)
        R.add("INFO", "shots", "%d shots, average %.1f s each" % (len(shots), avg))
        if avg > 4.5:
            R.add("WARN", "shots", "average shot is %.1f s: split long shots to keep the pace" % avg)
        if avg < 0.9:
            R.add("WARN", "shots", "average shot is %.1f s: too busy to read" % avg)

    # ---- output
    w = max(len(r[1]) for r in R.rows) if R.rows else 5
    for lvl, area, msg in R.rows:
        print("%-4s %-*s %s" % (lvl, w, area, msg))
    fails, warns = R.count("FAIL"), R.count("WARN")
    print("RESULT: %d FAIL, %d WARN" % (fails, warns))
    if a.json:
        json.dump({"fail": fails, "warn": warns, "estimated_seconds": round(est, 1), "rows": R.rows}, open(a.json, "w"), indent=1)
    sys.exit(1 if fails or (a.strict and warns) else 0)


if __name__ == "__main__":
    main()
