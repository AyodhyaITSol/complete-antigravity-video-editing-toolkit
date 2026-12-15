# Prompt library

Ready-to-paste prompts for whole workflows. Works with Antigravity (`agy -p "<prompt>" --dangerously-skip-permissions`),
Grok Bot opened in this repo (other agents that read AGENTS.md should also work, but are untested). Replace `<ANGLE BRACKETS>`.

| File | Workflow |
|---|---|
| 01-reel-from-script.md | Script -> voice -> mix -> Remotion visuals -> final reel |
| 02-recreate-reference-reel.md | Watch a reference reel, remake it as an original |
| 03-devotional-short.md | Devotional / mythology animated short (Hindi) |
| 04-tech-tool-reel.md | "N tools / repos" tech reel |
| 05-client-promo.md | Local business / client promo |
| 06-long-video-to-shorts.md | Auto-clip a long video into shorts |
| 07-captions.md | Word-level animated captions |
| 08-thumbnails-posters-agy.md | Thumbnails and posters with agy |
| 09-style-picker.md | Choose a fresh style from lemo-opuscar / mg-styles / opus-motion |
| 10-qa-verification.md | Final QA before delivery |
| 11-hindi-voiceover.md | Hindi voiceover only (any engine) |
| 12-setup-new-computer.md | Set the kit up on a new machine |

Every prompt carries the style-uniqueness rule and the house audio recipe (docs/AUDIO.md).

Rules for every prompt:
- **Reference links:** if the user gives a YouTube or Instagram link as a reference, download it first with `python tools/fetch_reference.py "<URL>"` (YouTube via yt-dlp, Instagram via Instaloader with yt-dlp fallback; saved in `references/`) and watch/analyse it (contact sheet, frames, transcript) before writing the script. The reference is for study only: remake it as an original with a new script and a new look; never reuse its footage, voice, music or exact wording.
- **Final output:** save every final video/file in the `output/` folder (repo root), e.g. `output/<project-name>.mp4`.
