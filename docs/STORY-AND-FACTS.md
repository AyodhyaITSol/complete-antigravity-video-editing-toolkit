# Story, facts, script and shot list

Use this for reels that tell a story or make factual claims (a true business story, a "how it started" film, a tech explainer with numbers).
Pure promo or devotional reels can skip the story part but should keep the fact sheet if they state any number.
The output is one file, `story.json`, checked by `tools/script_gate.py` **before** any voice is generated. Template: `templates/story.example.json`.

## 1. Pick a story that can be filmed

A story qualifies only if all of these are true:

- It is true and checkable: a named person or product, a year, and at least three hard numbers (price, count, time).
- One line states the twist ("something ignored or laughed at won"). If you cannot say it in one line, pick another story.
- The first image is strange or striking by itself, with no explanation.
- Every beat can be shown with objects, places, text cards or faces. Abstract beats ("the market shifted") do not qualify; restructure them.
- It can be built with the visuals you actually have (see your style library) or the user supplied the missing art. Say which one it is **before** writing.

Offer the owner two or three candidates (one line each: twist + closing lesson), recommend one, and write that one.

## 2. Fact sheet first

Before writing a single narration line, list every claim the script will make in `facts[]`:

```json
{ "claim": "the product sold more than a million units", "source": "<url or document>", "status": "verified | safe-wording | removed", "safe_wording": "more than a million" }
```

Rules:

- Use web search (`agy` has it built in; Grok Bot has it too) and open the source, do not trust a search snippet.
- When sources disagree on a number, do not pick one. Use a safe wording ("hundreds", "more than a million") or drop the number.
- A claim without a source is removed, however good it sounds. Never invent a quote, number or detail. If the real story lacks a beat, restructure the story.
- Watch for classic slips: "a million buyers" vs "a million units"; the first of anything (needs a source for "first"); materials, places and years.
- Record the outcome in `fact_check` (`date`, `verdict`). The gate fails on any fact still `unverified` and warns when the script speaks a number that no fact entry contains.

## 3. Write the script

- **Length:** pace is voice-dependent. Take a real voice take, divide words by seconds of speech, and put that in `words_per_second` (an English short averaged about 2.9 including pauses; do not assume it for Hindi/Hinglish).
- **Line 1 is the hook** and must be done within about 4 seconds: the strangest true moment, present tense, with a number.
- **Line 2** jumps back: who this is, as the underdog.
- **Middle:** small physical steps, short sentences. One running gag that pays off about three times.
- **The rise:** three quick escalations, one line each. **The turn:** one quiet line that reframes everything.
- **Last line = the lesson** as a plain sentence people can repeat, then the CTA/end card.
- **Every clause must be something a viewer can see.** For each sentence ask "what is on screen?". If the answer is "the narrator talking", rewrite it.
- At least about 3 numbers per 100 words, written as digits so the gate can count and check them.
- Read each line aloud for the TTS: no tongue twisters, no brackets or symbols, no abbreviations. Respell hard words in `tts` (Devanagari for Hindi voices) and keep the on-screen `show` text separate.
- Hindi/Hinglish: keep lines short (the gate warns above 22 words). Verify the pronunciation of the real voice with `tools/whisper_check.py` afterwards.
- No episode numbers. Use the owner's handle/logo exactly as they define it.

## 4. Shot list

One shot per sentence or clause, usually 1-3 seconds. Each shot in `shots[]` has: `id`, `line` (index into `script`), `words` (exact words spoken during it), `framing`, `on_screen`, `camera`; optional `lettering` (list of on-screen text), `action`, `set`.

- The camera moves on every shot (push-in, pull-out, pan, drift). Deliberate dead-still holds are allowed twice per film at most.
- Alternate framings (extreme close-up / close-up / medium / wide). Never the same framing three times in a row.
- One idea per shot; one thing moves, it moves fast, then holds.
- Hard cuts by default. Use whips or transitions only for a change of place or time.
- On-screen lettering: at most four words per card, and it must be true (a real date, a real price).
- Repeat one framing later on purpose when the second time means something else.
- Keep the bottom fifth of the frame free of important things: captions sit there.
- Fill `end_card` and a one-line colour/style note per sequence in your own notes; each film still needs its own distinct look (AGENTS.md rule 1).

## 5. The gate

```bash
python tools/script_gate.py story.json            # add --wps 2.5 after a real voice take
python tools/script_gate.py story.json --strict   # warnings fail too
python tools/story_to_script.py story.json --out script.json   # same story -> the script.json the voice tools read
```

| Area | What it checks |
|---|---|
| facts | every fact has claim, source, status; none "unverified"; every digit-number in the script is in a fact entry; `fact_check.verdict` filled |
| script | words, estimated length, hook length, numbers per 100 words, characters a TTS would read aloud, line length, CTA present |
| shots | required keys, every line has a shot, no 3 equal framings in a row, static-camera count, lettering length, average shot length |

Show the owner the title, the numbered script, the end card and the gate output, and wait for approval. Do not generate the voice before that.
