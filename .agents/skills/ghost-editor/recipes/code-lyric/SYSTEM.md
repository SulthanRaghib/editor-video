# Code Lyric v2 as a system

`house.json` holds the fixed tokens (dark IDE palette, `story_palette`, `JetBrains Mono` / `Inter` / `Playfair Display` type scale, **60 fps** continuous motion timings, 3D camera angles, sound defaults). Every reel keeps this exact grammar while letting the user pick **`lyrics` only** or **`story` (lyrics + meaning animations)**.

## 1. Two Modes (`mode`)

When a user asks for **Code Lyric**, always offer or check which mode fits:
- **`mode: "lyrics"` (default if only `lines` given):** 100% dark 3D IDE live typing + glowing caret + reflection + IntelliSense + centered pullback.
- **`mode: "story"` (used whenever `scenes` are present):** Interleaves `"type": "code"` IDE segments (with optional diagonal katana `slash_out: true`) and animated meaning scenes from `story_scenes.py`.

## 2. Invariants (60fps & Seek-Safe)

1. **True 60 fps (`fps: 60`):** `CodeLyric.fr()` snaps keyframes to `1/60 s` (`16.67 ms`), characters reveal smoothly (`char_fade_s = 0.065`), and every `#world` / `#caret` tween clamps its duration to `< next_t - cur_t` so consecutive tweens never overlap backwards.
2. **Seek-safe GSAP `track()`:** Every animation (characters, camera, caret, rain, petals, broken heart split, equalizer bars, diagonal slash beam, bubbles) uses `track()` (`tl.set` + `tl.fromTo(..., immediateRender: false)`). Never use CSS `@keyframes` or bare `.to()` chains.
3. **Zero heavy CSS blur stacks:** Dark story cards use solid `#151821` / subtle border contrast + clean glow shadows instead of stacked `backdrop-filter: blur(...)`, preventing black captures in headless Chromium.
4. **Synced to audio onsets:** Every lyric line (`timed_line` / `line`) and every story scene (`at` -> `to`) aligns cleanly to `words.json` / musical phrase boundaries (`finals.py` automatically detects `data-fps="60"` from `index.html`).

## 3. Story Scene Types (`scenes[]` in `spec.json`)

- `{"type": "title_card", "at": 0, "to": 2, "title": "...", "subtitle": "...", "meta": "...", "transition": "zoom"}`
- `{"type": "code", "at": 2, "to": 7.5, "slash_out": true}`
- `{"type": "chat_bubble", "at": 7.4, "to": 10.6, "time_label": "...", "messages": [{"side": "in"|"out", "text": "...", "at": 7.7}]}`
- `{"type": "doc_petals", "at": 10.5, "to": 13.8, "text": "...", "highlight": "...", "particles": "petals"|"rain"|"sparks"}`
- `{"type": "music_card", "at": ..., "to": ..., "song": "...", "artist": "...", "text": "...", "highlights": ["..."]}`
- `{"type": "calendar_grid", "at": ..., "to": ..., "month": "...", "tag": "...", "events": [{"day": 5, "label": "...", "color": "blue"|"red"|"gray"}]}`
- `{"type": "widget_grid", "at": ..., "to": ..., "main_text": "...", "sub_text": "...", "focus_title": "...", "focus_sub": "...", "slider_label": "...", "slider_from": 0.35, "slider_to": 0.92}`
- `{"type": "stickman_scene", "at": ..., "to": ..., "pose": "sitting"|"lying"|"standing"|"reaching", "icon": "broken_heart"|"heart"|"", "rain": true, "bg_text": "...", "eyebrow": "...", "text": "..."}`
- `{"type": "notes_editor", "at": ..., "to": ..., "folder": "Catatan", "text": "..."}`
- `{"type": "lockscreen", "at": ..., "to": ..., "date_label": "...", "time_label": "23:59", "text": "...", "pose": "sitting", "song": "...", "artist": "..."}`
- `{"type": "atom_cosmos", "at": ..., "to": ..., "bg_text": "HANYA ATOM KECIL", "eyebrow": "SIAPAKAH AKU?", "text": "...", "small_word": "kecil", "big_word": "sombongnya"}`
- `{"type": "crowded_lonely", "at": ..., "to": ..., "bg_text": "RAMAI NAN SUNYI", "eyebrow": "...", "text": "...", "pings": ["...", "..."]}`
- `{"type": "light_path", "at": ..., "to": ..., "bg_text": "MENUJU CAHAYA", "eyebrow": "...", "text": "...", "sub_text": "..."}`
