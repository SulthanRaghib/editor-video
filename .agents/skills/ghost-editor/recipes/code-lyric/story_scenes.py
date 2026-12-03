#!/usr/bin/env python3
"""Story scene renderers for Code Lyric v2 (`mode: "story"`).

Provides 60fps, seek-safe GSAP `track()` HTML/CSS/SVG scene modules that dramatize
song/voiceover meaning alongside 3D IDE code typing:
  - title_card, chat_bubble, doc_petals, music_card, calendar_grid,
    widget_grid, stickman_scene, notes_editor, lockscreen
"""
from __future__ import annotations

import html as _html
import math


def esc(s: str) -> str:
    return _html.escape(str(s), quote=True)


STORY_CSS = """
.sc-layer {
  position: absolute; inset: 0; overflow: hidden;
  perspective: 960px; perspective-origin: 50% 50%;
}
.sc-card {
  position: absolute; inset: 0;
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  perspective: 960px; perspective-origin: 50% 50%;
}
.slash-beam {
  position: absolute; left: -30%; top: 50%; width: 160%; height: 14px;
  background: linear-gradient(90deg, transparent 0%, #FFFFFF 35%, #E0F2FE 55%, transparent 100%);
  box-shadow: 0 0 36px 8px rgba(255,255,255,0.85), 0 0 80px 18px rgba(56,189,248,0.55);
  transform: rotate(-32deg); pointer-events: none; z-index: 45;
}
/* 1. Title card */
.tc-wrap { position: relative; width: 760px; text-align: center; padding: 64px 48px; }
.tc-bracket { position: absolute; width: 28px; height: 28px; border-color: rgba(255,255,255,0.28); border-style: solid; }
.tc-tl { top: 0; left: 0; border-width: 2px 0 0 2px; }
.tc-tr { top: 0; right: 0; border-width: 2px 2px 0 0; }
.tc-bl { bottom: 0; left: 0; border-width: 0 0 2px 2px; }
.tc-br { bottom: 0; right: 0; border-width: 0 2px 2px 0; }
.tc-meta { font-family: 'JetBrains Mono', monospace; font-size: 22px; letter-spacing: 0.16em; color: #94A3B8; margin-bottom: 30px; }
.tc-badge { display: inline-flex; align-items: center; justify-content: center; width: 144px; height: 144px; border-radius: 26px; background: #131722; border: 2px solid rgba(255,255,255,0.14); margin-bottom: 38px; box-shadow: 0 24px 60px rgba(0,0,0,0.65); }
.tc-title { font-family: 'Playfair Display', Georgia, serif; font-size: 86px; font-weight: 700; letter-spacing: 0.08em; color: #F8FAFC; text-transform: uppercase; line-height: 1.08; }
.tc-sub { font-family: 'JetBrains Mono', monospace; font-size: 24px; letter-spacing: 0.22em; color: #94A3B8; margin-top: 22px; text-transform: uppercase; }

/* 2. Chat bubble */
.chat-stage { width: 880px; display: flex; flex-direction: column; gap: 26px; padding: 40px; }
.chat-time { text-align: center; font-family: 'Inter', sans-serif; font-size: 24px; color: #64748B; letter-spacing: 0.04em; margin-bottom: 8px; }
.chat-row { display: flex; width: 100%; }
.chat-row.in { justify-content: flex-start; }
.chat-row.out { justify-content: flex-end; }
.bubble { max-width: 78%; padding: 26px 38px; border-radius: 36px; font-family: 'Inter', sans-serif; font-size: 52px; font-weight: 700; line-height: 1.22; letter-spacing: -0.01em; box-shadow: 0 20px 50px rgba(0,0,0,0.55); }
.bubble.in { background: #262932; color: #F1F5F9; border-bottom-left-radius: 10px; }
.bubble.out { background: #0A84FF; color: #FFFFFF; border-bottom-right-radius: 10px; box-shadow: 0 18px 50px rgba(10,132,255,0.38); }

/* 3. Doc + particles */
.doc-bg { background: #E2E8F0; }
.doc-sheet { position: relative; width: 920px; min-height: 880px; background: #FFFFFF; border-radius: 20px; padding: 84px 72px; box-shadow: 0 36px 90px rgba(15,23,42,0.22); }
.doc-toolbar { display: flex; gap: 12px; margin-bottom: 56px; border-bottom: 2px solid #F1F5F9; padding-bottom: 24px; }
.doc-dot { width: 14px; height: 14px; border-radius: 50%; background: #CBD5E1; }
.doc-text { font-family: 'Playfair Display', Georgia, serif; font-size: 62px; font-weight: 700; line-height: 1.42; color: #1E293B; }
.doc-hl { color: #BE123C; text-decoration: underline; text-decoration-color: #E11D48; text-decoration-thickness: 5px; text-underline-offset: 10px; }
.doc-cur { display: inline-block; width: 4px; height: 60px; background: #0F172A; vertical-align: middle; margin-left: 4px; }
.petal { position: absolute; pointer-events: none; z-index: 25; }

/* 4. Music card + synced lyric */
.mc-wrap { width: 900px; display: flex; align-items: center; gap: 46px; }
.mc-player { width: 390px; background: #141720; border: 2px solid rgba(255,255,255,0.12); border-radius: 34px; padding: 34px; box-shadow: 0 34px 90px rgba(0,0,0,0.72); flex-shrink: 0; }
.mc-art { width: 100%; aspect-ratio: 1; border-radius: 22px; background: linear-gradient(135deg, #1E293B 0%, #0F172A 55%, #31102F 100%); display: flex; align-items: center; justify-content: center; margin-bottom: 28px; border: 1px solid rgba(255,255,255,0.10); }
.mc-song { font-family: 'Inter', sans-serif; font-size: 32px; font-weight: 700; color: #F8FAFC; }
.mc-artname { font-family: 'Inter', sans-serif; font-size: 24px; color: #94A3B8; margin-top: 6px; margin-bottom: 24px; }
.mc-prog-bg { width: 100%; height: 8px; border-radius: 4px; background: rgba(255,255,255,0.12); overflow: hidden; margin-bottom: 22px; }
.mc-prog-fill { height: 100%; background: #38BDF8; border-radius: 4px; transform-origin: left center; }
.mc-eq { display: flex; align-items: flex-end; justify-content: space-between; height: 54px; gap: 6px; }
.mc-bar { flex: 1; border-radius: 4px; background: linear-gradient(to top, #38BDF8, #F472B6); transform-origin: bottom center; }
.mc-lyric { flex: 1; font-family: 'Inter', sans-serif; font-size: 56px; font-weight: 700; line-height: 1.28; color: #94A3B8; }
.mc-w { display: inline-block; margin-right: 12px; }

/* 5. Calendar grid */
.cal-bg { background: #F8FAFC; }
.cal-card { width: 960px; background: #FFFFFF; border-radius: 26px; padding: 42px; box-shadow: 0 32px 80px rgba(15,23,42,0.16); border: 2px solid #E2E8F0; position: relative; }
.cal-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 32px; font-family: 'Inter', sans-serif; }
.cal-month { font-size: 46px; font-weight: 700; color: #0F172A; }
.cal-tag { padding: 10px 22px; border-radius: 12px; background: #EFF6FF; color: #2563EB; font-size: 24px; font-weight: 700; }
.cal-days { display: grid; grid-template-columns: repeat(7, 1fr); gap: 10px; }
.cal-dow { text-align: center; font-family: 'Inter', sans-serif; font-size: 20px; font-weight: 700; color: #94A3B8; padding-bottom: 8px; }
.cal-cell { height: 118px; border-radius: 14px; border: 1px solid #E2E8F0; padding: 10px; font-family: 'Inter', sans-serif; background: #FFFFFF; }
.cal-num { font-size: 22px; font-weight: 700; color: #475569; margin-bottom: 6px; }
.cal-pill { font-size: 18px; font-weight: 700; padding: 5px 8px; border-radius: 8px; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.cal-blue { background: #2563EB; }
.cal-red { background: #DC2626; }
.cal-gray { background: #475569; }
.cal-cursor { position: absolute; width: 34px; height: 34px; z-index: 20; pointer-events: none; }

/* 6. Widget grid */
.wg-grid { width: 900px; display: grid; grid-template-columns: 1.45fr 1fr; gap: 24px; }
.wg-tile { background: #181B24; border: 2px solid rgba(255,255,255,0.10); border-radius: 36px; padding: 34px; color: #F8FAFC; font-family: 'Inter', sans-serif; box-shadow: 0 24px 64px rgba(0,0,0,0.65); }
.wg-icons { display: flex; gap: 18px; margin-bottom: 28px; }
.wg-ico { width: 78px; height: 78px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 34px; font-weight: 700; }
.wg-big { font-size: 56px; font-weight: 700; line-height: 1.15; }
.wg-sub { font-size: 22px; color: #94A3B8; margin-top: 16px; }
.wg-slider-wrap { position: relative; height: 360px; border-radius: 36px; background: #181B24; border: 2px solid rgba(255,255,255,0.10); overflow: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.wg-slider-fill { position: absolute; left: 0; right: 0; bottom: 0; background: #FFFFFF; transform-origin: bottom center; }
.wg-slider-lbl { position: relative; z-index: 4; font-family: 'Inter', sans-serif; text-align: center; mix-blend-mode: difference; color: #FFFFFF; }

/* 7. Stickman meaning drama */
.sm-bg { background: radial-gradient(circle at 50% 44%, #111827 0%, #05070B 78%); }
.sm-ghost { position: absolute; width: 1020px; text-align: center; font-family: 'Inter', sans-serif; font-size: 118px; font-weight: 700; line-height: 1.05; color: rgba(255,255,255,0.06); text-transform: uppercase; letter-spacing: 0.04em; top: 34%; pointer-events: none; }
.sm-fg { margin-top: 34px; font-family: 'JetBrains Mono', monospace; font-size: 40px; font-weight: 700; letter-spacing: 0.14em; color: #93C5FD; text-transform: uppercase; text-align: center; max-width: 900px; }
.sm-sub { margin-top: 18px; font-family: 'Inter', sans-serif; font-size: 60px; font-weight: 700; color: #F8FAFC; text-align: center; max-width: 880px; }
.raindrop { position: absolute; width: 3px; height: 42px; background: linear-gradient(to bottom, transparent, rgba(148,163,184,0.55)); border-radius: 2px; pointer-events: none; }

/* 8. Notes editor */
.nt-wrap { width: 900px; height: 920px; background: #141416; border: 2px solid rgba(255,255,255,0.10); border-radius: 32px; padding: 54px; font-family: 'Inter', sans-serif; box-shadow: 0 36px 90px rgba(0,0,0,0.75); }
.nt-top { display: flex; justify-content: space-between; align-items: center; font-size: 32px; font-weight: 700; color: #F5C451; margin-bottom: 58px; }
.nt-body { font-size: 64px; font-weight: 700; line-height: 1.32; color: #F8FAFC; }
.nt-cur { display: inline-block; width: 5px; height: 64px; background: #F5C451; vertical-align: middle; margin-left: 4px; }

/* 9. Lockscreen */
.lk-wrap { width: 920px; height: 1520px; display: flex; flex-direction: column; align-items: center; justify-content: space-between; padding: 90px 40px 60px; font-family: 'Inter', sans-serif; }
.lk-date { font-size: 30px; color: #94A3B8; font-weight: 500; text-align: center; }
.lk-time { font-size: 168px; font-weight: 700; color: #F8FAFC; letter-spacing: -0.03em; line-height: 1.0; margin-top: 12px; text-align: center; }
.lk-lyric { font-size: 48px; font-weight: 700; color: #60A5FA; text-align: center; max-width: 840px; line-height: 1.35; }
.lk-pill { width: 820px; background: #151822; border: 2px solid rgba(255,255,255,0.12); border-radius: 34px; padding: 26px 34px; display: flex; align-items: center; justify-content: space-between; box-shadow: 0 24px 70px rgba(0,0,0,0.72); }

/* 10. Atom Cosmos (micro ego vs universe) */
.at-bg { background: radial-gradient(circle at 50% 42%, #0B1224 0%, #04060B 80%); }
.at-core { position: relative; width: 640px; height: 640px; display: flex; align-items: center; justify-content: center; }
.at-cap { margin-top: 26px; font-family: 'Inter', sans-serif; font-size: 62px; font-weight: 700; text-align: center; color: #F8FAFC; line-height: 1.28; max-width: 880px; }
.at-star { position: absolute; border-radius: 50%; background: #E2E8F0; pointer-events: none; }

/* 11. Crowded Lonely ("ramai nan sunyi") */
.cl-bg { background: radial-gradient(circle at 50% 48%, #0F172A 0%, #05070B 76%); }
.cl-node { position: absolute; border-radius: 50%; pointer-events: none; }
.cl-ping { position: absolute; padding: 12px 22px; border-radius: 22px; background: #1E293B; border: 1px solid rgba(148,163,184,0.22); color: #94A3B8; font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 700; pointer-events: none; }

/* 12. Light Path ("menuju cahaya" / "menjadi yang baik") */
.lp-bg { background: radial-gradient(ellipse at 50% 18%, #2E2412 0%, #090D16 48%, #04060A 100%); }
.lp-beam { position: absolute; top: -60px; left: 50%; width: 520px; height: 1350px; transform: translateX(-50%); background: linear-gradient(to bottom, rgba(253,224,71,0.34) 0%, rgba(56,189,248,0.14) 55%, rgba(0,0,0,0) 100%); clip-path: polygon(36% 0%, 64% 0%, 100% 100%, 0% 100%); pointer-events: none; }
.lp-floor { width: 780px; height: 3px; background: linear-gradient(90deg, transparent, #FDE68A, #38BDF8, transparent); margin-top: -12px; }
.lp-mote { position: absolute; border-radius: 50%; background: #FDE68A; pointer-events: none; }
"""


