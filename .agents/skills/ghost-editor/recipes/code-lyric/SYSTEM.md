# Code Lyric as a system

`house.json` holds the fixed look (palette, JetBrains Mono type scale, 3D camera angles, sound defaults). Every new reel keeps this exact grammar and replaces only the code lines, file/function breadcrumb, audio track, and beat timings.

## 1. Thesis

Everyday emotions, quotes, song lyrics, or life advice feel fresh and shareable when expressed as **syntax-highlighted code being written live** inside a macro-lensed 3D IDE. Every line reads as executable metaphor (`fn december() -> Pain`, `but(tonight).its_killing(me);`, `if mampu && !mendesak`).

## 2. Invariants

1. **Font:** `JetBrains Mono` (500/700, bundled in `templates/fonts/jetbrains-mono-*.woff2`), macro size (`74 px` default at `1080x1920`).
2. **Dark glass surface:** `#06080C` radial vignette over `#090C12`; active line always gets the subtle translucent strip + mirrored reflection below it.
3. **Seek-safe timeline:** every character reveal, camera glide, caret color shift, popup, and badge uses non-overlapping `fromTo` / `set` tracks (`track()`), never bare `tl.to()` chains, so HyperFrames parallel workers render identical frames.
4. **Restrained blur:** older lines use opacity stepping (`0.68`, `0.38`, `0.16`) instead of stacking heavy CSS `filter: blur(...)` across dozens of elements (which can cause black captures in headless Chromium).
5. **Timed to voice or beat:** every line (`line()` or `timed_line()`) starts on the first spoken/sung word onset (`±0.05 s`) and finishes cleanly by the phrase end.

## 3. Slots & Builder API (`codelyric.py`)

- `CodeLyric(project_dir, dur, breadcrumb=(dir, file, fn), audio=..., typing_sfx=False)`
- `line(tokens, t0, t1, indent=0, tilt=None, caret_color=None, wavy=None)` — `tokens` accepts either a plain code string (auto-tokenized) or explicit `[(text, role), ...]` tuples.
- `timed_line(parts, indent=0, ...)` — `parts` = `[(text, role, t_start, t_end), ...]` for exact word-level sync from `words.json`.
- `autocomplete(at, to, items, selected=0, line_idx=None)` — IntelliSense popup under the active caret.
- `badge(line_idx, at, text="thread", color=None)` — inline diagnostic pill next to a line.
- `select_token(line_idx, token_text, at)` — cyan selection box around a token.
- `pullback(at, dur=1.2, scale=0.64, sfx=True)` — temporary 3D zoom-out to frame the wider block.
- `CodeLyric.from_json(spec_path, project_dir)` / CLI `codelyric.py --spec ... --out ...`.
