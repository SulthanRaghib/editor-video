#!/usr/bin/env python3
"""Code Lyric v2: 60fps 3D IDE kinetic typography & animated story scenes for HyperFrames.

Supports two creative modes:
  - "lyrics": pure 3D-tilted dark IDE code typing (@dimsfhmii style), smooth 60fps
  - "story":  mixed 3D IDE code segments + animated meaning scenes (@alang.x style):
              title_card, chat_bubble, doc_petals, music_card, calendar_grid,
              widget_grid, stickman_scene, notes_editor, lockscreen, plus katana slash wipes.

Usage (CLI from JSON spec):
    python codelyric.py --spec spec.json --out <project-dir>
"""
from __future__ import annotations

import argparse
import html as _html
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from story_scenes import STORY_CSS, build_story_scene  # noqa: E402

SKILL = os.path.dirname(os.path.dirname(HERE))
HOUSE = json.load(open(os.path.join(HERE, "house.json"), encoding="utf-8"))

W = HOUSE["width"]
H = HOUSE["height"]
DEFAULT_FPS = HOUSE["fps"]
PAL = HOUSE["palette"]
TY = HOUSE["type"]
CAM = HOUSE["camera"]
MOT = HOUSE.get("motion", {
    "char_fade_s": 0.065, "caret_char_s": 0.045, "caret_line_s": 0.14,
    "cam_char_s": 0.44, "cam_line_s": 0.56, "pullback_s": 0.60, "transition_s": 0.36,
})

KEYWORDS = {
    "fn", "let", "const", "mut", "if", "else", "for", "while", "loop", "return",
    "match", "async", "await", "pub", "use", "mod", "struct", "enum", "impl",
    "but", "when", "and", "or", "not", "true", "false", "dan", "tapi", "jika",
    "kalau", "untuk", "adalah", "bukan", "jangan", "selalu", "pernah", "is_never",
    "tetap",
}
ERR_WORDS = {
    "killing", "its_killing", "pain", "passed_out", "rosered", "error", "panic",
    "durhaka", "hancur", "gagal", "luka", "sakit", "takut", "pinjol", "utang",
    "tersakiti", "hilang", "pergi", "berat", "kecewa",
}


def esc(s: str) -> str:
    return _html.escape(s, quote=True)


def tokenize_code(text: str):
    """Lightweight syntax tokenizer for plain code strings when explicit tokens aren't passed."""
    pat = re.compile(
        r'("(?:\\.|[^"])*"|\'(?:\\.|[^\\\'])*\'|//[^\n]*|->|=>|::|>=|<=|==|!=|'
        r'[A-Za-z_][A-Za-z0-9_]*|\d+(?:\.\d+)?|[(){}\[\];,.<>+\-*/=:&|!?]+|\s+)'
    )
    tokens = []
    parts = pat.findall(text)
    for idx, tok in enumerate(parts):
        if tok.isspace():
            tokens.append((tok, "plain"))
            continue
        if tok.startswith("//"):
            tokens.append((tok, "comment"))
        elif tok.startswith(('"', "'")):
            tokens.append((tok, "str"))
        elif tok in ("->", "=>", ">=", "<=", "==", "!=", "+", "-", "*", "/", "="):
            tokens.append((tok, "op"))
        elif tok in ("::", ".", ","):
            tokens.append((tok, "muted"))
        elif re.fullmatch(r"[(){}\[\];:!?]+", tok):
            tokens.append((tok, "punct"))
        elif tok.lower() in ERR_WORDS:
            tokens.append((tok, "err"))
        elif tok.lower() in KEYWORDS:
            tokens.append((tok, "kw"))
        elif tok[0].isupper() and any(c.islower() for c in tok):
            tokens.append((tok, "type"))
        elif tok.isdigit() or re.fullmatch(r"\d+\.\d+", tok):
            tokens.append((tok, "var"))
        else:
            nxt = next((p for p in parts[idx + 1:] if not p.isspace()), "")
            tokens.append((tok, "fn" if nxt.startswith("(") else "var"))
    return tokens


def probe_dur(path: str) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


