# True-story / fact-heavy reel (facts -> script -> locked voice -> review -> QA)

Paste into Antigravity (`agy -p "<prompt>" --dangerously-skip-permissions`) or Grok Bot, opened in this repo. Replace `<ANGLE BRACKETS>`.

```
Read AGENTS.md, docs/WORKFLOW.md and docs/STORY-AND-FACTS.md. Make a <40-60> second reel (1080x1920) for <BRAND / PAGE>.
Topic: <TOPIC, or "you choose">. Language: <Hindi | Hinglish | English>. Handle/logo: <HANDLE>, <LOGO PATH>. CTA: <CTA TEXT>.

1. Run python3 scripts/check_env.py and tell me about any FAIL.
2. Offer 2-3 candidate stories (one line each: the twist and the closing lesson) and recommend one. Wait for my pick unless I said "you choose".
3. Write projects/<name>/story.json from templates/story.example.json: the fact sheet FIRST (every number, date and name with a source you actually opened), safe wording where sources disagree, then the script and the shot list.
4. Run python tools/script_gate.py story.json and fix every FAIL and WARN you can. Show me the title, the numbered script, the end card and the gate output. STOP and wait for my approval. Do not generate any voice yet.
5. After approval: python tools/story_to_script.py story.json --out script.json, generate the voice (house recipe, docs/AUDIO.md), run tools/whisper_check.py and respell/regenerate only the wrong lines. Then assemble, tools/captions.py, and put every sound hit on a spoken word with tools/events_to_timeline.py.
6. Build the visuals in a new folder with a look that differs from every earlier reel (styles-used.md). Landing picture hits on the frames events_to_timeline.py printed.
7. Review: python tools/contact_sheet.py out.mp4 --out sheet.png (or --shots), look at it, fix what is wrong in ONE round, repeat the sheet.
8. Deliver only the exact file that passes python tools/final_qa.py. In the delivery note say what you looked at, what you could not check (motion, mix by ear) and the known weak points.
Do not post or upload anything.
```
