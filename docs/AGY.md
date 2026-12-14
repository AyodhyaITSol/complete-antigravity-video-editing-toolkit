# Antigravity CLI (`agy`) for this kit

Install from https://antigravity.google/docs/cli/getting-started and sign in once with a Google account
(personal accounts with an AI plan need no API key). Gemini CLI is a different tool.

- Headless prompt: `agy -p "your prompt"`
- Let it run commands / write files without stopping: add `--dangerously-skip-permissions` (only in a folder you trust).
- **Images in**: there is no attach flag - write the image's absolute path inside the prompt and agy reads the file.
- **Images out**: ask its image-generator subagent and give the exact output path, e.g.
  `agy -p "Use your image generator to make a 1280x720 YouTube thumbnail ... Save it to /abs/path/thumb.png" --dangerously-skip-permissions`
- Built-in web search: good for fact-checking scripts ("verify these 5 claims with sources").
- **Always check its output**: Hindi spelling (matras, nukta), numbers, names and facts before use.
- Videos stay code-animated by default; use agy images for thumbnails, posters and reference stills.
- Let agy drive the whole kit: open the repo folder and run, for example,
  `agy -p "Read AGENTS.md, then follow prompts/01-reel-from-script.md with script.json" --dangerously-skip-permissions`