class CodeLyric:
    """Builder for 60fps 3D IDE kinetic typography and story meaning scenes."""

    def __init__(self, project_dir: str, dur: float, breadcrumb=("src", "story.rs", "fn main"),
                 audio: str | None = None, audio_vol: float = 1.0, title: str = "Code Lyric",
                 size_px: int | None = None, lang: str = "id", typing_sfx: bool = False,
                 fps: int | None = None, mode: str = "lyrics"):
        self.P = os.path.abspath(project_dir)
        self.dur = float(dur)
        self.fps = int(fps or DEFAULT_FPS)
        self.mode = mode if mode in ("lyrics", "story") else "lyrics"
        self.breadcrumb = breadcrumb
        self.audio = audio
        self.audio_vol = audio_vol
        self.title = title
        self.lang = lang
        self.size_px = size_px or TY["size_px"]
        self.line_h = round(self.size_px * (TY["line_height_px"] / TY["size_px"]))
        self.char_w = self.size_px * TY["char_advance_em"]
        self.typing_sfx = typing_sfx
        self.lines = []
        self.popups = []
        self.badges = []
        self.selections = []
        self.pullbacks = []
        self.scenes = []
        self.sfx_events = []

    def fr(self, t: float) -> float:
        return round(round(t * self.fps) / self.fps, 4)

    def line(self, tokens, t0: float, t1: float, indent: int = 0, tilt: dict | None = None,
             caret_color: str | None = None, wavy: list[str] | None = None, hold_caret: bool = True):
        """Add a line typed uniformly across [t0, t1]."""
        toks = tokenize_code(tokens) if isinstance(tokens, str) else list(tokens)
        idx = len(self.lines)
        self.lines.append({
            "idx": idx, "tokens": toks, "t0": float(t0), "t1": float(t1),
            "timed_parts": None, "indent": int(indent), "tilt": tilt,
            "caret_color": caret_color, "wavy": set(wavy or []), "hold_caret": hold_caret,
        })
        return idx

    def timed_line(self, parts, indent: int = 0, tilt: dict | None = None,
                   caret_color: str | None = None, wavy: list[str] | None = None):
        """Add a line where each part has explicit timings: [(text, role, t_start, t_end), ...]."""
        toks = [(p[0], p[1]) for p in parts]
        idx = len(self.lines)
        self.lines.append({
            "idx": idx, "tokens": toks, "t0": float(parts[0][2]), "t1": float(parts[-1][3]),
            "timed_parts": [(p[0], p[1], float(p[2]), float(p[3])) for p in parts],
            "indent": int(indent), "tilt": tilt, "caret_color": caret_color,
            "wavy": set(wavy or []), "hold_caret": True,
        })
        return idx

    def autocomplete(self, at: float, to: float, items: list[str], selected: int = 0, line_idx: int | None = None):
        """Show a VS Code autocomplete dropdown below the active caret."""
        self.popups.append({
            "at": float(at), "to": float(to), "items": list(items),
            "selected": int(selected),
            "line_idx": line_idx if line_idx is not None else max(0, len(self.lines) - 1),
        })

    def badge(self, line_idx: int, at: float, text: str = "thread", color: str | None = None):
        """Show an inline IDE diagnostic pill next to a line."""
        self.badges.append({"line_idx": int(line_idx), "at": float(at), "text": text, "color": color})

    def select_token(self, line_idx: int, token_text: str, at: float, to: float | None = None):
        """Wrap a token on line_idx in a cyan selection box from `at` onward."""
        self.selections.append({"line_idx": int(line_idx), "token": token_text, "at": float(at), "to": to})

    def pullback(self, at: float, dur: float = 1.2, scale: float = 0.64, sfx: bool = True):
        """Smoothly pull the 3D camera back to show the wider code block."""
        self.pullbacks.append({"at": float(at), "dur": float(dur), "scale": float(scale), "sfx": sfx})

    def scene(self, spec: dict):
        """Add an animated story/meaning scene or 'code' window for `mode='story'`."""
        self.scenes.append(dict(spec))
        self.mode = "story"

    def sfx(self, kit_id: str, at: float, vol: float = 0.16):
        self.sfx_events.append((kit_id, float(at), float(vol)))

    def _ensure_assets(self):
        os.makedirs(f"{self.P}/assets/fonts", exist_ok=True)
        for _, stem, _, _ in TY["font_files"]:
            for sub in ("latin", "cyrillic"):
                src = os.path.join(SKILL, "templates", "fonts", f"{stem}-{sub}.woff2")
                dst = f"{self.P}/assets/fonts/{stem}-{sub}.woff2"
                if os.path.exists(src) and not os.path.exists(dst):
                    shutil.copy(src, dst)
        for lic_name in ("LICENSE-JetBrainsMono.txt", "LICENSE-Inter.txt", "LICENSE-PlayfairDisplay.txt"):
            lic_src = os.path.join(SKILL, "templates", "fonts", lic_name)
            lic_dst = f"{self.P}/assets/fonts/{lic_name}"
            if os.path.exists(lic_src) and not os.path.exists(lic_dst):
                shutil.copy(lic_src, lic_dst)

        if self.audio:
            os.makedirs(f"{self.P}/assets", exist_ok=True)
            if not os.path.isabs(self.audio) and os.path.exists(os.path.join(self.P, self.audio)):
                pass
            elif os.path.exists(self.audio):
                ext = os.path.splitext(self.audio)[1] or ".mp3"
                dst = os.path.join(self.P, "assets", f"track{ext}")
                if os.path.abspath(self.audio) != os.path.abspath(dst):
                    shutil.copy(self.audio, dst)
                self.audio = f"assets/track{ext}"

    def _copy_sfx(self):
        man_path = os.path.join(SKILL, "library", "sfx", "manifest.json")
        if not os.path.exists(man_path):
            return []
        man = json.load(open(man_path, encoding="utf-8"))
        os.makedirs(f"{self.P}/assets/sfx", exist_ok=True)
        tags = []
        lens = {}
        for i, (kit_id, at, vol) in enumerate(sorted(self.sfx_events, key=lambda x: x[1])):
            if kit_id not in man:
                continue
            dst = f"{self.P}/assets/sfx/{kit_id}.wav"
            if not os.path.exists(dst):
                shutil.copy(os.path.join(SKILL, "library", "sfx", man[kit_id]["file"]), dst)
            if kit_id not in lens:
                lens[kit_id] = round(probe_dur(dst), 3)
            at_clamped = max(0.0, min(self.dur - 0.05, at))
            dd = min(lens[kit_id], self.dur - at_clamped)
            if dd > 0.04:
                tags.append(
                    f'<audio id="sfx{i}" src="assets/sfx/{kit_id}.wav" data-start="{self.fr(at_clamped):.4f}" '
                    f'data-duration="{dd:.4f}" data-track-index="{210 + i}" data-volume="{vol}"></audio>'
                )
        return tags

    def _build_ide_dom_and_js(self):
        """Construct IDE DOM lines, reflections, carets, popups, and non-overlapping 60fps GSAP tracks."""
        fr = self.fr
        if self.pullbacks:
            for pb in self.pullbacks:
                if pb["sfx"]:
                    self.sfx(HOUSE["sound"]["pullback_sfx"], pb["at"], HOUSE["sound"]["pullback_vol"])

        char_events = []
        cid = 0
        line_html = []
        refl_html = []
        tok_colors = PAL["tokens"]
        caret_pal = PAL["caret"]

        sel_map = {}
        for s in self.selections:
            sel_map.setdefault(s["line_idx"], []).append(s)
        badge_map = {}
        for b in self.badges:
            badge_map.setdefault(b["line_idx"], []).append(b)

        last_tick = -99.0
        for li, ln in enumerate(self.lines):
            indent_cols = ln["indent"] * TY["indent_chars"]
            indent_px = round(indent_cols * self.char_w)
            spans, refl_spans = [], []
            col = indent_cols

            total_chars = sum(len(t) for t, _ in ln["tokens"])
            if ln["timed_parts"]:
                part_char_times = []
                for text, role, pa, pb in ln["timed_parts"]:
                    n_c = max(1, len(text))
                    span_dur = max(0.04, pb - pa)
                    for ci, ch in enumerate(text):
                        part_char_times.append((ch, role, pa + span_dur * (ci / n_c)))
            else:
                part_char_times = []
                n_c = max(1, total_chars)
                span_dur = max(0.08, ln["t1"] - ln["t0"])
                pos = 0
                for text, role in ln["tokens"]:
                    for ch in text:
                        part_char_times.append((ch, role, ln["t0"] + span_dur * (pos / n_c)))
                        pos += 1

            cursor_pos = 0
            for ti, (text, role) in enumerate(ln["tokens"]):
                color = tok_colors.get(role, tok_colors["plain"])
                is_wavy = text.strip() in ln["wavy"]
                sel_match = next((s for s in sel_map.get(li, []) if s["token"] == text.strip()), None)

                inner_chars, refl_chars = [], []
                for ch in text:
                    _, _, t_ch = part_char_times[cursor_pos]
                    cursor_pos += 1
                    ch_id, rch_id = f"ch_{cid}", f"rch_{cid}"
                    cid += 1
                    col += 1
                    char_events.append((ch_id, rch_id, t_ch, li, col, role, ch == " "))
                    if self.typing_sfx and not ch.isspace() and (t_ch - last_tick) >= HOUSE["sound"]["typing_min_gap"]:
                        self.sfx(HOUSE["sound"]["typing_sfx"], t_ch, HOUSE["sound"]["typing_vol"])
                        last_tick = t_ch
                    ech = esc(ch)
                    inner_chars.append(f'<span id="{ch_id}" class="ch" style="color:{color}">{ech}</span>')
                    refl_chars.append(f'<span id="{rch_id}" class="ch" style="color:{color}">{ech}</span>')

                extra_cls = " tok wavy" if is_wavy else " tok"
                sel_attr = ""
                if sel_match:
                    sel_id = f"sel_{li}_{ti}"
                    sel_attr = f' id="{sel_id}"'
                    sel_match["_dom_id"] = sel_id
                spans.append(f'<span{sel_attr} class="{extra_cls.strip()}">{"".join(inner_chars)}</span>')
                refl_spans.append(f'<span class="{extra_cls.strip()}">{"".join(refl_chars)}</span>')

            b_html = ""
            for bi, b in enumerate(badge_map.get(li, [])):
                bid = f"bdg_{li}_{bi}"
                b["_dom_id"] = bid
                bg = PAL["badge_bg"]
                fg = b["color"] or PAL["badge_fg"]
                b_html += f'<span id="{bid}" class="badge" style="background:{bg};color:{fg};border-color:{fg}44">{esc(b["text"])}</span>'

            y_px = li * self.line_h
            line_html.append(
                f'<div id="ln_{li}" class="ln" style="top:{y_px}px;padding-left:{indent_px}px">'
                f'{"".join(spans)}{b_html}</div>'
            )
            refl_y = y_px + self.line_h - round(self.size_px * 0.14)
            refl_html.append(
                f'<div id="refl_{li}" class="refl" style="top:{refl_y}px;padding-left:{indent_px}px">'
                f'{"".join(refl_spans)}</div>'
            )

        max_indent = max((ln["indent"] for ln in self.lines), default=0)
        total_h = max(1, len(self.lines)) * self.line_h
        guides_html = "".join(
            f'<div class="guide" style="left:{round(g * TY["indent_chars"] * self.char_w)}px;height:{total_h}px"></div>'
            for g in range(1, max_indent + 1)
        )

        # Autocomplete popups anchored near active caret
        popups_html = []
        for pi, pop in enumerate(self.popups):
            pid = f"pop_{pi}"
            pop["_dom_id"] = pid
            li_p = pop["line_idx"]
            ln = self.lines[li_p]
            indent_c = ln["indent"] * TY["indent_chars"]
            end_cols = indent_c + sum(len(t) for t, _ in ln["tokens"])
            active_col = max(
                [c for _, _, t_c, li_c, c, _, _ in char_events if li_c == li_p and t_c <= pop["at"]] or [end_cols]
            )
            y_pop = (li_p + 1) * self.line_h + 12
            x_pop = round(max(indent_c, active_col - 7) * self.char_w)
            rows = []
            for ri, item in enumerate(pop["items"]):
                act = " pop-act" if ri == pop["selected"] else ""
                icon = "λ" if ri == pop["selected"] else "▫"
                rows.append(f'<div class="pop-row{act}"><span>{icon}</span><span>{esc(item)}</span></div>')
            popups_html.append(
                f'<div id="{pid}" class="popup" style="left:{x_pop}px;top:{y_pop}px">{"".join(rows)}</div>'
            )

        bc_dir = self.breadcrumb[0] if self.breadcrumb else "src"
        bc_file = self.breadcrumb[1] if len(self.breadcrumb) > 1 else "main.rs"
        bc_fn = self.breadcrumb[2] if len(self.breadcrumb) > 2 else "fn main"
        bc_html = (
            f'<div id="crumb"><span class="cd">{esc(bc_dir)}</span><span class="cs">›</span>'
            f'<span class="cf">{esc(bc_file)}</span><span class="cs">›</span>'
            f'<span class="ck">fn</span> <span class="cn">{esc(bc_fn.replace("fn ", ""))}</span></div>'
        )

        tilts = CAM["tilts"]
        def tilt_of(li):
            t = self.lines[li]["tilt"]
            return t if t else tilts[li % len(tilts)]

        js = []
        ch_fade = MOT["char_fade_s"]

        # 1. Smooth 60fps per-character reveal
        for ch_id, rch_id, t_ch, li, col, role, is_sp in char_events:
            t_r = fr(t_ch)
            js.append(
                f'track("#{ch_id}", {{autoAlpha:0, y:6, scale:0.95}})'
                f'.to({t_r:.4f}, {{autoAlpha:1, y:0, scale:1}}, {ch_fade:.3f}, "power3.out");'
            )
            js.append(
                f'track("#{rch_id}", {{autoAlpha:0}})'
                f'.to({t_r:.4f}, {{autoAlpha:1}}, {ch_fade:.3f}, "power2.out");'
            )

        # 2. Line depth-of-field + active bar + mirrored reflection
        first_t = self.lines[0]["t0"] if self.lines else 0.0
        js.append(f'const bar = track("#active-bar", {{y:0, autoAlpha:{1 if first_t <= 0.1 else 0}}});')
        for li, ln in enumerate(self.lines):
            y_px = li * self.line_h
            t0 = fr(ln["t0"])
            next_t = fr(self.lines[li + 1]["t0"]) if li + 1 < len(self.lines) else self.dur + 1.0
            if not (li == 0 and first_t <= 0.1):
                dur_b = min(0.24, max(0.06, (next_t - t0) * 0.6))
                js.append(f'bar.to({t0:.4f}, {{y:{y_px}, autoAlpha:1}}, {dur_b:.3f}, "power3.out");')
            lt = f"ln{li}"
            init_op = 1.0 if li == 0 and first_t <= 0.1 else 0.0
            js.append(f'const {lt} = track("#ln_{li}", {{autoAlpha:{init_op}}});')
            if init_op == 0.0:
                js.append(f'{lt}.to({t0:.4f}, {{autoAlpha:1}}, 0.14, "power2.out");')
            for step_k, op_val in ((1, 0.68), (2, 0.38), (3, 0.16)):
                if li + step_k < len(self.lines):
                    tk = fr(self.lines[li + step_k]["t0"])
                    nxt_k = fr(self.lines[li + step_k + 1]["t0"]) if li + step_k + 1 < len(self.lines) else self.dur + 1.0
                    dur_d = min(0.38, max(0.08, (nxt_k - tk) * 0.8))
                    js.append(f'{lt}.to({tk:.4f}, {{autoAlpha:{op_val}}}, {dur_d:.3f}, "power2.out");')
            rt = f"rf{li}"
            init_r = 0.28 if li == 0 and first_t <= 0.1 else 0.0
            js.append(f'const {rt} = track("#refl_{li}", {{autoAlpha:{init_r}}});')
            if init_r == 0.0:
                js.append(f'{rt}.to({t0:.4f}, {{autoAlpha:0.28}}, 0.16, "power2.out");')
            if li + 1 < len(self.lines):
                js.append(f'{rt}.to({next_t:.4f}, {{autoAlpha:0}}, 0.14, "power2.in");')

        # 3. Caret non-overlapping 60fps glide
        if char_events:
            c0 = char_events[0]
            cc0 = self.lines[0]["caret_color"] or caret_pal.get(c0[5], caret_pal["default"])
            init_x = round(self.lines[0]["indent"] * TY["indent_chars"] * self.char_w)
            js.append(
                f'const cr = track("#caret", {{x:{init_x}, y:{round(self.size_px*0.16)}, '
                f'backgroundColor:"{cc0}", boxShadow:"0 0 18px {cc0}", autoAlpha:1}});'
            )
            prev_li = 0
            for ci, (_, _, t_ch, li, col, role, is_sp) in enumerate(char_events):
                t_r = fr(t_ch)
                nxt_t = fr(char_events[ci + 1][2]) if ci + 1 < len(char_events) else self.dur + 1.0
                gap = max(1.0 / self.fps, nxt_t - t_r - 0.004)
                cx = round(col * self.char_w)
                cy = li * self.line_h + round(self.size_px * 0.16)
                cc = self.lines[li]["caret_color"] or caret_pal.get(role, caret_pal["default"])
                nom_c = MOT["caret_line_s"] if li != prev_li else MOT["caret_char_s"]
                dur_c = min(nom_c, gap)
                js.append(
                    f'cr.to({t_r:.4f}, {{x:{cx}, y:{cy}, backgroundColor:"{cc}", '
                    f'boxShadow:"0 0 18px {cc}"}}, {dur_c:.4f}, "sine.out");'
                )
                prev_li = li

        # 4. Non-overlapping continuous 60fps 3D camera glides + centered pullbacks
        if self.lines:
            tx_base, ty_base = CAM["target_x"], CAM["target_y"]
            ln0 = self.lines[0]
            t0_tilt = tilt_of(0)
            wx0 = round(tx_base - (ln0["indent"] * TY["indent_chars"] + 2) * self.char_w)
            wy0 = round(ty_base)
            js.append(
                f'const cam = track("#world", {{x:{wx0}, y:{wy0}, scale:1, '
                f'rotateX:{t0_tilt["rx"]}, rotateY:{t0_tilt["ry"]}, rotateZ:{t0_tilt["rz"]}}});'
            )
            cam_pts = []
            last_kept = -1.0
            for k, ev in enumerate(char_events):
                _, _, t_ch, li, col, _, is_sp = ev
                is_start = (k == 0 or char_events[k - 1][3] != li)
                tf = fr(t_ch)
                if is_start or (tf - last_kept >= 0.14) or (is_sp and tf - last_kept >= 0.09):
                    cam_pts.append((tf, li, col, is_start))
                    last_kept = tf

            def in_pullback(t):
                return any(pb["at"] <= t < pb["at"] + pb["dur"] for pb in self.pullbacks)

            sorted_pbs = sorted(self.pullbacks, key=lambda x: x["at"])
            max_cols = max(
                (
                    l["indent"] * TY["indent_chars"]
                    + sum(len(t) for t, _ in l["tokens"])
                    + sum(len(b["text"]) + 4 for b in badge_map.get(l["idx"], []))
                    for l in self.lines
                ),
                default=20,
            )

            # Collect camera keyframes first so durations never overlap the next keyframe
            cam_keys = []
            pb_idx = 0
            for t_c, li, col, is_start in cam_pts:
                while pb_idx < len(sorted_pbs) and t_c >= sorted_pbs[pb_idx]["at"]:
                    pb = sorted_pbs[pb_idx]
                    pb_idx += 1
                    pb_li = max(0, sum(1 for l in self.lines if l["t0"] <= pb["at"]) - 1)
                    eff_scale = min(pb["scale"], (W - 144) / max(1.0, max_cols * self.char_w))
                    pb_w = max_cols * self.char_w * eff_scale
                    pb_x = max(72, min(220, round((W - pb_w) / 2)))
                    pb_y = round(max(280, ty_base - pb_li * self.line_h * eff_scale * 0.65))
                    cam_keys.append((fr(pb["at"]), MOT["pullback_s"], "power3.inOut",
                                     f'{{x:{pb_x}, y:{pb_y}, scale:{eff_scale:.3f}, rotateX:4, rotateY:-5, rotateZ:-1}}'))
                if in_pullback(t_c):
                    continue
                tilt = tilt_of(li)
                wx = round(tx_base - max(2.5, col - 2.0) * self.char_w)
                wy = round(ty_base - li * self.line_h)
                nom_m = MOT["cam_line_s"] if is_start else MOT["cam_char_s"]
                cam_keys.append((t_c, nom_m, "power2.inOut",
                                 f'{{x:{wx}, y:{wy}, scale:1, rotateX:{tilt["rx"]}, rotateY:{tilt["ry"]}, rotateZ:{tilt["rz"]}}}'))
            while pb_idx < len(sorted_pbs):
                pb = sorted_pbs[pb_idx]
                pb_idx += 1
                pb_li = max(0, sum(1 for l in self.lines if l["t0"] <= pb["at"]) - 1)
                eff_scale = min(pb["scale"], (W - 144) / max(1.0, max_cols * self.char_w))
                pb_w = max_cols * self.char_w * eff_scale
                pb_x = max(72, min(220, round((W - pb_w) / 2)))
                pb_y = round(max(280, ty_base - pb_li * self.line_h * eff_scale * 0.65))
                cam_keys.append((fr(pb["at"]), MOT["pullback_s"], "power3.inOut",
                                 f'{{x:{pb_x}, y:{pb_y}, scale:{eff_scale:.3f}, rotateX:4, rotateY:-5, rotateZ:-1}}'))

            cam_keys.sort(key=lambda x: x[0])
            for ki, (kt, nom_d, ease, props) in enumerate(cam_keys):
                nxt_kt = cam_keys[ki + 1][0] if ki + 1 < len(cam_keys) else self.dur + 1.0
                safe_d = min(nom_d, max(2.0 / self.fps, nxt_kt - kt - 0.008))
                js.append(f'cam.to({kt:.4f}, {props}, {safe_d:.4f}, "{ease}");')

        # 5. Popups, badges, selection boxes
        for pop in self.popups:
            pid = pop["_dom_id"]
            js.append(
                f'track("#{pid}", {{autoAlpha:0, y:16, scale:0.94}})'
                f'.to({fr(pop["at"]):.4f}, {{autoAlpha:1, y:0, scale:1}}, 0.20, "back.out(1.7)")'
                f'.to({fr(pop["to"]):.4f}, {{autoAlpha:0, y:-10, scale:0.96}}, 0.16, "power2.in");'
            )
        for b in self.badges:
            bid = b["_dom_id"]
            js.append(f'track("#{bid}", {{autoAlpha:0, scale:0.7}}).to({fr(b["at"]):.4f}, {{autoAlpha:1, scale:1}}, 0.20, "back.out(2.0)");')
        for s in self.selections:
            sid = s.get("_dom_id")
            if sid:
                js.append(
                    f'track("#{sid}", {{backgroundColor:"transparent", outlineColor:"transparent"}})'
                    f'.to({fr(s["at"]):.4f}, {{backgroundColor:"{PAL["select_bg"]}", outlineColor:"{PAL["select_border"]}"}}, 0.18, "power2.out");'
                )

        ide_html = (
            f'{bc_html}<div id="stage"><div id="world">'
            f'{guides_html}<div id="active-bar"></div>{"".join(refl_html)}{"".join(line_html)}'
            f'<div id="caret"></div>{"".join(popups_html)}</div></div>'
        )
        return ide_html, js, len(char_events)

    def build(self):
        self._ensure_assets()
        os.makedirs(f"{self.P}/build", exist_ok=True)
        fr = self.fr

        ide_html, ide_js, n_chars = self._build_ide_dom_and_js()

        js_parts = ["""
const tl = gsap.timeline({ paused: true });
window.__timelines = window.__timelines || {};
function track(sel, base) {
  let st = { ...base };
  tl.set(sel, st, 0);
  return {
    to(at, next, dur, ease = "power2.out") {
      const from = { ...st };
      st = { ...st, ...next };
      tl.fromTo(sel, from, { ...st, duration: Math.max(0.001, dur), ease, immediateRender: false }, at);
      return this;
    },
    set(at, next) {
      const from = { ...st };
      st = { ...st, ...next };
      tl.fromTo(sel, from, { ...st, duration: 0.001, ease: "none", immediateRender: false }, at);
      return this;
    }
  };
}
"""]
        js_parts.extend(ide_js)

        story_html_parts = []
        if self.mode == "story" and self.scenes:
            code_wins = [sc for sc in self.scenes if sc.get("type") == "code"]
            other_scenes = [(i, sc) for i, sc in enumerate(self.scenes) if sc.get("type") != "code"]

            # Manage #ide-layer visibility across code_windows
            if code_wins:
                first_cw = min(float(c["at"]) for c in code_wins)
                tr_expr = f'const ide = track("#ide-layer", {{autoAlpha:{1 if first_cw <= 0.08 else 0}, scale:1}});'
                js_parts.append(tr_expr)
                slash_overlays = []
                for ci, cw in enumerate(sorted(code_wins, key=lambda x: float(x["at"]))):
                    a, b = float(cw["at"]), float(cw["to"])
                    td = min(0.32, max(0.14, (b - a) * 0.14))
                    if not (ci == 0 and a <= 0.08):
                        js_parts.append(f'ide.to({fr(a):.4f}, {{autoAlpha:1, scale:1}}, {td:.3f}, "power3.out");')
                    if cw.get("slash_out"):
                        sl_t = fr(max(a + 0.1, b - 0.36))
                        sl_id = f"ide_slash_{ci}"
                        slash_overlays.append(f'<div id="{sl_id}" class="slash-beam"></div>')
                        js_parts.append(
                            f'track("#{sl_id}", {{autoAlpha:0, x:-1300, y:320}})'
                            f'.to({sl_t:.4f}, {{autoAlpha:1, x:0, y:0}}, 0.14, "power4.out")'
                            f'.to({fr(min(b, sl_t + 0.16)):.4f}, {{autoAlpha:0, x:1300, y:-320}}, 0.18, "power2.in");'
                        )
                        self.sfx(HOUSE["sound"].get("slash_sfx", "whoosh-1"), sl_t, HOUSE["sound"].get("slash_vol", 0.22))
                    if b < self.dur - 0.05:
                        js_parts.append(f'ide.to({fr(max(a + td, b - td)):.4f}, {{autoAlpha:0, scale:1.05}}, {td:.3f}, "power2.in");')
                story_html_parts.extend(slash_overlays)
            else:
                js_parts.append('track("#ide-layer", {autoAlpha:0});')

            for idx, sc in other_scenes:
                sh, sjs = build_story_scene(sc, idx, fr, self.sfx, HOUSE["sound"])
                story_html_parts.append(sh)
                js_parts.extend(sjs)

        aud_tags = []
        if self.audio:
            src_path = os.path.join(self.P, self.audio)
            adur = min(self.dur, probe_dur(src_path)) if os.path.exists(src_path) else self.dur
            aud_tags.append(
                f'<audio id="bgm" src="{esc(self.audio)}" data-start="0" data-duration="{adur:.3f}" '
                f'data-track-index="200" data-volume="{self.audio_vol}"></audio>'
            )
        aud_tags.extend(self._copy_sfx())

        faces = "".join(
            f"@font-face {{ font-family: '{fam}'; src: url('assets/fonts/{stem}-latin.woff2') format('woff2'); "
            f"font-weight: {wt}; font-style: {sty}; }}\n"
            for fam, stem, wt, sty in TY["font_files"]
        )

        css = f"""
{faces}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; background: {PAL['bg']}; overflow: hidden; }}
#root {{
  position: relative; width: {W}px; height: {H}px; overflow: hidden;
  background: radial-gradient(ellipse at 50% 48%, #0E131D 0%, {PAL['bg']} 72%);
  font-family: '{TY['font']}', monospace;
}}
#ide-layer {{ position: absolute; inset: 0; }}
#crumb {{
  position: absolute; left: 56px; top: 96px; z-index: 20;
  font-size: {TY['breadcrumb_px']}px; font-weight: 500; letter-spacing: 0.01em;
  color: {PAL['breadcrumb']}; opacity: 0.72; display: flex; align-items: center; gap: 12px;
  text-shadow: 0 2px 12px rgba(0,0,0,0.8);
}}
#crumb .cs {{ opacity: 0.45; }}
#crumb .ck {{ color: {PAL['tokens']['err']}; font-weight: 700; }}
#crumb .cn {{ color: {PAL['tokens']['var']}; font-weight: 700; }}
#stage {{
  position: absolute; inset: 0;
  perspective: {CAM['perspective']}px;
  perspective-origin: 50% 52%;
}}
#world {{
  position: absolute; left: 0; top: 0;
  transform-style: preserve-3d; transform-origin: 0 0;
}}
.guide {{ position: absolute; top: 0; width: 2px; background: {PAL['indent_guide']}; }}
#active-bar {{
  position: absolute; left: -400px; width: 3200px; height: {self.line_h}px;
  background: {PAL['active_bg']};
  border-top: 1px solid {PAL['active_border']};
  border-bottom: 1px solid {PAL['active_border']};
}}
.ln {{
  position: absolute; left: 0; height: {self.line_h}px;
  display: flex; align-items: center; white-space: pre;
  font-size: {self.size_px}px; font-weight: 700; line-height: 1;
  text-shadow: 0 0 22px rgba(255,255,255,0.08);
}}
.refl {{
  position: absolute; left: 0; height: {self.line_h}px;
  display: flex; align-items: center; white-space: pre;
  font-size: {self.size_px}px; font-weight: 700; line-height: 1;
  transform: scaleY(-1); transform-origin: 50% 50%; pointer-events: none;
  -webkit-mask-image: linear-gradient(to top, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0) 72%);
  mask-image: linear-gradient(to top, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0) 72%);
}}
.tok {{ display: inline-flex; align-items: center; border-radius: 8px; outline: 2px solid transparent; padding: 2px 0; }}
.wavy {{ text-decoration: underline wavy {PAL['tokens']['err']}; text-underline-offset: 8px; text-decoration-thickness: 3px; }}
.ch {{ display: inline-block; white-space: pre; }}
#caret {{
  position: absolute; left: 0; top: 0;
  width: 6px; height: {round(self.size_px * 1.06)}px; border-radius: 3px; z-index: 10;
}}
.badge {{
  display: inline-flex; align-items: center; margin-left: 24px;
  padding: 6px 18px; border-radius: 10px; border: 2px solid;
  font-size: {round(self.size_px * 0.44)}px; font-weight: 700; letter-spacing: 0.02em;
}}
.popup {{
  position: absolute; z-index: 15; min-width: 340px;
  background: {PAL['popup_bg']}; border: 2px solid {PAL['popup_border']};
  border-radius: 14px; padding: 10px; box-shadow: 0 24px 60px rgba(0,0,0,0.75);
}}
.pop-row {{
  display: flex; align-items: center; gap: 14px;
  padding: 10px 18px; border-radius: 8px;
  font-size: {round(self.size_px * 0.48)}px; font-weight: 500; color: {PAL['tokens']['muted']};
}}
.pop-act {{ background: {PAL['popup_active']}; color: #FFFFFF; font-weight: 700; }}
#vig {{
  position: absolute; inset: 0; pointer-events: none; z-index: 30;
  background: radial-gradient(ellipse at 50% 52%, rgba(0,0,0,0) 44%, rgba(0,0,0,0.74) 100%);
}}
{STORY_CSS if self.mode == "story" else ""}
"""

        story_dom = f'<div class="sc-layer">{"".join(story_html_parts)}</div>' if story_html_parts else ""
        html = f"""<!doctype html>
<html lang="{self.lang}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>{esc(self.title)}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-width="{W}" data-height="{H}" data-duration="{self.dur:.3f}" data-fps="{self.fps}">
  <div id="ide-layer">{ide_html}</div>
  {story_dom}
  <div id="vig"></div>
  {''.join(aud_tags)}
  <script>
{''.join(js_parts)}
tl.set({{}}, {{}}, {self.dur:.3f});
window.__timelines["main"] = tl;
  </script>
</div>
</body>
</html>
"""
        idx_path = os.path.join(self.P, "index.html")
        open(idx_path, "w", encoding="utf-8", newline="\n").write(html)
        meta = {
            "fps": self.fps, "mode": self.mode, "duration": self.dur,
            "lines": len(self.lines), "chars": n_chars, "scenes": len(self.scenes),
            "popups": len(self.popups), "badges": len(self.badges), "pullbacks": len(self.pullbacks),
        }
        json.dump(meta, open(os.path.join(self.P, "build", "codelyric.json"), "w", encoding="utf-8"), indent=2)
        print(f"code-lyric built ({self.mode}, {self.fps}fps): {len(self.lines)} lines, {n_chars} chars, {len(self.scenes)} scenes, {self.dur:.2f}s -> {idx_path}")
        return idx_path

    @classmethod
    def from_json(cls, spec_path: str, project_dir: str):
        s = json.load(open(spec_path, encoding="utf-8-sig"))
        c = cls(
            project_dir=project_dir,
            dur=s["dur"],
            breadcrumb=tuple(s.get("breadcrumb", ("src", "story.rs", "fn main"))),
            audio=s.get("audio"),
            audio_vol=s.get("audio_vol", 1.0),
            title=s.get("title", "Code Lyric"),
            size_px=s.get("size_px"),
            lang=s.get("lang", "id"),
            typing_sfx=s.get("typing_sfx", False),
            fps=s.get("fps"),
            mode=s.get("mode", "story" if s.get("scenes") else "lyrics"),
        )
        for ln in s.get("lines", []):
            if "parts" in ln:
                c.timed_line(ln["parts"], indent=ln.get("indent", 0), tilt=ln.get("tilt"),
                             caret_color=ln.get("caret_color"), wavy=ln.get("wavy"))
            else:
                c.line(ln["tokens"], ln["t0"], ln["t1"], indent=ln.get("indent", 0), tilt=ln.get("tilt"),
                       caret_color=ln.get("caret_color"), wavy=ln.get("wavy"))
        for p in s.get("popups", []):
            c.autocomplete(p["at"], p["to"], p["items"], selected=p.get("selected", 0), line_idx=p.get("line_idx"))
        for b in s.get("badges", []):
            c.badge(b["line_idx"], b["at"], text=b.get("text", "thread"), color=b.get("color"))
        for sel in s.get("selections", []):
            c.select_token(sel["line_idx"], sel["token"], sel["at"], to=sel.get("to"))
        for pb in s.get("pullbacks", []):
            c.pullback(pb["at"], dur=pb.get("dur", 1.2), scale=pb.get("scale", 0.64), sfx=pb.get("sfx", True))
        for sc in s.get("scenes", []):
            c.scene(sc)
        return c


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True, help="JSON spec file describing lines, timings, and optional story scenes")
    ap.add_argument("--out", required=True, help="HyperFrames output project directory")
    args = ap.parse_args()
    CodeLyric.from_json(args.spec, args.out).build()


if __name__ == "__main__":
    main()
