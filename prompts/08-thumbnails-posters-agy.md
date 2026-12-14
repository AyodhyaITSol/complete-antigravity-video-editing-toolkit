# Thumbnails and posters with agy

```
agy -p "Use your image generator to create a <1280x720 YouTube thumbnail | 1080x1350 poster> for '<title>'.
Style: <bold, high contrast, matches the video palette #xxxxxx>. Text (exact, Hindi): '<TEXT>'. Include the logo from
/abs/path/logo.png (read that file). Leave space for the face/subject on the <left>. Save to /abs/path/out/thumb.png" --dangerously-skip-permissions
```
Then check: Hindi spelling letter by letter (matras, nukta, conjuncts), numbers, logo correct, text readable at 20% size.
If wrong, regenerate or overlay the text yourself with Remotion/Pillow using a proper Devanagari font.

**Style-uniqueness rule:** this video must have its OWN look — new palette, type pairing, transition family, layout and texture. Read `styles-used.md` (create it if missing) and pick something not listed; append this video's style when done. Never reuse a previous video's look or make it look template-made.
