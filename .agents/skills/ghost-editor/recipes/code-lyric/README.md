# Code Lyric v2: 60fps 3D IDE Kinetic Typography + Story Animation

Call it with: **"edit in Code Lyric"**, **"gaya coding TikTok"**, **"IDE kinetic typography"**, **"pakai skill code-lyric"**.

Supports **smooth `60 fps`** continuous animation (`char_fade_s`, non-overlapping 60fps camera/caret glides) and **two creative modes** so the user can choose:

1. **`mode: "lyrics"` (Lirik Kode Saja)** — Pure 3D dark IDE typing inspired by `@dimsfhmii`: `JetBrains Mono` 74 px, glowing caret, glass reflection, IntelliSense dropdowns, `wavy` underlines, inline badges, and macro 3D camera + centered pullbacks.
2. **`mode: "story"` (Kode + Animasi Makna Lagu)** — Combines 3D IDE code segments (`"type": "code"`) + diagonal katana slash transitions (`slash_out: true`) with **animated meaning scenes** inspired by `@alang.x`:
   - `title_card` (minimal cover card + corner brackets)
   - `chat_bubble` (3D dark iMessage/WhatsApp conversation bubbles)
   - `doc_petals` (aesthetic document typing with red highlight & falling petals/sparks)
   - `music_card` (floating 3D music player + live 60fps equalizer + word-synced lyrics)
   - `calendar_grid` (interactive monthly calendar + moving cursor)
   - `widget_grid` (dark iOS Control Center widgets + animated percentage slider)
   - `stickman_scene` (glowing vector stickman character `standing|sitting|lying|reaching` + splitting `broken_heart` + falling rain + background lyric shadow)
   - `notes_editor` (dark Apple Notes typing with gold cursor)
   - `lockscreen` (iOS Lockscreen `23:59` + sitting stickman + bottom music pill)

## Pipeline

```bash
S=.agents/skills/ghost-editor
R=$S/recipes/code-lyric
P=projects/<name>

# 1. Extract word timings from your audio/voiceover/song
python $S/scripts/transcribe.py <audio-or-video> --out $P/words.json --lang id --model small

# 2. Build 60fps composition (choose mode: "lyrics" or "story" in spec.json)
python $R/codelyric.py --spec $P/spec.json --out $P

# 3. Lint, snapshot, and render at true 60fps via HyperFrames
bash $S/scripts/hf.sh lint $P
bash $S/scripts/hf.sh snapshot $P --at 1.5,5.0,10.0,15.5
python $S/scripts/finals.py render $P --out result --style "Code Lyric" --code R01 --title "..." --force --no-nomusic
```
