# Code Lyric: 3D-tilted dark IDE kinetic typography

Call it with: **"edit in Code Lyric"**, **"gaya coding TikTok"**, **"IDE kinetic typography"**, **"seperti video coding TikTok"**.

Reverse-engineered from @dimsfhmii's viral Rust-IDE lyric/story edit (`december.rs`), measured frame by frame.

**When to use:** faceless reels driven by a song, voiceover, monologue, programming tip, or emotional story translated into poetic code lines (`fn ... { ... }`, method chains, conditionals). Works equally well in Indonesian or English (`JetBrains Mono` supports Latin cleanly).

## The grammar (keep all of it)

1. **Dark IDE stage (`#06080C` / `#090C12`):** full-screen dark code editor with a subtle top breadcrumb (`src > file.rs > fn topic`) and faint vertical indent guides.
2. **Macro 3D perspective camera:** the code canvas sits inside a 3D perspective stage (`rotateX`, `rotateY`, `rotateZ`), gliding line-by-line and word-by-word to keep the active typing caret centered near `(540, 1020)`. Occasional `pullback` reveals the broader function block before zooming back in.
3. **Per-character live typing + glowing caret:** `JetBrains Mono` 74 px bold, typed character-by-character in sync with audio/lyrics/voiceover, led by a glowing vertical caret (`|`) whose bloom shifts color by token role (`kw` purple, `fn` cyan, `var` amber, `type` emerald, `err` coral-red).
4. **Active-line highlight + glass reflection:** the active line sits in a subtle translucent strip (`rgba(255,255,255,0.045)`) with a mirrored glass reflection directly underneath (`scaleY(-1)` faded by mask). Previous lines dim upward (`0.68 -> 0.38 -> 0.16`) for shallow depth of field.
5. **IDE micro-beats:**
   - **Autocomplete dropdown (`autocomplete`)**: translucent VS Code IntelliSense popup under the caret (`remember`, `forget`, `regret` / custom choices).
   - **Wavy red error underline (`wavy`) + diagnostic badge (`badge`)**: marks emotional/danger tokens (`err` role + inline `thread` / `error` pill).
   - **Token selection box (`select_token`)**: cyan highlight box locking onto a key word.

## Pipeline

```bash
S=~/.claude/skills/ghost-editor
R=$S/recipes/code-lyric
P=D:/Kerja/editor-video/projects/<name>

# 1. Extract word timings from your audio/voiceover (or song)
python $S/scripts/transcribe.py <audio-or-video> --out $P/words.json --lang id --model small

# 2. Write spec.json (lines mapped to spoken/sung timestamps + beats) and build index.html
python $R/codelyric.py --spec $P/spec.json --out $P

# 3. Lint, snapshot key moments, and render via HyperFrames
bash $S/scripts/hf.sh lint $P
bash $S/scripts/hf.sh snapshot $P --at 1.5,5.0,10.0
python $S/scripts/finals.py preview $P --out $P/finals --style "Code Lyric" --code R01 --title "..."
python $S/scripts/finals.py render  $P --out $P/finals --style "Code Lyric" --code R01 --title "..."
```