def _stickman_svg(pose: str) -> str:
    """Return glowing white vector stick-figure SVG for symbolic drama beats."""
    glow = 'stroke="#F8FAFC" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if pose == "lying":
        return (
            f'<svg width="460" height="170" viewBox="0 0 460 170">'
            f'<ellipse cx="230" cy="144" rx="185" ry="18" fill="rgba(56,189,248,0.16)" stroke="rgba(147,197,253,0.45)" stroke-width="2"/>'
            f'<circle cx="96" cy="96" r="30" {glow}/>'
            f'<path d="M 126 106 L 265 118 M 165 110 L 210 132 M 175 112 L 136 136 M 265 118 L 358 106 L 392 128 M 265 118 L 348 134 L 385 138" {glow}/>'
            f'</svg>'
        )
    if pose == "sitting":
        return (
            f'<svg width="260" height="260" viewBox="0 0 260 260">'
            f'<circle cx="118" cy="72" r="32" {glow}/>'
            f'<path d="M 116 104 Q 108 148 118 182 M 114 128 L 154 164 L 136 196 M 118 182 L 166 184 L 182 224 M 118 182 L 88 206 L 138 224" {glow}/>'
            f'</svg>'
        )
    if pose == "reaching":
        return (
            f'<svg width="280" height="310" viewBox="0 0 280 310">'
            f'<circle cx="140" cy="70" r="32" {glow}/>'
            f'<path d="M 140 102 L 140 194 M 140 128 L 82 76 M 140 128 L 204 72 M 140 194 L 104 282 M 140 194 L 176 282" {glow}/>'
            f'</svg>'
        )
    return (
        f'<svg width="260" height="300" viewBox="0 0 260 300">'
        f'<circle cx="130" cy="68" r="32" {glow}/>'
        f'<path d="M 130 100 L 130 190 M 130 126 L 86 170 M 130 126 L 174 170 M 130 190 L 98 276 M 130 190 L 162 276" {glow}/>'
        f'</svg>'
    )


