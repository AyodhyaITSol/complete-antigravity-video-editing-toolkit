# Production workflow: facts -> script -> locked voice -> build -> review -> final QA

This is the end-to-end loop for any reel in this kit. It works with **Google Antigravity (`agy`)** or **Grok Bot** as the agent (free Antigravity plan works with a weekly limit; Google AI Pro refreshes every 5 hours). No paid Claude plan is needed.
Point your agent at `AGENTS.md` first. The prompt `prompts/13-true-story-reel.md` runs the whole loop.

| # | Stage | Output | Check |
|---|---|---|---|
| 0 | Machine ready | - | `python3 scripts/check_env.py` (read-only) |
| 1 | Story + fact sheet | `story.json` | `tools/script_gate.py` |
| 2 | Owner approves the script | approval | do not continue without it |
| 3 | Voice, then **lock** it | `work/voice/*.wav`, `segs.json`, `captions.json` | `tools/whisper_check.py` |
| 4 | Sound events pinned to words | `timeline.json` | `tools/events_to_timeline.py` prints the word, time and frame of every hit |
| 5 | Build visuals + mix | `out.mp4` | style differs from every earlier reel |
| 6 | Review | contact sheet, one numbered list of fixes | `tools/contact_sheet.py` |
| 7 | Deliver | exact upload file | `tools/final_qa.py` on that file |

## The rules that matter

- **Facts before script, script before voice, voice before picture.** Every step downstream is cut to the one before it. A changed line after the voice is locked means regenerating the voice, the timings, the captions and the events (and spending TTS credits again).
- **Voice lock.** After stage 3, only regenerate the lines whose words changed (`python tools/voice_sarvam.py script.json work/voice --only 3`; cached lines are kept unless `FORCE=1`). Then re-run `captions.py` and `events_to_timeline.py`.
- **Word-anchored events.** Put impacts, stamps and visual hits on a word (`line`, `word`, `edge`, `offset`), never on a typed-in second. Land the picture hit on the frame that `--frames-out` prints.
- **Work in a copy.** Each video lives in its own folder (`projects/<name>`); do not edit the shared `tools/` or templates while producing a video. If a tool needs a fix, fix it in a separate commit.
- **The reviewer is not the author.** A verdict comes from looking at the rendered frames (and, for a human owner, watching the film), not from the worker's own claim that it is fine. One round of numbered notes is normal; a second round only for defects a viewer would notice.
- **Be honest about limits.** An agent reviewing a contact sheet sees stills, not motion, and cannot hear the mix. Say so in the delivery note and list the known weak points (for example: "caption on shot 7 close to the logo").

## One agent or several

With one agent, run the stages in order. If your agent can run helpers in parallel, a good split after stage 3 is: one helper builds the first half of the shots, another the second half, a third builds the music/SFX mix, while you act as director: write per-shot staging notes first (what is on screen, what moves on which word, the camera move, the transition), then review both halves' contact sheets and send one combined list of fixes. Each helper should render its own half and make its own contact sheet before handing over.

## Delivery note template

```
File: <path>   Length: <s>   Size: <w x h>   final_qa: <n> FAIL, <n> WARN
Facts: <gate result, any safe wordings used>
Pronunciation: whisper_check result, lines respelled: <list>
Looked at: <contact sheet / stills>.  Not checked: motion, mix by ear.
Known weak points: <list>
```

## What has been tested (honest status)

- Run and passing on a CPU-only Debian 13 machine driven by Grok Bot: `scripts/check_env.py`, `tools/script_gate.py` (passing and failing example), `tools/story_to_script.py`, `tools/events_to_timeline.py` (on a real captions.json), `tools/contact_sheet.py` (even, per-second and per-shot modes), `tools/final_qa.py`.
- Antigravity (`agy` 1.5.30) read `AGENTS.md` in a copy of the repo and ran `tools/script_gate.py` and `scripts/check_env.py` correctly, quoting the right rules. The full story-to-video loop has **not** been run end to end under `agy`: treat that part as "should work, not tested".
- The full loop with a Hindi/Hinglish voice (Sarvam) was not re-run for this change; the voice tools themselves are unchanged.