def _heart_icon_svg(sid: str, kind: str) -> str:
    if kind == "broken_heart":
        return (
            f'<svg width="240" height="210" viewBox="0 0 240 210">'
            f'<g id="{sid}_hl"><path d="M116 182 L42 110 C12 80 18 32 62 26 C88 22 108 40 116 56 L108 98 L120 132 Z" fill="#DC2626"/></g>'
            f'<g id="{sid}_hr"><path d="M124 182 L198 110 C228 80 222 32 178 26 C152 22 132 40 124 56 L116 98 L128 132 Z" fill="#F87171"/></g>'
            f'</svg>'
        )
    if kind == "heart":
        return (
            '<svg width="190" height="170" viewBox="0 0 240 210">'
            '<path d="M120 186 L42 110 C12 80 18 32 62 26 C90 22 110 42 120 58 C130 42 150 22 178 26 C222 32 228 80 198 110 Z" fill="#F43F5E"/>'
            '</svg>'
        )
    return ""


def build_story_scene(sc: dict, idx: int, fr_fn, sfx_fn, sound_cfg: dict) -> tuple[str, list[str]]:
    """Build seek-safe HTML and GSAP JS for one story scene `[at, to]`."""
    t0 = float(sc["at"])
    t1 = float(sc["to"])
    kind = sc["type"]
    sid = f"sc_{idx}"
    trans = sc.get("transition", "fade")
    td = min(0.34, max(0.14, (t1 - t0) * 0.16))

    js: list[str] = []
    # Base card entrance & exit visibility using seek-safe track()
    if trans == "zoom":
        js.append(
            f'track("#{sid}", {{autoAlpha:0, scale:0.88, rotateX:4, y:36}})'
            f'.to({fr_fn(t0):.4f}, {{autoAlpha:1, scale:1, rotateX:0, y:0}}, {td:.3f}, "power3.out")'
            f'.to({fr_fn(max(t0 + td, t1 - td)):.4f}, {{autoAlpha:0, scale:1.12, y:-24}}, {td:.3f}, "power2.in");'
        )
    elif trans == "whip":
        js.append(
            f'track("#{sid}", {{autoAlpha:0, x:180, rotateY:-10}})'
            f'.to({fr_fn(t0):.4f}, {{autoAlpha:1, x:0, rotateY:0}}, {td:.3f}, "power3.out")'
            f'.to({fr_fn(max(t0 + td, t1 - td)):.4f}, {{autoAlpha:0, x:-180, rotateY:10}}, {td:.3f}, "power2.in");'
        )
    else:
        js.append(
            f'track("#{sid}", {{autoAlpha:0, scale:0.95}})'
            f'.to({fr_fn(t0):.4f}, {{autoAlpha:1, scale:1}}, {td:.3f}, "power2.out")'
            f'.to({fr_fn(max(t0 + td, t1 - td)):.4f}, {{autoAlpha:0, scale:1.03}}, {td:.3f}, "power2.in");'
        )

    slash_html = ""
    if sc.get("slash_out"):
        sl_t = fr_fn(max(t0 + 0.1, t1 - 0.36))
        slash_html = f'<div id="{sid}_slash" class="slash-beam"></div>'
        js.append(
            f'track("#{sid}_slash", {{autoAlpha:0, x:-1300, y:320}})'
            f'.to({sl_t:.4f}, {{autoAlpha:1, x:0, y:0}}, 0.14, "power4.out")'
            f'.to({fr_fn(min(t1, sl_t + 0.16)):.4f}, {{autoAlpha:0, x:1300, y:-320}}, 0.18, "power2.in");'
        )
        sfx_fn(sound_cfg.get("slash_sfx", "whoosh-1"), sl_t, sound_cfg.get("slash_vol", 0.22))

    inner = ""
    extra_cls = ""

    if kind == "title_card":
        meta = esc(sc.get("meta", "00:00 // 60FPS"))
        title = esc(sc.get("title", "JUDUL LAGU"))
        sub = esc(sc.get("subtitle", "ARTIST // STORY EDIT"))
        inner = (
            f'<div class="tc-wrap" id="{sid}_box">'
            f'<div class="tc-bracket tc-tl"></div><div class="tc-bracket tc-tr"></div>'
            f'<div class="tc-bracket tc-bl"></div><div class="tc-bracket tc-br"></div>'
            f'<div class="tc-meta">{meta}</div>'
            f'<div class="tc-badge"><svg width="64" height="64" viewBox="0 0 64 64"><path d="M32 6 L38 26 L58 32 L38 38 L32 58 L26 38 L6 32 L26 26 Z" fill="#F8FAFC"/></svg></div>'
            f'<div class="tc-title">{title}</div>'
            f'<div class="tc-sub">{sub}</div>'
            f'</div>'
        )
        js.append(f'track("#{sid}_box", {{scale:0.94}}).to({fr_fn(t0 + 0.1):.4f}, {{scale:1.02}}, {max(0.5, t1 - t0 - 0.2):.3f}, "sine.inOut");')

    elif kind == "chat_bubble":
        msgs = sc.get("messages", [])
        stamp = esc(sc.get("time_label", "Hari Ini 23:14"))
        rows = [f'<div class="chat-time">{stamp}</div>']
        for mi, m in enumerate(msgs):
            side = "out" if m.get("side") == "out" else "in"
            bid = f"{sid}_b{mi}"
            mat = fr_fn(float(m.get("at", t0 + mi * 0.7)))
            rows.append(f'<div class="chat-row {side}"><div id="{bid}" class="bubble {side}">{esc(m["text"])}</div></div>')
            dx = 80 if side == "out" else -80
            js.append(
                f'track("#{bid}", {{autoAlpha:0, scale:0.82, x:{dx}, y:28}})'
                f'.to({mat:.4f}, {{autoAlpha:1, scale:1, x:0, y:0}}, 0.34, "back.out(1.5)");'
            )
            sfx_fn("pop", mat, 0.14)
        inner = f'<div id="{sid}_cam" class="chat-stage">{"".join(rows)}</div>'
        js.append(
            f'track("#{sid}_cam", {{rotateX:4, rotateY:-6, rotateZ:-1, scale:0.96}})'
            f'.to({fr_fn(t0 + 0.1):.4f}, {{rotateX:2, rotateY:4, rotateZ:1, scale:1.03}}, {max(0.5, t1 - t0 - 0.2):.3f}, "sine.inOut");'
        )

    elif kind == "doc_petals":
        extra_cls = " doc-bg"
        text = sc.get("text", "")
        hl = sc.get("highlight", "")
        parts = text.split(hl) if hl and hl in text else [text]
        spans = []
        cid = 0
        type_t0 = t0 + 0.18
        type_span = max(0.4, (t1 - t0) * 0.68)
        total_c = max(1, len(text))

        def _chars_html(chunk: str, cls_name: str = ""):
            nonlocal cid
            out = []
            for ch in chunk:
                chid = f"{sid}_c{cid}"
                tc = fr_fn(type_t0 + type_span * (cid / total_c))
                cid += 1
                js.append(
                    f'track("#{chid}", {{display:"none", autoAlpha:0}})'
                    f'.set({tc:.4f}, {{display:"inline"}})'
                    f'.to({tc:.4f}, {{autoAlpha:1}}, 0.05, "power2.out");'
                )
                out.append(f'<span id="{chid}">{esc(ch)}</span>')
            s = "".join(out)
            return f'<span class="{cls_name}">{s}</span>' if cls_name else s

        if len(parts) > 1:
            spans.append(_chars_html(parts[0]))
            for p in parts[1:]:
                spans.append(_chars_html(hl, "doc-hl"))
                spans.append(_chars_html(p))
        else:
            spans.append(_chars_html(text))

        # Falling rose petals
        petals = []
        p_kind = sc.get("particles", "petals")
        for pi in range(14):
            pid = f"{sid}_pt{pi}"
            px = 60 + ((pi * 73) % 940)
            y0 = -80 - (pi % 4) * 140
            y1 = 1980
            rot = 140 + (pi * 47) % 220
            col = "#E11D48" if p_kind == "petals" else ("#38BDF8" if p_kind == "rain" else "#FACC15")
            shape = (
                f'<ellipse cx="14" cy="18" rx="11" ry="16" fill="{col}" opacity="0.88"/>'
                if p_kind == "petals"
                else f'<circle cx="10" cy="10" r="7" fill="{col}" opacity="0.85"/>'
            )
            petals.append(f'<svg id="{pid}" class="petal" width="32" height="36" style="left:{px}px;top:0">{shape}</svg>')
            p_start = fr_fn(t0 + (pi * 0.11) % max(0.3, (t1 - t0) * 0.45))
            p_dur = max(0.8, t1 - p_start)
            js.append(
                f'track("#{pid}", {{y:{y0}, x:0, rotation:0, autoAlpha:0}})'
                f'.to({p_start:.4f}, {{autoAlpha:0.9}}, 0.15, "none")'
                f'.to({fr_fn(p_start + 0.15):.4f}, {{y:{y1}, x:{((pi%3)-1)*90}, rotation:{rot}}}, {p_dur:.3f}, "none");'
            )

        inner = (
            f'{"".join(petals)}'
            f'<div id="{sid}_sheet" class="doc-sheet">'
            f'<div class="doc-toolbar"><div class="doc-dot"></div><div class="doc-dot"></div><div class="doc-dot"></div></div>'
            f'<div class="doc-text">{"".join(spans)}<span class="doc-cur"></span></div>'
            f'</div>'
        )
        js.append(
            f'track("#{sid}_sheet", {{rotateY:-6, rotateX:3, scale:0.95}})'
            f'.to({fr_fn(t0 + 0.1):.4f}, {{rotateY:3, rotateX:0, scale:1.01}}, {max(0.5, t1 - t0 - 0.2):.3f}, "sine.inOut");'
        )

    elif kind == "music_card":
        song = esc(sc.get("song", "Lagu Pilihan"))
        artist = esc(sc.get("artist", "Artis"))
        words = sc.get("text", "").split()
        w_html = []
        for wi, w in enumerate(words):
            wid = f"{sid}_w{wi}"
            wt = fr_fn(t0 + 0.15 + max(0.4, (t1 - t0) * 0.78) * (wi / max(1, len(words))))
            is_hl = w.strip(".,!?").lower() in {k.lower() for k in sc.get("highlights", [])}
            col = "#F43F5E" if is_hl else "#FFFFFF"
            w_html.append(f'<span id="{wid}" class="mc-w">{esc(w)}</span>')
            js.append(f'track("#{wid}", {{color:"#475569", y:8}}).to({wt:.4f}, {{color:"{col}", y:0}}, 0.22, "power2.out");')

        bars = []
        n_steps = max(4, int((t1 - t0) / 0.18))
        for bi in range(16):
            bid = f"{sid}_eq{bi}"
            bars.append(f'<div id="{bid}" class="mc-bar"></div>')
            eq_tr = f'track("#{bid}", {{scaleY:0.25}})'
            for k in range(n_steps):
                tk = fr_fn(t0 + k * 0.18)
                val = 0.28 + 0.70 * abs(math.sin((k * 1.1) + bi * 0.75))
                eq_tr += f'.to({tk:.4f}, {{scaleY:{val:.2f}}}, 0.17, "sine.inOut")'
            js.append(eq_tr + ";")

        js.append(f'track("#{sid}_prog", {{scaleX:0.12}}).to({fr_fn(t0):.4f}, {{scaleX:0.92}}, {max(0.5, t1 - t0):.3f}, "none");')
        inner = (
            f'<div class="mc-wrap" id="{sid}_card">'
            f'<div class="mc-player">'
            f'<div class="mc-art"><svg width="88" height="88" viewBox="0 0 88 88"><circle cx="44" cy="44" r="34" stroke="#38BDF8" stroke-width="5" fill="none"/><circle cx="44" cy="44" r="10" fill="#F472B6"/></svg></div>'
            f'<div class="mc-song">{song}</div><div class="mc-artname">{artist}</div>'
            f'<div class="mc-prog-bg"><div id="{sid}_prog" class="mc-prog-fill"></div></div>'
            f'<div class="mc-eq">{"".join(bars)}</div>'
            f'</div>'
            f'<div class="mc-lyric">{"".join(w_html)}</div>'
            f'</div>'
        )
        js.append(f'track("#{sid}_card", {{rotateY:8, rotateX:4}}).to({fr_fn(t0):.4f}, {{rotateY:-4, rotateX:1}}, {max(0.5, t1 - t0):.3f}, "sine.inOut");')

    elif kind == "calendar_grid":
        extra_cls = " cal-bg"
        month = esc(sc.get("month", "Desember"))
        tag = esc(sc.get("tag", "Hari ini"))
        ev_map = {int(e["day"]): e for e in sc.get("events", [])}
        dows = ["MIN", "SEN", "SEL", "RAB", "KAM", "JUM", "SAB"]
        cells = [f'<div class="cal-dow">{d}</div>' for d in dows]
        for day in range(1, 29):
            pill = ""
            if day in ev_map:
                e = ev_map[day]
                c_cls = f"cal-{e.get('color', 'blue')}"
                pill = f'<div class="cal-pill {c_cls}">{esc(e["label"])}</div>'
            cells.append(f'<div class="cal-cell"><div class="cal-num">{day}</div>{pill}</div>')
        cursor_svg = '<svg id="{cid}" class="cal-cursor" viewBox="0 0 24 24"><path d="M4 2 L20 12 L12 14 L9 22 Z" fill="#0F172A" stroke="#FFFFFF" stroke-width="1.5"/></svg>'.format(cid=f"{sid}_cur")
        inner = (
            f'<div id="{sid}_cal" class="cal-card">'
            f'<div class="cal-head"><div class="cal-month">{month}</div><div class="cal-tag">{tag}</div></div>'
            f'<div class="cal-days">{"".join(cells)}</div>'
            f'{cursor_svg}'
            f'</div>'
        )
        js.append(
            f'track("#{sid}_cur", {{x:160, y:240}})'
            f'.to({fr_fn(t0 + 0.25):.4f}, {{x:660, y:360}}, 0.85, "power2.inOut")'
            f'.to({fr_fn(t0 + 1.45):.4f}, {{x:410, y:520, scale:0.9}}, 0.75, "power2.inOut");'
        )
        js.append(
            f'track("#{sid}_cal", {{scale:0.92, y:30}})'
            f'.to({fr_fn(t0 + 0.1):.4f}, {{scale:1.05, y:-20}}, {max(0.5, t1 - t0 - 0.1):.3f}, "sine.inOut");'
        )

    elif kind == "widget_grid":
        main_txt = esc(sc.get("main_text", "Andai aku tahu"))
        sub_txt = esc(sc.get("sub_text", "Mode Fokus • Pesan"))
        focus_title = esc(sc.get("focus_title", "Fokus"))
        focus_sub = esc(sc.get("focus_sub", "Diam itu cukup"))
        sl_lbl = esc(sc.get("slider_label", "kurang"))
        v0 = float(sc.get("slider_from", 0.35))
        v1 = float(sc.get("slider_to", 0.88))
        inner = (
            f'<div id="{sid}_wg" class="wg-grid">'
            f'<div>'
            f'<div class="wg-tile" style="margin-bottom:24px">'
            f'<div class="wg-icons">'
            f'<div class="wg-ico" style="background:#0A84FF">✈</div>'
            f'<div class="wg-ico" style="background:#22C55E">☎</div>'
            f'<div class="wg-ico" style="background:#3B82F6">●</div>'
            f'</div>'
            f'<div class="wg-big">{main_txt}</div>'
            f'<div class="wg-sub">{sub_txt}</div>'
            f'</div>'
            f'<div class="wg-tile" style="display:flex;align-items:center;gap:22px">'
            f'<div class="wg-ico" style="background:#6366F1;width:68px;height:68px">🌙</div>'
            f'<div><div style="font-size:32px;font-weight:700">{focus_title}</div><div style="font-size:24px;color:#94A3B8">{focus_sub}</div></div>'
            f'</div>'
            f'</div>'
            f'<div class="wg-slider-wrap">'
            f'<div id="{sid}_fill" class="wg-slider-fill" style="height:100%"></div>'
            f'<div class="wg-slider-lbl"><div style="font-size:38px;font-weight:700">{sl_lbl}</div><div style="font-size:28px;margin-top:8px">{round(v1*100)}%</div></div>'
            f'</div>'
            f'</div>'
        )
        js.append(f'track("#{sid}_fill", {{scaleY:{v0:.2f}}}).to({fr_fn(t0 + 0.15):.4f}, {{scaleY:{v1:.2f}}}, {max(0.4, (t1 - t0) * 0.65):.3f}, "power3.out");')
        js.append(f'track("#{sid}_wg", {{rotateX:5, rotateY:-6, scale:0.95}}).to({fr_fn(t0):.4f}, {{rotateX:0, rotateY:3, scale:1.02}}, {max(0.5, t1 - t0):.3f}, "sine.inOut");')

    elif kind == "stickman_scene":
        extra_cls = " sm-bg"
        pose = sc.get("pose", "sitting")
        icon_kind = sc.get("icon", "")
        bg_txt = esc(sc.get("bg_text", ""))
        top_txt = esc(sc.get("eyebrow", ""))
        fg_txt = esc(sc.get("text", ""))

        rain_html = ""
        if sc.get("rain", True):
            drops = []
            for ri in range(18):
                rid = f"{sid}_rn{ri}"
                rx = 40 + ((ri * 61) % 980)
                ry0 = -80 - (ri % 5) * 160
                r_start = fr_fn(t0 + (ri * 0.08) % max(0.25, (t1 - t0) * 0.35))
                r_dur = max(0.55, (t1 - t0) * 0.65)
                drops.append(f'<div id="{rid}" class="raindrop" style="left:{rx}px;top:0"></div>')
                js.append(
                    f'track("#{rid}", {{y:{ry0}, autoAlpha:0}})'
                    f'.to({r_start:.4f}, {{autoAlpha:0.6}}, 0.1, "none")'
                    f'.to({fr_fn(r_start + 0.1):.4f}, {{y:1980, autoAlpha:0.15}}, {r_dur:.3f}, "none");'
                )
            rain_html = "".join(drops)

        icon_svg = _heart_icon_svg(sid, icon_kind)
        if icon_kind == "broken_heart":
            mid = fr_fn(t0 + min(0.7, (t1 - t0) * 0.32))
            js.append(f'track("#{sid}_hl", {{x:0, y:0, rotation:0}}).to({mid:.4f}, {{x:-18, y:-8, rotation:-9}}, 0.55, "power2.out");')
            js.append(f'track("#{sid}_hr", {{x:0, y:0, rotation:0}}).to({mid:.4f}, {{x:20, y:10, rotation:10}}, 0.55, "power2.out");')

        stick_svg = _stickman_svg(pose)
        js.append(f'track("#{sid}_fig", {{y:18, autoAlpha:0}}).to({fr_fn(t0 + 0.1):.4f}, {{y:0, autoAlpha:1}}, 0.45, "power3.out");')
        js.append(f'track("#{sid}_fg", {{y:22, autoAlpha:0}}).to({fr_fn(t0 + 0.25):.4f}, {{y:0, autoAlpha:1}}, 0.40, "power2.out");')
        inner = (
            f'{rain_html}'
            f'<div class="sm-ghost">{bg_txt}</div>'
            f'<div id="{sid}_fig" style="display:flex;flex-direction:column;align-items:center;gap:14px;z-index:5">'
            f'{icon_svg}{stick_svg}'
            f'</div>'
            f'<div class="sm-fg">{top_txt}</div>'
            f'<div id="{sid}_fg" class="sm-sub">{fg_txt}</div>'
        )

    elif kind == "notes_editor":
        folder = esc(sc.get("folder", "Catatan"))
        text = sc.get("text", "")
        words = text.split()
        w_spans = []
        wt0 = t0 + 0.16
        w_span = max(0.35, (t1 - t0) * 0.72)
        for wi, w in enumerate(words):
            wid = f"{sid}_nw{wi}"
            tw = fr_fn(wt0 + w_span * (wi / max(1, len(words))))
            w_spans.append(f'<span id="{wid}">{esc(w)} </span>')
            js.append(
                f'track("#{wid}", {{display:"none", autoAlpha:0, y:6}})'
                f'.set({tw:.4f}, {{display:"inline"}})'
                f'.to({tw:.4f}, {{autoAlpha:1, y:0}}, 0.12, "power2.out");'
            )
        inner = (
            f'<div class="nt-wrap">'
            f'<div class="nt-top"><span>‹ {folder}</span><span>•••</span></div>'
            f'<div class="nt-body">{"".join(w_spans)}<span class="nt-cur"></span></div>'
            f'</div>'
        )

    elif kind == "lockscreen":
        date_lbl = esc(sc.get("date_label", "Rabu, 31 Desember"))
        time_lbl = esc(sc.get("time_label", "23:59"))
        song = esc(sc.get("song", "Lagu Pilihan"))
        artist = esc(sc.get("artist", "Artis"))
        words = sc.get("text", "").split()
        w_spans = []
        for wi, w in enumerate(words):
            wid = f"{sid}_lw{wi}"
            tw = fr_fn(t0 + 0.18 + max(0.4, (t1 - t0) * 0.65) * (wi / max(1, len(words))))
            w_spans.append(f'<span id="{wid}">{esc(w)} </span>')
            js.append(f'track("#{wid}", {{color:"#334155"}}).to({tw:.4f}, {{color:"#60A5FA"}}, 0.25, "power2.out");')
        inner = (
            f'<div class="lk-wrap">'
            f'<div><div class="lk-date">{date_lbl}</div><div class="lk-time">{time_lbl}</div></div>'
            f'<div class="lk-lyric">{"".join(w_spans)}</div>'
            f'{_stickman_svg(sc.get("pose", "sitting"))}'
            f'<div class="lk-pill">'
            f'<div><div class="mc-song">{song}</div><div class="mc-artname" style="margin:4px 0 0">{artist}</div></div>'
            f'<svg width="44" height="44" viewBox="0 0 44 44"><circle cx="22" cy="22" r="21" fill="#F8FAFC"/><polygon points="18,14 31,22 18,30" fill="#0F172A"/></svg>'
            f'</div>'
            f'</div>'
        )

    elif kind == "atom_cosmos":
        extra_cls = " at-bg"
        bg_txt = esc(sc.get("bg_text", "HANYA ATOM KECIL"))
        top_txt = esc(sc.get("eyebrow", "SIAPAKAH AKU?"))
        main_txt = sc.get("text", "Hanya atom yang kecil, besar sombongnya")
        hl_small = sc.get("small_word", "kecil")
        hl_big = sc.get("big_word", "sombongnya")

        # Ambient cosmos stars
        stars = []
        for si in range(20):
            stid = f"{sid}_st{si}"
            sx, sy = 60 + ((si * 137) % 960), 120 + ((si * 211) % 1620)
            sz = 3 + (si % 4) * 2
            stars.append(f'<div id="{stid}" class="at-star" style="left:{sx}px;top:{sy}px;width:{sz}px;height:{sz}px"></div>')
            st_t = fr_fn(t0 + (si * 0.12) % max(0.3, (t1 - t0) * 0.5))
            js.append(
                f'track("#{stid}", {{autoAlpha:0.15, scale:0.8}})'
                f'.to({st_t:.4f}, {{autoAlpha:0.85, scale:1.35}}, {max(0.4, (t1 - st_t) * 0.5):.3f}, "sine.inOut")'
                f'.to({fr_fn((t1 + st_t) / 2):.4f}, {{autoAlpha:0.25, scale:0.9}}, {max(0.3, (t1 - st_t) * 0.45):.3f}, "sine.inOut");'
            )

        atom_svg = (
            f'<svg width="620" height="620" viewBox="0 0 620 620" overflow="visible">'
            f'<circle cx="310" cy="310" r="250" stroke="rgba(239,68,68,0.28)" stroke-width="3" stroke-dasharray="10 12" fill="none"/>'
            f'<g id="{sid}_o1">'
            f'<ellipse cx="310" cy="310" rx="235" ry="92" transform="rotate(-24 310 310)" stroke="#38BDF8" stroke-width="4" opacity="0.72" fill="none"/>'
            f'<circle cx="515" cy="218" r="11" fill="#38BDF8"/></g>'
            f'<g id="{sid}_o2">'
            f'<ellipse cx="310" cy="310" rx="235" ry="92" transform="rotate(36 310 310)" stroke="#34D399" stroke-width="4" opacity="0.72" fill="none"/>'
            f'<circle cx="122" cy="442" r="10" fill="#34D399"/></g>'
            f'<g id="{sid}_o3">'
            f'<ellipse cx="310" cy="310" rx="210" ry="82" transform="rotate(88 310 310)" stroke="#F59E0B" stroke-width="3.5" opacity="0.6" fill="none"/>'
            f'<circle cx="310" cy="100" r="9" fill="#FDE68A"/></g>'
            f'<circle id="{sid}_core" cx="310" cy="310" r="14" fill="#F8FAFC"/>'
            f'<text x="310" y="346" text-anchor="middle" fill="#94A3B8" font-family="JetBrains Mono" font-size="18">0.000001 mm</text>'
            f'</svg>'
        )
        dur_sc = max(0.8, t1 - t0)
        js.append(f'track("#{sid}_o1", {{rotation:0, svgOrigin:"310 310"}}).to({fr_fn(t0):.4f}, {{rotation:220}}, {dur_sc:.3f}, "none");')
        js.append(f'track("#{sid}_o2", {{rotation:0, svgOrigin:"310 310"}}).to({fr_fn(t0):.4f}, {{rotation:-190}}, {dur_sc:.3f}, "none");')
        js.append(f'track("#{sid}_o3", {{rotation:0, svgOrigin:"310 310"}}).to({fr_fn(t0):.4f}, {{rotation:160}}, {dur_sc:.3f}, "none");')
        js.append(f'track("#{sid}_core", {{scale:0.85, svgOrigin:"310 310"}}).to({fr_fn(t0 + dur_sc*0.4):.4f}, {{scale:1.35}}, {dur_sc*0.5:.3f}, "sine.inOut");')

        # Render highlighted caption word by word
        w_spans = []
        words = main_txt.split()
        for wi, w in enumerate(words):
            wid = f"{sid}_aw{wi}"
            tw = fr_fn(t0 + 0.15 + max(0.5, dur_sc * 0.72) * (wi / max(1, len(words))))
            wl = w.strip(",.!?").lower()
            col = "#34D399" if hl_small.lower() in wl else ("#F87171" if hl_big.lower() in wl else "#F8FAFC")
            w_spans.append(f'<span id="{wid}" style="display:inline-block;margin-right:12px">{esc(w)}</span>')
            js.append(f'track("#{wid}", {{autoAlpha:0, y:12, color:"#475569"}}).to({tw:.4f}, {{autoAlpha:1, y:0, color:"{col}"}}, 0.24, "power3.out");')

        inner = (
            f'{"".join(stars)}'
            f'<div class="sm-ghost">{bg_txt}</div>'
            f'<div class="at-core">{atom_svg}</div>'
            f'<div class="sm-fg">{top_txt}</div>'
            f'<div class="at-cap">{"".join(w_spans)}</div>'
        )

    elif kind == "crowded_lonely":
        extra_cls = " cl-bg"
        bg_txt = esc(sc.get("bg_text", "RAMAI NAN SUNYI"))
        top_txt = esc(sc.get("eyebrow", "TENTANG ARTI DUNIA"))
        fg_txt = esc(sc.get("text", "yang ramai nan sunyi"))
        pings = sc.get("pings", ["notif", "chat", "bising", "keramaian", "tawa", "lalu-lalang", "pesan", "sorak"])

        noise_html = []
        coords = [(95, 290), (740, 320), (80, 560), (780, 610), (110, 1280), (730, 1340), (140, 1520), (700, 1540)]
        dur_sc = max(0.8, t1 - t0)
        for pi, lbl in enumerate(pings[:8]):
            pid = f"{sid}_pg{pi}"
            px, py = coords[pi]
            dx = -50 if px < 500 else 50
            noise_html.append(f'<div id="{pid}" class="cl-ping" style="left:{px}px;top:{py}px">{esc(lbl)}</div>')
            pt = fr_fn(t0 + 0.12 + (pi * 0.14))
            js.append(
                f'track("#{pid}", {{autoAlpha:0, x:{-dx}, scale:0.85}})'
                f'.to({pt:.4f}, {{autoAlpha:0.78, x:0, scale:1}}, 0.45, "power2.out")'
                f'.to({fr_fn(min(t1 - 0.15, pt + 0.8)):.4f}, {{x:{dx}, autoAlpha:0.32}}, {max(0.4, dur_sc * 0.55):.3f}, "sine.inOut");'
            )

        # Calm spotlight ring + lonely stickman in center
        center_svg = (
            f'<svg width="420" height="420" viewBox="0 0 420 420">'
            f'<circle cx="210" cy="210" r="180" fill="rgba(15,23,42,0.88)" stroke="rgba(56,189,248,0.35)" stroke-width="3"/>'
            f'<circle id="{sid}_ring" cx="210" cy="210" r="140" fill="none" stroke="rgba(148,163,184,0.22)" stroke-width="2" stroke-dasharray="6 8"/>'
            f'</svg>'
        )
        js.append(f'track("#{sid}_ring", {{rotation:0, svgOrigin:"210 210"}}).to({fr_fn(t0):.4f}, {{rotation:90}}, {dur_sc:.3f}, "none");')
        js.append(f'track("#{sid}_fg", {{autoAlpha:0, y:18}}).to({fr_fn(t0 + 0.35):.4f}, {{autoAlpha:1, y:0}}, 0.42, "power3.out");')
        inner = (
            f'{"".join(noise_html)}'
            f'<div class="sm-ghost">{bg_txt}</div>'
            f'<div style="position:relative;display:flex;align-items:center;justify-content:center;z-index:6">'
            f'{center_svg}'
            f'<div style="position:absolute">{_stickman_svg("sitting")}</div>'
            f'</div>'
            f'<div class="sm-fg">{top_txt}</div>'
            f'<div id="{sid}_fg" class="sm-sub">{fg_txt}</div>'
        )

    elif kind == "light_path":
        extra_cls = " lp-bg"
        bg_txt = esc(sc.get("bg_text", "MENUJU CAHAYA"))
        top_txt = esc(sc.get("eyebrow", "BANTU AKU BERJALAN"))
        fg_txt = esc(sc.get("text", "menuju cahaya"))
        sub_txt = esc(sc.get("sub_text", ""))
        dur_sc = max(0.8, t1 - t0)

        motes = []
        for mi in range(18):
            mid = f"{sid}_mt{mi}"
            mx = 240 + ((mi * 67) % 600)
            my0 = 1380 - (mi % 4) * 140
            my1 = 220 - (mi % 3) * 80
            msz = 5 + (mi % 4) * 3
            motes.append(f'<div id="{mid}" class="lp-mote" style="left:{mx}px;top:0;width:{msz}px;height:{msz}px"></div>')
            mt = fr_fn(t0 + (mi * 0.09) % max(0.3, dur_sc * 0.35))
            js.append(
                f'track("#{mid}", {{y:{my0}, autoAlpha:0, scale:0.7}})'
                f'.to({mt:.4f}, {{autoAlpha:0.85, scale:1.15}}, 0.25, "power2.out")'
                f'.to({fr_fn(mt + 0.2):.4f}, {{y:{my1}, autoAlpha:0.1}}, {max(0.7, dur_sc * 0.72):.3f}, "none");'
            )

        # Walking stickman figure stepping forward smoothly toward light
        walk_svg = (
            f'<svg id="{sid}_walker" width="280" height="310" viewBox="0 0 280 310" overflow="visible">'
            f'<circle cx="140" cy="64" r="30" stroke="#F8FAFC" stroke-width="9" fill="none"/>'
            f'<line x1="140" y1="94" x2="144" y2="186" stroke="#F8FAFC" stroke-width="9" stroke-linecap="round"/>'
            f'<line id="{sid}_arm1" x1="142" y1="122" x2="104" y2="168" stroke="#F8FAFC" stroke-width="8" stroke-linecap="round"/>'
            f'<line id="{sid}_arm2" x1="142" y1="122" x2="184" y2="156" stroke="#FDE68A" stroke-width="8" stroke-linecap="round"/>'
            f'<line id="{sid}_leg1" x1="144" y1="186" x2="112" y2="274" stroke="#F8FAFC" stroke-width="9" stroke-linecap="round"/>'
            f'<line id="{sid}_leg2" x1="144" y1="186" x2="178" y2="270" stroke="#FDE68A" stroke-width="9" stroke-linecap="round"/>'
            f'</svg>'
        )
        n_steps = max(3, int(dur_sc / 0.55))
        wtr = f'track("#{sid}_walker", {{y:20, scale:1.05}})'
        l1tr = f'track("#{sid}_leg1", {{rotation:0, svgOrigin:"144 186"}})'
        l2tr = f'track("#{sid}_leg2", {{rotation:0, svgOrigin:"144 186"}})'
        a1tr = f'track("#{sid}_arm1", {{rotation:0, svgOrigin:"142 122"}})'
        a2tr = f'track("#{sid}_arm2", {{rotation:0, svgOrigin:"142 122"}})'
        for sk in range(n_steps):
            tk = fr_fn(t0 + sk * 0.55)
            ang = 12 if sk % 2 == 0 else -12
            wtr += f'.to({tk:.4f}, {{y:{16 - sk * 4}, scale:{max(0.76, 1.04 - sk * 0.025):.3f}}}, 0.52, "sine.inOut")'
            l1tr += f'.to({tk:.4f}, {{rotation:{ang}}}, 0.50, "sine.inOut")'
            l2tr += f'.to({tk:.4f}, {{rotation:{-ang}}}, 0.50, "sine.inOut")'
            a1tr += f'.to({tk:.4f}, {{rotation:{-ang*0.8:.1f}}}, 0.50, "sine.inOut")'
            a2tr += f'.to({tk:.4f}, {{rotation:{ang*0.8:.1f}}}, 0.50, "sine.inOut")'
        js.extend([wtr + ";", l1tr + ";", l2tr + ";", a1tr + ";", a2tr + ";"])
        js.append(f'track("#{sid}_fg", {{autoAlpha:0, y:18}}).to({fr_fn(t0 + 0.25):.4f}, {{autoAlpha:1, y:0}}, 0.45, "power3.out");')
        if sub_txt:
            js.append(f'track("#{sid}_sub2", {{autoAlpha:0, y:14}}).to({fr_fn(t0 + dur_sc * 0.48):.4f}, {{autoAlpha:1, y:0}}, 0.45, "power2.out");')

        sub_block = f'<div id="{sid}_sub2" style="margin-top:16px;font-family:Playfair Display,serif;font-size:48px;color:#FDE68A;text-align:center">{sub_txt}</div>' if sub_txt else ""
        inner = (
            f'<div class="lp-beam"></div>'
            f'{"".join(motes)}'
            f'<div class="sm-ghost" style="top:24%;color:rgba(253,224,71,0.08)">{bg_txt}</div>'
            f'<div style="display:flex;flex-direction:column;align-items:center;z-index:6;margin-top:80px">'
            f'{walk_svg}<div class="lp-floor"></div>'
            f'</div>'
            f'<div class="sm-fg" style="color:#FDE68A;margin-top:40px">{top_txt}</div>'
            f'<div id="{sid}_fg" class="sm-sub">{fg_txt}</div>'
            f'{sub_block}'
        )

    html = f'<div id="{sid}" class="sc-card{extra_cls}">{inner}</div>{slash_html}'
    return html, js
