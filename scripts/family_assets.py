#!/usr/bin/env python3
"""Reference implementation of the unified family mark system (Stowly-style).

Copy this into the family workspace and adapt the PRODUCTS table — the spec it
implements is documented in references/family-kit.md ("The unified mark system").
Paths in PRODUCTS and SITE_PRODUCTS are per-family configuration, not skill defaults.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
SITE_PRODUCTS = Path(
    "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/levidevstudio/public/products"
)

TILE = '<rect x="24" y="24" width="464" height="464" rx="104" fill="#14110d" stroke="#2f2a21" stroke-width="6"/>'
TILE_L = '<rect x="24" y="24" width="464" height="464" rx="104" fill="#fbf4e6" stroke="#c9bfa6" stroke-width="6"/>'
BG = {"dark": "#14110d", "light": "#f0e7d6"}
FG = {"dark": "#e9e1ce", "light": "#1a1610"}
MUTED = {"dark": "#B2A994", "light": "#7a6d57"}
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important;stroke-dashoffset:0!important;opacity:1!important;transform:none!important}}"

# dark surfaces -> light card paper, paper details -> ink; "#14110d" last so the
# light result is not re-swapped
LIGHT_SWAP = {
    "#E9E1CE": "#1a1610",
    "#F3EEE4": "#1a1610",
    "#f0e6d2": "#1a1610",
    "#F0E6D2": "#1a1610",
    "#F8FAFC": "#1a1610",
    "#1d1a14": "#fbf4e6",
    "#1c1813": "#fbf4e6",
    "#171512": "#fbf4e6",
    "#1a1712": "#fbf4e6",
    "#221e17": "#f0e6d2",
    "#2a1a0e": "#f2e0c8",
    "#2a1712": "#f7e6de",
    "#1d2412": "#edf2dc",
    "#3d372c": "#b3a488",
    "#2f2a21": "#b3a488",
    "#2e2a22": "#b3a488",
    "#6f6555": "#8a7d67",
    "#a99b83": "#7a6d57",
    "#14110d": "#E9E1CE",
}


def lightmark(mark: str, product_map: dict[str, str]) -> str:
    for a, b in product_map.items():
        mark = mark.replace(a, b)
    for a, b in LIGHT_SWAP.items():
        mark = mark.replace(a, b)
    return mark

# draw-on + pop rhythm: accent draws in first ~45%, holds 64-88%, resets
DRAW = "0%{stroke-dashoffset:var(--l)}40%{stroke-dashoffset:0}88%{stroke-dashoffset:0}100%{stroke-dashoffset:0}"
POP = "0%,32%{transform:scale(0);opacity:0}48%{transform:scale(1.12);opacity:1}56%{transform:scale(1)}88%{transform:scale(1);opacity:1}100%{transform:scale(1);opacity:0}"


def icon(label: str, mark: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
        f'role="img" aria-label="{label}">\n  {TILE}\n{mark}\n</svg>\n'
    )


def icon_animated(label: str, mark: str, css: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
        f'role="img" aria-label="{label}">\n'
        f"  <defs><style>{css}{REDUCED}</style></defs>\n  {TILE}\n{mark}\n</svg>\n"
    )


def _banner(label: str, word: str, tag: str, tile_mark: str, variant: str, css: str = "") -> str:
    size = 56 if len(word) <= 14 else 40
    style = f"  <defs><style>{css}{REDUCED}</style></defs>\n" if css else ""
    tile = TILE if variant == "dark" else TILE_L
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 904 256" width="904" height="256" '
        f'role="img" aria-label="{label}">\n{style}'
        f'  <rect width="904" height="256" fill="{BG[variant]}"/>\n'
        f'  <g transform="translate(40 40) scale(0.34375)">{tile}\n{tile_mark}</g>\n'
        f'  <text class="word" x="268" y="140" font-family="system-ui,sans-serif" font-size="{size}" '
        f'font-weight="650" fill="{FG[variant]}" letter-spacing="0.5">{word}</text>\n'
        f'  <text class="tag" x="268" y="178" font-family="system-ui,sans-serif" font-size="19" '
        f'fill="{MUTED[variant]}">{tag}</text>\n</svg>\n'
    )


WORD_CSS = (
    ".word{opacity:0;transform:translateX(-14px);animation:w 6s ease-in-out infinite}"
    "@keyframes w{0%,12%{opacity:0;transform:translateX(-14px)}24%,88%{opacity:1;transform:none}"
    "100%{opacity:0;transform:none}}"
    ".tag{opacity:0;animation:t 6s ease-in-out infinite}"
    "@keyframes t{0%,30%{opacity:0}42%,88%{opacity:1}100%{opacity:0}}"
)


def logo(label: str, word: str, tag: str, mark: str) -> str:
    return _banner(label, word, tag, mark, "dark")


def logo_animated(label: str, word: str, tag: str, mark: str, css6s: str) -> str:
    return _banner(label, word, tag, mark, "dark", css6s + WORD_CSS)


# --- canonical lockup matrix (levidev-gbp shapes) ---------------------------


def _page(w: int, h: int, label: str, body: str, css: str = "") -> str:
    style = f"  <defs><style>{css}{REDUCED}</style></defs>\n" if css else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{label}">\n{style}{body}\n</svg>\n'
    )


def icon_only(p: dict[str, object], variant: str, animated: bool) -> str:
    mark = p["mark"] if variant == "dark" else lightmark(str(p["mark"]), p["light"])  # type: ignore[arg-type]
    tile = TILE if variant == "dark" else TILE_L
    css = (ICON_CSS[p["id"]] if animated else "")  # type: ignore[index]
    body = f'  <rect width="512" height="512" fill="{BG[variant]}"/>\n  {tile}\n{mark}'
    return _page(512, 512, str(p["label"]), body, css)


def full_icon(p: dict[str, object], variant: str, animated: bool) -> str:
    mark = p["mark"] if variant == "dark" else lightmark(str(p["mark"]), p["light"])  # type: ignore[arg-type]
    css = ""
    if animated:
        css = to6s(ICON_CSS[p["id"]]) + WORD_CSS  # type: ignore[index]
    body = (
        f'  <rect width="512" height="512" fill="{BG[variant]}"/>\n'
        f'  <g transform="translate(96 40) scale(0.625)">{(TILE if variant == "dark" else TILE_L)}\n{mark}</g>\n'
        f'  <text class="word" x="256" y="428" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="44" font-weight="650" fill="{FG[variant]}" letter-spacing="0.5">{p["word"]}</text>\n'
        f'  <text class="tag" x="256" y="462" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="17" fill="{MUTED[variant]}">{p["tag"]}</text>'
    )
    return _page(512, 512, str(p["label"]) + " full", body, css)


def wordmark(p: dict[str, object], variant: str, animated: bool) -> str:
    mark = p["mark"] if variant == "dark" else lightmark(str(p["mark"]), p["light"])  # type: ignore[arg-type]
    accent = p["accent"] if variant == "dark" else p["light"].get(p["accent"], p["accent"])  # type: ignore[union-attr,call-arg]
    css = to6s(ICON_CSS[p["id"]]) + WORD_CSS if animated else ""  # type: ignore[index]
    body = (
        f'  <rect width="520" height="240" fill="{BG[variant]}"/>\n'
        f'  <g transform="translate(36 52) scale(0.265)">{mark}</g>\n'
        f'  <text class="word" x="168" y="112" font-family="system-ui,sans-serif" font-size="40" '
        f'font-weight="650" fill="{FG[variant]}">{p["word"]}</text>\n'
        f'  <text class="tag" x="168" y="150" font-family="system-ui,sans-serif" font-size="15" '
        f'fill="{MUTED[variant]}">{p["tag"]}</text>\n'
        f'  <rect class="rule" x="168" y="170" width="110" height="5" rx="2.5" fill="{accent}"/>'
    )
    return _page(520, 240, str(p["label"]) + " wordmark", body, css)


def wordmark_text(p: dict[str, object], variant: str, animated: bool) -> str:
    accent = p["accent"] if variant == "dark" else p["light"].get(p["accent"], p["accent"])  # type: ignore[union-attr,call-arg]
    css = RULE_CSS + WORD_CSS if animated else ""
    body = (
        f'  <rect width="512" height="512" fill="{BG[variant]}"/>\n'
        f'  <rect class="rule" x="181" y="118" width="150" height="8" rx="4" fill="{accent}"/>\n'
        f'  <text class="word" x="256" y="284" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="52" font-weight="650" fill="{FG[variant]}">{p["word"]}</text>\n'
        f'  <text class="tag" x="256" y="328" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="18" fill="{MUTED[variant]}">{p["tag"]}</text>'
    )
    return _page(512, 512, str(p["label"]) + " wordmark text", body, css)


def wordmark_text_wide(p: dict[str, object], variant: str, animated: bool) -> str:
    accent = p["accent"] if variant == "dark" else p["light"].get(p["accent"], p["accent"])  # type: ignore[union-attr,call-arg]
    css = RULE_CSS + WORD_CSS if animated else ""
    body = (
        f'  <rect width="520" height="240" fill="{BG[variant]}"/>\n'
        f'  <rect class="rule" x="60" y="52" width="400" height="8" rx="4" fill="{accent}"/>\n'
        f'  <text class="word" x="260" y="140" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="44" font-weight="650" fill="{FG[variant]}">{p["word"]}</text>\n'
        f'  <text class="tag" x="260" y="178" text-anchor="middle" font-family="system-ui,sans-serif" '
        f'font-size="17" fill="{MUTED[variant]}">{p["tag"]}</text>'
    )
    return _page(520, 240, str(p["label"]) + " wordmark wide", body, css)


def banner(p: dict[str, object], variant: str, animated: bool) -> str:
    mark = p["mark"] if variant == "dark" else lightmark(str(p["mark"]), p["light"])  # type: ignore[arg-type]
    css = ""
    if animated:
        css = to6s(ICON_CSS[p["id"]]) + WORD_CSS  # type: ignore[index]
    return _banner(str(p["label"]) + " banner", str(p["word"]), str(p["tag"]), mark, variant, css)


RULE_CSS = (
    ".rule{transform:scaleX(0);transform-origin:left;animation:r 6s ease-in-out infinite}"
    "@keyframes r{0%{transform:scaleX(0)}18%,88%{transform:scaleX(1)}100%{transform:scaleX(1)}}"
)

LOCKUP_EMITTERS = [
    ("icon-only", icon_only),
    ("full-icon", full_icon),
    ("wordmark", wordmark),
    ("wordmark-text", wordmark_text),
    ("wordmark-text-wide", wordmark_text_wide),
    ("banner", banner),
]


# --- unified mode: one icon system -----------------------------------------
# Same primitives (bar, arc, circle, bracket, check), same 40-48px strokes,
# same gbp palette. Character lives in the glyph arrangement only.

UNIFIED_CSS = (
    ".draw{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
    ".draw.d2{animation-delay:.25s}.draw.d3{animation-delay:.5s}.draw.d4{animation-delay:.75s}"
    ".pop{transform-box:fill-box;transform-origin:center;animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite}"
    ".pop.d2{animation-delay:.25s}.pop.d3{animation-delay:.5s}.pop.d4{animation-delay:.75s}"
    "@keyframes draw{0%{stroke-dashoffset:var(--l);opacity:1}40%{stroke-dashoffset:0}88%{stroke-dashoffset:0;opacity:1}96%{stroke-dashoffset:0;opacity:0}100%{stroke-dashoffset:var(--l);opacity:0}}"
    "@keyframes pop{" + POP + "}"
)

UNIFIED_LIGHT = {"#e9e1ce": "#1a1610", "#E9E1CE": "#1a1610", "#B2A994": "#8a7d67", "#f27b5c": "#d15a3e", "#26313d": "#ddd3bf", "#f3eee4": "#2b241c"}

# native accent per product (original coloring); light = darker step for light bg
UNIFIED_ACCENT = {
    "levistack": ("#66589a", "#524a80"),
    "applydiff": ("#B57A1F", "#96651a"),
    "mdz": ("#4A7FD4", "#3862b8"),
    "sorot": ("#4fae9d", "#3b8f80"),
    "logo-kit-svg": ("#4d9a8f", "#3d8178"),
    "polyglot-copywriter": ("#0d9488", "#0b7a70"),
    "seatpack": ("#ea4335", "#c23325"),
    "seatsweep": ("#5A8FD8", "#4070bc"),
    "evidence-first-app-builder": ("#ed9864", "#c96f3a"),
    "tabshelf": ("#1b9a82", "#14776a"),
}

# Stowly-style unified mark: folded-corner squircle in product base color,
# shared coral flap, white pictogram. One concept, glyph carries character.
_STOWLY = 'translate(106 106) scale(0.586)'
_FOLD = '<path class="pop d2" d="M384 0L512 128H384Z" fill="#f27b5c"/>'


def _mix(hex1: str, hex2: str, amt: float) -> str:
    a, b = hex1.lstrip("#"), hex2.lstrip("#")
    chans = (
        round(int(a[i : i + 2], 16) * (1 - amt) + int(b[i : i + 2], 16) * amt)
        for i in (0, 2, 4)
    )
    return "#" + "".join(f"{c:02x}" for c in chans)


def _grad_stops(base: str) -> tuple[str, str]:
    return _mix(base, "#ffffff", 0.16), _mix(base, "#000000", 0.20)


def _stowly_mark(base: str, glyph: str) -> str:
    hi, lo = _grad_stops(base)
    gid = f"sqg{base.lstrip('#')}"
    return (
        f'  <g transform="{_STOWLY}">\n'
        f'    <defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{hi}"/><stop offset="1" stop-color="{lo}"/>'
        f"</linearGradient></defs>\n"
        f'    <path class="pop" d="M150 0H384L512 128V362A150 150 0 0 1 362 512H150A150 150 0 0 1 0 362V150A150 150 0 0 1 150 0Z" fill="url(#{gid})"/>\n'
        f"    {_FOLD}\n"
        f'    <g transform="translate(256 272) scale(1.12) translate(-256 -272)">\n{glyph}\n    </g>\n  </g>'
    )


UNIFIED_MARKS = {
    "levistack": _stowly_mark(
        "#66589a",
        """    <g>
      <path class="pop d3" d="M196 224 L201 336 Q203 352 219 352 H283 Q299 352 301 336 L306 224 Z" fill="#ffffff"/>
      <path class="draw d3" d="M306 240 C 346 240, 346 296, 308 296" fill="none" stroke="#ffffff" stroke-width="18" stroke-linecap="round" style="--l:95"/>
      <path class="draw d4" d="M228 200 C 224 188, 234 182, 230 170" fill="none" stroke="#ffffff" stroke-width="14" stroke-linecap="round" style="--l:40"/>
      <path class="draw d4" d="M264 204 C 261 194, 269 189, 266 178" fill="none" stroke="#ffffff" stroke-width="14" stroke-linecap="round" style="--l:32"/>
    </g>""",
    ),
    "applydiff": _stowly_mark(
        "#B57A1F",
        """    <g>
      <path class="draw d3" d="M196 190 V370" stroke="#ffffff" stroke-width="30" stroke-linecap="round" style="--l:185"/>
      <path class="draw d3" d="M196 250 C 196 310, 236 346, 300 346" fill="none" stroke="#ffffff" stroke-width="30" stroke-linecap="round" style="--l:155"/>
      <circle class="pop d4" cx="196" cy="190" r="24" fill="#ffffff"/>
      <circle class="pop d4" cx="196" cy="370" r="24" fill="#ffffff"/>
      <circle class="pop d4" cx="300" cy="346" r="24" fill="#ffffff"/>
    </g>""",
    ),
    "mdz": _stowly_mark(
        "#4A7FD4",
        """    <g fill="none" stroke="#ffffff" stroke-width="34" stroke-linecap="round">
      <path class="draw d3" d="M235 196 V372" style="--l:180"/>
      <path class="draw d3" d="M303 196 V372" style="--l:180"/>
      <path class="draw d4" d="M168 253 H338" style="--l:175"/>
      <path class="draw d4" d="M168 315 H338" style="--l:175"/>
    </g>""",
    ),
    "sorot": _stowly_mark(
        "#4fae9d",
        """    <g>
      <circle class="draw d3" cx="250" cy="280" r="112" fill="none" stroke="#ffffff" stroke-width="44" style="--l:705"/>
      <g class="pop d4" stroke="#4fae9d" stroke-width="30">
        <path d="M250 132 V176"/>
        <path d="M250 384 V428"/>
        <path d="M102 280 H146"/>
        <path d="M354 280 H398"/>
      </g>
      <circle class="pop d4" cx="250" cy="280" r="34" fill="#ffffff"/>
    </g>""",
    ),
    "logo-kit-svg": _stowly_mark(
        "#4d9a8f",
        """    <g>
      <circle class="draw d3" cx="250" cy="280" r="104" fill="none" stroke="#ffffff" stroke-width="34" style="--l:655"/>
      <circle class="pop d4" cx="250" cy="280" r="34" fill="#ffffff"/>
      <circle class="pop d4" cx="250" cy="176" r="26" fill="#ffffff"/>
    </g>""",
    ),
    "polyglot-copywriter": _stowly_mark(
        "#0d9488",
        """    <g fill="#ffffff">
      <rect class="pop d3" x="150" y="216" width="168" height="120" rx="36"/>
      <path class="pop d4" d="M200 330 L190 376 L246 334 Z"/>
    </g>""",
    ),
    "seatpack": _stowly_mark(
        "#ea4335",
        """    <g>
      <path class="draw d3" d="M214 236 C 214 170, 298 170, 298 236" fill="none" stroke="#ffffff" stroke-width="26" stroke-linecap="round" style="--l:135"/>
      <path class="pop d4" d="M186 226 H326 L340 362 Q343 392 313 392 H199 Q169 392 172 362 Z" fill="#ffffff"/>
      <circle class="pop d4" cx="214" cy="244" r="13" fill="#ea4335"/>
      <circle class="pop d4" cx="298" cy="244" r="13" fill="#ea4335"/>
    </g>""",
    ),
    "seatsweep": _stowly_mark(
        "#5A8FD8",
        """    <g>
      <path class="pop d3" d="M160 300 C 128 300, 118 268, 144 254 C 140 222, 182 210, 204 228 C 220 198, 272 196, 288 228 C 318 220, 344 242, 332 268 C 350 280, 340 306, 316 306 L160 306 Z" fill="#ffffff"/>
      <circle class="pop d4" cx="256" cy="258" r="18" fill="#5A8FD8"/>
      <path class="draw d4" d="M256 276 V300 H292" fill="none" stroke="#5A8FD8" stroke-width="18" stroke-linecap="round" stroke-linejoin="round" style="--l:65"/>
    </g>""",
    ),
    "evidence-first-app-builder": _stowly_mark(
        "#26313d",
        """    <g fill="none" stroke-width="40" stroke-linejoin="miter">
      <path class="draw d3" d="M160 370 V200 H310 V242" stroke="#f3eee4" style="--l:370"/>
      <path class="draw d4" d="M166 272 L232 338 L330 224" stroke="#ed9864" stroke-linecap="round" style="--l:250"/>
    </g>""",
    ),
    "tabshelf": _stowly_mark(
        "#1b9a82",
        """    <path class="pop d3" d="M130 150A20 20 0 0 1 150 130H270A20 20 0 0 1 290 150V400L210 340L130 400Z" fill="#ffffff"/>""",
    ),
}

UNIFIED_LIGHT_INVERT = {
    "levistack": {"#66589a": "#e3def3", "#ffffff": "#66589a"},
    "applydiff": {"#B57A1F": "#f6e3c2", "#ffffff": "#c98a1e"},
    "mdz": {"#4A7FD4": "#d9e5f8", "#ffffff": "#4A7FD4"},
    "sorot": {"#4fae9d": "#d3eae4", "#ffffff": "#3f9c8a"},
    "logo-kit-svg": {"#4d9a8f": "#d4e7e1", "#ffffff": "#3f8f82"},
    "polyglot-copywriter": {"#0d9488": "#d1ece7", "#ffffff": "#0d9488"},
    "seatpack": {"#ea4335": "#fad6d0", "#ffffff": "#ea4335"},
    "seatsweep": {"#5A8FD8": "#dae5f8", "#ffffff": "#4a80cc"},
    "tabshelf": {"#1b9a82": "#cbe9dd", "#ffffff": "#1b9a82"},
}


def apply_unified() -> None:
    for p in PRODUCTS:
        accent, accent_l = UNIFIED_ACCENT[p["id"]]
        p["mark"] = UNIFIED_MARKS[p["id"]].replace("#98585C", accent)
        p["accent"] = accent
        p["light"] = {
            **UNIFIED_LIGHT,
            accent: accent_l,
            "#1b9a82": "#14776a",  # tabshelf teal step
            **UNIFIED_LIGHT_INVERT.get(p["id"], {}),
        }
        grad = re.search(r'sqg([0-9A-Fa-f]{6})', UNIFIED_MARKS[p["id"]])
        if grad:
            base = "#" + grad.group(1)
            hi, lo = _grad_stops(base)
            hi_l, lo_l = _grad_stops(p["light"].get(base, base))
            p["light"][hi] = hi_l
            p["light"][lo] = lo_l
    for k in ICON_CSS:
        ICON_CSS[k] = UNIFIED_CSS


LEVISTACK_MARK = """  <g>
    <path class="steam" d="M196 172 C 190 156, 206 148, 199 132 C 193 118, 205 110, 200 96"
          fill="none" stroke="#E9E1CE" stroke-width="9" stroke-linecap="round" opacity=".55" style="--l:120"/>
    <path class="steam" d="M246 178 C 241 165, 253 158, 248 144"
          fill="none" stroke="#E9E1CE" stroke-width="9" stroke-linecap="round" opacity=".4" style="--l:60"/>
    <path class="mug" d="M290 230 C 350 230, 350 296, 292 296" fill="none" stroke="#A5AEE0" stroke-width="16" stroke-linecap="round"/>
    <clipPath id="mugclip"><path d="M150 200 L156 336 Q158 356 178 356 H262 Q282 356 284 336 L290 200 Z"/></clipPath>
    <g clip-path="url(#mugclip)">
      <rect x="142" y="196" width="156" height="60" fill="#E8C68A"/>
      <rect x="142" y="256" width="156" height="56" fill="#8FD0C8"/>
      <rect x="142" y="312" width="156" height="52" fill="#B8B0E0"/>
    </g>
    <path class="mug" d="M150 200 L156 336 Q158 356 178 356 H262 Q282 356 284 336 L290 200" fill="none" stroke="#B2A994" stroke-width="10" stroke-linejoin="round"/>
    <ellipse class="mug" cx="220" cy="200" rx="72" ry="15" fill="#14110d" stroke="#B2A994" stroke-width="10"/>
  </g>"""

APPLYDIFF_MARK = """  <path d="M 184 84 H 356 L 424 152 V 402 A 26 26 0 0 1 398 428 H 184 A 26 26 0 0 1 158 402 V 110 A 26 26 0 0 1 184 84 Z"
        fill="#1a1712" stroke="#3d372c" stroke-width="5" stroke-linejoin="round" />
  <path d="M 356 84 V 130 A 22 22 0 0 0 378 152 H 424 Z" fill="#221e17" stroke="#3d372c" stroke-width="5" stroke-linejoin="round" />
  <circle cx="198" cy="126" r="7" fill="#ffb454" />
  <rect x="214" y="118" width="116" height="16" rx="8" fill="#f0e6d2" />
  <rect x="190" y="146" width="92" height="10" rx="5" fill="#a99b83" opacity="0.75" />
  <line x1="186" y1="174" x2="394" y2="174" stroke="#2f2a21" stroke-width="3.5" stroke-linecap="round" />
  <g>
    <rect x="184" y="192" width="214" height="52" rx="12" fill="#2a1712" stroke="#e5644e" stroke-opacity="0.5" stroke-width="2.5" />
    <rect x="184" y="201" width="6" height="34" rx="3" fill="#e5644e" />
    <rect x="202" y="215.5" width="16" height="5" rx="2.5" fill="#e5644e" />
    <rect x="230" y="212" width="104" height="12" rx="6" fill="#e5644e" opacity="0.45" />
    <rect x="342" y="212" width="38" height="12" rx="6" fill="#e5644e" opacity="0.3" />
    <line x1="227" y1="218" x2="383" y2="218" stroke="#e5644e" stroke-width="2.5" stroke-linecap="round" opacity="0.85" />
  </g>
  <g>
    <rect x="184" y="260" width="214" height="58" rx="12" fill="#1d2412" stroke="#9ccb5a" stroke-opacity="0.8" stroke-width="2.5" />
    <rect x="184" y="269" width="6" height="40" rx="3" fill="#9ccb5a" />
    <rect x="201" y="286.5" width="18" height="5" rx="2.5" fill="#9ccb5a" />
    <rect x="207.5" y="280" width="5" height="18" rx="2.5" fill="#9ccb5a" />
    <rect x="230" y="277" width="122" height="11" rx="5.5" fill="#9ccb5a" />
    <rect x="360" y="277" width="22" height="11" rx="5.5" fill="#ffb454" />
    <rect x="230" y="295" width="88" height="9" rx="4.5" fill="#9ccb5a" opacity="0.65" />
  </g>
  <rect x="190" y="340" width="156" height="10" rx="5" fill="#6f6555" opacity="0.6" />
  <rect x="190" y="362" width="112" height="10" rx="5" fill="#6f6555" opacity="0.4" />
  <rect x="190" y="384" width="134" height="10" rx="5" fill="#6f6555" opacity="0.25" />
  <line x1="104" y1="196" x2="104" y2="380" stroke="#3d372c" stroke-width="12" stroke-linecap="round" />
  <path class="branch" d="M 104 126 L 104 196 C 104 252, 138 289, 184 289"
        stroke="#ffb454" stroke-width="13" stroke-linecap="round" fill="none" style="--l:220"/>
  <circle cx="104" cy="126" r="18" fill="#14110d" stroke="#ffb454" stroke-width="9" />
  <circle cx="104" cy="126" r="5" fill="#f0e6d2" />
  <circle cx="104" cy="196" r="14" fill="#ffb454" stroke="#14110d" stroke-width="5" />
  <circle class="target" cx="184" cy="289" r="12" fill="#9ccb5a" stroke="#14110d" stroke-width="5" />
  <circle cx="104" cy="380" r="15" fill="#14110d" stroke="#3d372c" stroke-width="8" />
  <g class="seal">
    <circle cx="394" cy="390" r="28" fill="#1a1712" stroke="#ffb454" stroke-width="4" />
    <circle cx="394" cy="390" r="21" fill="#2a1a0e" />
    <path d="M 383 390.5 L 390.5 398 L 406 382.5" stroke="#ffb454" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" fill="none" />
  </g>"""

MDZ_MARK = """  <path class="page" d="M 192 104 H 328 A 22 22 0 0 1 350 126 V 386 A 22 22 0 0 1 328 408 H 192 A 22 22 0 0 1 170 386 V 126 A 22 22 0 0 1 192 104 Z"
        fill="#1d1a14" stroke="#B2A994" stroke-width="9" stroke-linejoin="round"/>
  <g class="hash" stroke="#9CC0FF" stroke-width="24" stroke-linecap="round" fill="none">
    <line x1="234" y1="204" x2="234" y2="310" style="--l:110"/>
    <line x1="286" y1="204" x2="286" y2="310" style="--l:110"/>
    <line x1="212" y1="240" x2="308" y2="240" style="--l:100"/>
    <line x1="212" y1="276" x2="308" y2="276" style="--l:100"/>
  </g>"""

SOROT_MARK = """  <circle cx="256" cy="256" r="140" fill="none" stroke="#2e2a22" stroke-width="32"/>
  <g class="wheel">
    <path d="M 157 157 A 140 140 0 0 1 355 157" fill="none" stroke="#8FE3CE" stroke-width="32" stroke-linecap="round"/>
  </g>
  <circle class="core" cx="256" cy="256" r="60" fill="#8FE3CE"/>"""

LOGOKIT_MARK = """  <circle class="outer" cx="256" cy="256" r="132" fill="#1c1813" stroke="#B2A994" stroke-width="10" style="--l:830"/>
  <circle class="inner" cx="256" cy="256" r="76" fill="#171512" stroke="#D99AA0" stroke-width="9" style="--l:480"/>
  <circle class="core" cx="256" cy="256" r="14" fill="#E9E1CE"/>"""

POLYGLOT_MARK = """  <g>
    <circle class="globe" cx="222" cy="222" r="126" fill="none" stroke="#5BD8C0" stroke-width="12" style="--l:792"/>
    <ellipse cx="222" cy="222" rx="126" ry="44" fill="none" stroke="#E9E1CE" stroke-opacity=".4" stroke-width="6"/>
    <path d="M222 96 V348 M96 222 H348" stroke="#E9E1CE" stroke-opacity=".18" stroke-width="4"/>
    <g class="nib">
      <path d="M306 318 L384 396 L352 428 L274 350 Z" fill="#5BD8C0"/>
      <path d="M384 396 L418 362 L432 376 L398 410 Z" fill="#E9E1CE" fill-opacity=".85"/>
      <line x1="274" y1="350" x2="384" y2="396" stroke="#14110d" stroke-width="8" stroke-linecap="round"/>
    </g>
  </g>"""

SEATPACK_MARK = """  <clipPath id="bagc"><rect x="120" y="208" width="232" height="216" rx="42"/></clipPath>
  <path class="handle" d="M 168 216 C 168 116, 304 116, 304 216" fill="none" stroke="#EE8FA0" stroke-width="17" stroke-linecap="round" style="--l:200"/>
  <g clip-path="url(#bagc)">
    <rect x="120" y="254" width="232" height="58" fill="#F5C86A"/>
    <rect x="120" y="312" width="232" height="56" fill="#8FD0A0"/>
    <rect x="120" y="368" width="232" height="56" fill="#9CC0F0"/>
    <path d="M120 254 C 180 278, 292 278, 352 254 L 352 208 L 120 208 Z" fill="#E9E1CE"/>
  </g>
  <rect x="120" y="208" width="232" height="216" rx="42" fill="none" stroke="#B2A994" stroke-width="7"/>
  <g class="tag">
    <rect x="272" y="312" width="150" height="84" rx="14" fill="#E9E1CE"/>
    <circle cx="296" cy="334" r="7" fill="none" stroke="#14110d" stroke-width="3"/>
    <rect x="290" y="354" width="84" height="9" rx="4.5" fill="#14110d" opacity=".8"/>
    <rect x="290" y="370" width="54" height="9" rx="4.5" fill="#14110d" opacity=".5"/>
  </g>"""

SEATSWEEP_MARK = """  <g transform="translate(14.5 -9.6) scale(1.15)">
    <path class="cloud" d="M 204 100 C 168 100 144 130 158 154 C 128 162 122 198 152 214 C 170 254 228 244 244 210 C 282 210 298 174 274 152 C 280 116 238 94 204 100 Z"
          fill="#CFEBDD" stroke="#8FD4A8" stroke-width="12" stroke-linejoin="round" style="--l:1000"/>
    <circle class="keyring" cx="204" cy="292" r="36" fill="#14110d" stroke="#A9C4F5" stroke-width="12"/>
    <circle cx="204" cy="292" r="14" fill="#A9C4F5"/>
    <path class="keyring" d="M 204 328 L 204 368 L 280 368 L 280 344" fill="none" stroke="#A9C4F5" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
  </g>"""

EVIDENCE_MARK = """  <path class="bracket" d="M128 360V112H352V224" fill="none" stroke="#F3EEE4" stroke-width="48" stroke-linejoin="miter" style="--l:720"/>
  <path class="gate" d="M128 280L232 384L392 208" fill="none" stroke="#F0B08A" stroke-width="48" stroke-linejoin="miter" style="--l:470"/>"""

TABSHELF_MARK = """  <g transform="translate(96 96) scale(0.625)">
    <path d="M150 0H320L512 192V362A150 150 0 0 1 362 512H150A150 150 0 0 1 0 362V150A150 150 0 0 1 150 0Z" fill="#4FB8A0"/>
    <path class="flap" d="M320 0L512 192H320Z" fill="#F2967F"/>
    <path class="bm" d="M130 150A20 20 0 0 1 150 130H270A20 20 0 0 1 290 150V400L210 340L130 400Z" fill="#E9E1CE"/>
  </g>"""

ICON_CSS = {
    "levistack": (
        ".steam{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".mug{animation:mug 4.6s ease-in-out infinite;transform-origin:250px 256px}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes mug{0%{opacity:0}20%{opacity:0}40%,88%{opacity:1}100%{opacity:0}}"
    ),
    "applydiff": (
        ".branch{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".target{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:184px 289px}"
        ".seal{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:394px 390px;animation-delay:.4s}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pop{" + POP + "}"
    ),
    "mdz": (
        ".hash line{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".hash line:nth-child(2){animation-delay:.15s}.hash line:nth-child(3){animation-delay:.3s}.hash line:nth-child(4){animation-delay:.45s}"
        ".page{animation:pg 4.6s ease-in-out infinite}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pg{0%{opacity:0}12%,88%{opacity:1}100%{opacity:0}}"
    ),
    "sorot": (
        ".wheel{animation:spin 4.6s cubic-bezier(.22,1,.36,1) infinite;transform-origin:256px 256px}"
        ".core{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:256px 256px}"
        "@keyframes spin{0%{transform:rotate(0)}50%{transform:rotate(360deg)}88%{transform:rotate(360deg)}100%{transform:rotate(360deg)}}"
        "@keyframes pop{" + POP + "}"
    ),
    "logo-kit-svg": (
        ".outer{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".inner{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite;animation-delay:.35s}"
        ".core{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:256px 256px;animation-delay:.6s}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pop{" + POP + "}"
    ),
    "polyglot-copywriter": (
        ".globe{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".nib{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:354px 378px;animation-delay:.5s}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pop{" + POP + "}"
    ),
    "seatpack": (
        ".handle{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".tag{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:347px 354px;animation-delay:.45s}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pop{" + POP + "}"
    ),
    "seatsweep": (
        ".cloud{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".keyring{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:204px 310px;animation-delay:.5s}"
        "@keyframes draw{" + DRAW + "}"
        "@keyframes pop{" + POP + "}"
    ),
    "evidence-first-app-builder": (
        ".bracket{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite}"
        ".gate{stroke-dasharray:var(--l);stroke-dashoffset:var(--l);animation:draw 4.6s cubic-bezier(.22,1,.36,1) infinite;animation-delay:.4s}"
        "@keyframes draw{" + DRAW + "}"
    ),
    "tabshelf": (
        ".flap{animation:flap 4.6s ease-in-out infinite;transform-origin:416px 120px}"
        ".bm{animation:pop 4.6s cubic-bezier(.34,1.56,.64,1) infinite;transform-origin:227px 262px}"
        "@keyframes flap{0%,30%{transform:rotate(0)}50%,88%{transform:rotate(-10deg)}100%{transform:rotate(0)}}"
        "@keyframes pop{" + POP + "}"
    ),
}


def to6s(css: str) -> str:
    return css.replace("4.6s", "6s").replace("--l:", "--l:")


# --- full kit collateral (covers, social, platform, posts, banners) ---------

TAG_ID = {
    "levistack": "Alur kerja teruji untuk agen coding.",
    "applydiff": "Tinjau perubahan CV sebelum jadi PDF.",
    "mdz": "Halaman web menjadi Markdown.",
    "sorot": "Perkakas teks di kursor Mac.",
    "logo-kit-svg": "Empat file SVG dari warna repo.",
    "polyglot-copywriter": "Panduan menulis untuk tiap bahasa.",
    "seatpack": "Profil Chrome dan plugin editor, dalam satu tas.",
    "seatsweep": "Akun Mac ini, tanpa sisa-sisa.",
    "evidence-first-app-builder": "Rencana aplikasi dengan bukti di tiap langkah.",
    "tabshelf": "Sesi lokal, koleksi, ruang, dan muncul kembali.",
}

FONT = "system-ui,sans-serif"
MONO = "ui-monospace,Menlo,monospace"


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _tile_mark(p: dict[str, object], variant: str) -> str:
    mark = str(p["mark"]) if variant == "dark" else lightmark(str(p["mark"]), p["light"])  # type: ignore[arg-type]
    tile = TILE if variant == "dark" else TILE_L
    return tile + "\n" + mark


def cover(p: dict[str, object], lang: str) -> str:
    tag = _esc(str(p["tag"]) if lang == "en" else TAG_ID[p["id"]])  # type: ignore[index]
    body = (
        f'  <rect width="1200" height="675" fill="#f0e7d6"/>\n'
        f'  <g transform="translate(472 96) scale(0.5)">{_tile_mark(p, "light")}</g>\n'
        f'  <text x="600" y="476" text-anchor="middle" font-family="{FONT}" font-size="64" '
        f'font-weight="650" fill="#1a1610" letter-spacing="0.5">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="600" y="532" text-anchor="middle" font-family="{FONT}" font-size="24" fill="#7a6d57">{tag}</text>\n'
        f'  <text x="600" y="620" text-anchor="middle" font-family="{MONO}" font-size="17" fill="#a99b83">levidev.studio</text>'
    )
    return _page(1200, 675, str(p["label"]) + f" cover {lang}", body)


def social_card(p: dict[str, object], w: int, h: int, name: str) -> str:
    scale = round(h * 0.52 / 512, 4)
    size = round(512 * scale)
    x, y = round(h * 0.09), round((h - size) / 2)
    tx = x + size + round(h * 0.09)
    big = max(34, round(h * 0.075))
    small = max(17, round(h * 0.035))
    body = (
        f'  <rect width="{w}" height="{h}" fill="#14110d"/>\n'
        f'  <g transform="translate({x} {y}) scale({scale})">{_tile_mark(p, "dark")}</g>\n'
        f'  <text x="{tx}" y="{round(h * 0.48)}" font-family="{FONT}" font-size="{big}" '
        f'font-weight="650" fill="#e9e1ce">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="{tx}" y="{round(h * 0.585)}" font-family="{FONT}" font-size="{small}" fill="#B2A994">{_esc(str(p["tag"]))}</text>'
    )
    return _page(w, h, str(p["label"]) + f" {name}", body)


def post_start(p: dict[str, object], lang: str) -> str:
    tag = _esc(str(p["tag"]) if lang == "en" else TAG_ID[p["id"]])  # type: ignore[index]
    body = (
        f'  <rect width="1080" height="1080" fill="#14110d"/>\n'
        f'  <g transform="translate(284 150) scale(1)">{_tile_mark(p, "dark")}</g>\n'
        f'  <text x="540" y="800" text-anchor="middle" font-family="{FONT}" font-size="72" '
        f'font-weight="650" fill="#e9e1ce">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="540" y="862" text-anchor="middle" font-family="{FONT}" font-size="28" fill="#B2A994">{tag}</text>\n'
        f'  <text x="540" y="1010" text-anchor="middle" font-family="{MONO}" font-size="20" fill="#908c80">levidev.studio</text>'
    )
    return _page(1080, 1080, str(p["label"]) + f" post start {lang}", body)


def post_services(p: dict[str, object], lang: str) -> str:
    tag = _esc(str(p["tag"]) if lang == "en" else TAG_ID[p["id"]])  # type: ignore[index]
    lead = "What it does" if lang == "en" else "Apa yang dilakukan"
    accent = str(p["accent"])
    body = (
        f'  <rect width="1080" height="1080" fill="#f0e7d6"/>\n'
        f'  <text x="80" y="130" font-family="{FONT}" font-size="42" font-weight="700" fill="#14110d">{lead}</text>\n'
        f'  <g transform="translate(240 240) scale(1.15)">{_tile_mark(p, "light")}</g>\n'
        f'  <text x="80" y="912" font-family="{FONT}" font-size="52" font-weight="650" fill="#14110d">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="80" y="966" font-family="{FONT}" font-size="26" fill="#7a6d57">{tag}</text>\n'
        f'  <rect x="80" y="1000" width="180" height="8" rx="4" fill="{accent}"/>\n'
        f'  <text x="880" y="1024" font-family="{MONO}" font-size="20" fill="#a99b83" text-anchor="end">levidev.studio</text>'
    )
    return _page(1080, 1080, str(p["label"]) + f" post services {lang}", body)


def linkedin_cover(p: dict[str, object]) -> str:
    body = (
        f'  <rect width="1128" height="191" fill="#14110d"/>\n'
        f'  <g transform="translate(28 24) scale(0.28)">{_tile_mark(p, "dark")}</g>\n'
        f'  <text x="204" y="88" font-family="{FONT}" font-size="40" font-weight="650" fill="#e9e1ce">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="204" y="128" font-family="{FONT}" font-size="18" fill="#B2A994">{_esc(str(p["tag"]))}</text>\n'
        f'  <rect x="204" y="150" width="120" height="6" rx="3" fill="{p["accent"]}"/>'
    )
    return _page(1128, 191, str(p["label"]) + " linkedin cover", body)


def youtube_banner(p: dict[str, object]) -> str:
    body = (
        f'  <rect width="2048" height="1152" fill="#14110d"/>\n'
        f'  <g transform="translate(768 190) scale(1)">{_tile_mark(p, "dark")}</g>\n'
        f'  <text x="1024" y="860" text-anchor="middle" font-family="{FONT}" font-size="120" '
        f'font-weight="650" fill="#e9e1ce">{_esc(str(p["word"]))}</text>\n'
        f'  <text x="1024" y="940" text-anchor="middle" font-family="{FONT}" font-size="40" fill="#B2A994">{_esc(str(p["tag"]))}</text>'
    )
    return _page(2048, 1152, str(p["label"]) + " youtube banner", body)


def brandkit_board(p: dict[str, object]) -> str:
    types = ["icon-only", "full-icon", "wordmark", "wordmark-text", "wordmark-text-wide", "banner"]
    dims = {"icon-only": (512, 512), "full-icon": (512, 512), "wordmark": (520, 240), "wordmark-text": (512, 512), "wordmark-text-wide": (520, 240), "banner": (904, 256)}
    cells = []
    cw, ch, gap = 620, 360, 24
    colw = {"icon-only": 300, "full-icon": 300, "wordmark": 460, "wordmark-text": 300, "wordmark-text-wide": 460, "banner": 760}
    row = 0
    y = 150
    rows = []
    for t in types:
        w, h = dims[t]
        rows.append((t, w, h))
    height = 150 + sum(260 if r[2] <= 256 else 420 for r in rows) + gap * len(rows) + 40
    for t, w, h in rows:
        rh = 260 if h <= 256 else 420
        for col, variant in enumerate(("dark", "light")):
            x = 60 + col * (colw[t] + 60)
            scale = min(colw[t] / w, (rh - 40) / h)
            nw, nh = round(w * scale), round(h * scale)
            oy = y + round((rh - 40 - nh) / 2)
            cells.append(
                f'<svg x="{x}" y="{oy}" width="{nw}" height="{nh}" viewBox="0 0 {w} {h}" overflow="hidden">'
                f'{_lockup_inner(p, t, variant)}</svg>'
                f'<text x="{x}" y="{y + rh - 8}" font-family="{MONO}" font-size="14" fill="#908c80">{t} {variant}</text>'
            )
        y += rh + gap
    body = (
        f'  <rect width="1120" height="{height}" fill="#14110d"/>\n'
        f'  <text x="60" y="90" font-family="{FONT}" font-size="52" font-weight="650" fill="#e9e1ce">{_esc(str(p["word"]))} brand kit</text>\n'
        + "\n".join(cells)
    )
    return _page(1120, height, str(p["label"]) + " brandkit board", body)


def _lockup_inner(p: dict[str, object], type_name: str, variant: str) -> str:
    src = LOCKUP_EMITTER_MAP[type_name](p, variant, False)
    inner = src.split('role="img"', 1)[1]
    inner = inner.split(">\n", 1)[1].rsplit("</svg>", 1)[0]
    return inner


LOCKUP_EMITTER_MAP = {
    "icon-only": icon_only,
    "full-icon": full_icon,
    "wordmark": wordmark,
    "wordmark-text": wordmark_text,
    "wordmark-text-wide": wordmark_text_wide,
    "banner": banner,
}


def kit_svgs(p: dict[str, object]) -> dict[str, str]:
    files = {
        "cover-en.svg": cover(p, "en"),
        "cover-id.svg": cover(p, "id"),
        "kit/social/og-image.svg": social_card(p, 1200, 630, "og image"),
        "kit/social/twitter-card.svg": social_card(p, 1200, 630, "twitter card"),
        "kit/social/github-social-preview.svg": social_card(p, 1280, 640, "github social preview"),
        "kit/social/square-1080.svg": social_card(p, 1080, 1080, "square social"),
        "posts/start-en.svg": post_start(p, "en"),
        "posts/start-id.svg": post_start(p, "id"),
        "posts/services-en.svg": post_services(p, "en"),
        "posts/services-id.svg": post_services(p, "id"),
        "linkedin-banner/company-cover.svg": linkedin_cover(p),
        "youtube-banner/channel-banner.svg": youtube_banner(p),
        "kit/brandkit-board.svg": brandkit_board(p),
    }
    return files


GBP_RASTERS = {
    "icon-only-light.svg": [("icon-only.png", 512, 512), ("logo-symbol.png", 512, 512)],
    "icon-only-dark.svg": [("icon-only-dark.png", 512, 512), ("logo-symbol-dark.png", 512, 512)],
    "full-icon-light.svg": [("logo-wordmark.png", 512, 512)],
    "full-icon-dark.svg": [("logo-dark.png", 512, 512)],
    "wordmark-light.svg": [("wordmark.png", 520, 240)],
    "wordmark-dark.svg": [("wordmark-dark.png", 520, 240)],
    "wordmark-text-light.svg": [("logo-text-light.png", 512, 512)],
    "wordmark-text-dark.svg": [("logo-text-dark.png", 512, 512)],
    "wordmark-text-wide-light.svg": [("wordmark-text-wide-light.png", 520, 240)],
    "wordmark-text-wide-dark.svg": [("wordmark-text-wide-dark.png", 520, 240)],
    "banner-dark.svg": [("banner.png", 904, 256)],
    "banner-light.svg": [("banner-light.png", 904, 256)],
    "cover-en.svg": [("cover-en.png", 1200, 675)],
    "cover-id.svg": [("cover-id.png", 1200, 675)],
}


def rasterize(svg_path: Path, png_path: Path, w: int, h: int) -> bool:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["rsvg-convert", "--width", str(w), "--height", str(h), str(svg_path), "-o", str(png_path)],
        capture_output=True,
    )
    return proc.returncode == 0 and png_path.exists()


def kit_rasters(p: dict[str, object], out: Path) -> list[str]:
    missing = []
    jobs: list[tuple[str, str, int, int]] = []
    for src, targets in GBP_RASTERS.items():
        for name, w, h in targets:
            jobs.append((src, f"gbp/{name}", w, h))
    social_dims = {"og-image": (1200, 630), "twitter-card": (1200, 630), "github-social-preview": (1280, 640), "square-1080": (1080, 1080)}
    for name, (sw, sh) in social_dims.items():
        jobs.append((f"kit/social/{name}.svg", f"kit/social/{name}.png", sw, sh))
    for lang in ("en", "id"):
        for kind in ("start", "services"):
            jobs.append((f"posts/{kind}-{lang}.svg", f"posts/{kind}-{lang}.png", 1080, 1080))
    jobs.append(("linkedin-banner/company-cover.svg", "linkedin-banner/company-cover.png", 2256, 382))
    jobs.append(("youtube-banner/channel-banner.svg", "youtube-banner/channel-banner.png", 2048, 1152))
    jobs.append(("icon-only-dark.svg", "youtube-banner/channel-icon.png", 800, 800))
    for size in (16, 32):
        jobs.append(("icon-only-dark.svg", f"kit/platform/web/favicon-{size}x{size}.png", size, size))
    for size in (48, 72, 96, 144, 192, 512):
        jobs.append(("icon-only-dark.svg", f"kit/platform/android/android-chrome-{size}x{size}.png", size, size))
    jobs.append(("icon-only-dark.svg", "kit/platform/android/play-store-icon.png", 512, 512))
    jobs.append(("icon-only-dark.svg", "kit/platform/ios/apple-touch-icon.png", 180, 180))
    jobs.append(("icon-only-dark.svg", "kit/platform/ios/AppIcon-1024.png", 1024, 1024))
    for src, dst, w, h in jobs:
        if not rasterize(out / src, out / dst, w, h):
            missing.append(dst)
    return missing


def kit_texts(p: dict[str, object]) -> dict[str, str]:
    word = str(p["word"])
    manifest = (
        '{\n  "name": "' + word + '",\n  "short_name": "' + word + '",\n'
        '  "icons": [\n'
        '    {"src": "../android/android-chrome-192x192.png", "sizes": "192x192", "type": "image/png"},\n'
        '    {"src": "../android/android-chrome-512x512.png", "sizes": "512x512", "type": "image/png"}\n'
        '  ],\n  "theme_color": "#14110d",\n  "background_color": "#14110d",\n  "display": "standalone"\n}\n'
    )
    snippet = (
        '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">\n'
        '<link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">\n'
        '<link rel="apple-touch-icon" href="../ios/apple-touch-icon.png">\n'
        '<link rel="manifest" href="site.webmanifest">\n'
    )
    adaptive = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        '</adaptive-icon>\n'
    )
    return {
        "kit/platform/web/site.webmanifest": manifest,
        "kit/platform/web/head-snippet.html": snippet,
        "kit/platform/android/adaptive-icon.xml": adaptive,
        "kit/platform/README.txt": "Platform pack — see family-kit build_assets.py\nweb/ favicons + manifest, android/ chrome PNGs + play icon, ios/ touch icons\n",
    }


PRODUCTS = [
    {
        "id": "levistack",
        "accent": "#A5AEE0",
        "light": {"#A5AEE0": "#5A66B0", "#E8C68A": "#D9A44F", "#8FD0C8": "#4FA896", "#B8B0E0": "#8A7FC7", "#14110d": "#1a1610"},
        "label": "Murk, the levistack mug",
        "word": "levistack",
        "tag": "A checked workflow for a coding agent.",
        "mark": LEVISTACK_MARK,
        "site_file": "levistack-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/levistack/assets",
    },
    {
        "id": "applydiff",
        "accent": "#ffb454",
        "light": {"#ffb454": "#D9902B", "#9ccb5a": "#7BA83F", "#e5644e": "#C94F38", "#14110d": "#fbf4e6"},
        "label": "ApplyDiff icon",
        "word": "ApplyDiff",
        "tag": "Review CV changes before a PDF.",
        "mark": APPLYDIFF_MARK,
        "site_file": "applydiff-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/applydiff/assets",
    },
    {
        "id": "mdz",
        "accent": "#9CC0FF",
        "light": {"#9CC0FF": "#4A78D8"},
        "label": "mdz icon",
        "word": "mdz",
        "tag": "A page becomes Markdown.",
        "mark": MDZ_MARK,
        "site_file": "mdz-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/family-kit/scratch/mdz/assets",
    },
    {
        "id": "sorot",
        "accent": "#8FE3CE",
        "light": {"#8FE3CE": "#3BAA8F"},
        "label": "Sorot icon",
        "word": "sorot",
        "tag": "Text tools at the Mac cursor.",
        "mark": SOROT_MARK,
        "site_file": "sorot-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/family-kit/scratch/sorot/assets",
    },
    {
        "id": "logo-kit-svg",
        "accent": "#D99AA0",
        "light": {"#D99AA0": "#B06A72", "#B2A994": "#8a7d67"},
        "label": "Logo Kit SVG icon",
        "word": "logo-kit-svg",
        "tag": "Four SVG files from repo colors.",
        "mark": LOGOKIT_MARK,
        "site_file": "logokit-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/logo-kit-svg/assets",
    },
    {
        "id": "polyglot-copywriter",
        "accent": "#5BD8C0",
        "light": {"#5BD8C0": "#1FA38C", "#14110d": "#1a1610"},
        "label": "Polyglot Copywriter icon",
        "word": "polyglot-copywriter",
        "tag": "Language-specific writing guidance.",
        "mark": POLYGLOT_MARK,
        "site_file": "polyglot-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/untitled folder 3/polyglot-copywriter/assets",
    },
    {
        "id": "seatpack",
        "accent": "#EE8FA0",
        "light": {"#EE8FA0": "#D4566E", "#F5C86A": "#E3A93B", "#8FD0A0": "#4FA96E", "#9CC0F0": "#4A78D8", "#E9E1CE": "#FFFFFF", "#14110d": "#3a332a"},
        "label": "seatpack, a bag with an email tag",
        "word": "seatpack",
        "tag": "Chrome profiles and editor plugins, in one bag.",
        "mark": SEATPACK_MARK,
        "site_file": "seatpack-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/chrome-plugin-backup/assets",
    },
    {
        "id": "seatsweep",
        "accent": "#A9C4F5",
        "light": {"#8FD4A8": "#4FA87A", "#CFEBDD": "#EDF7F0", "#A9C4F5": "#5A7FD0", "#14110d": "#fbf4e6"},
        "label": "seatsweep icon, cloud and key stay",
        "word": "seatsweep",
        "tag": "This Mac account, minus the leftovers.",
        "mark": SEATSWEEP_MARK,
        "site_file": "seatsweep-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/macos-account-cleanup/assets",
    },
    {
        "id": "evidence-first-app-builder",
        "accent": "#F0B08A",
        "light": {"#F0B08A": "#D97F4E"},
        "label": "Evidence-first document gate",
        "word": "Evidence-first",
        "tag": "An app plan with proof at every step.",
        "mark": EVIDENCE_MARK,
        "site_file": "evidence-first-app-builder-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/family-kit/scratch/evidence-first-app-builder/assets",
    },
    {
        "id": "tabshelf",
        "accent": "#F2967F",
        "light": {"#4FB8A0": "#2E8F7B", "#F2967F": "#E0703F", "#E9E1CE": "#fbf4e6"},
        "label": "Stowly brand mark",
        "word": "Stowly",
        "tag": "Local sessions, collections, spaces, and resurfacing.",
        "mark": TABSHELF_MARK,
        "site_file": "tabshelf-icon.svg",
        "assets": "/Users/farhan.pahlevi/Documents/Projects/Levidev Studio/tabshelf/assets",
    },
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--install", action="store_true", help="copy into repo assets/ and site products/")
    ap.add_argument("--unified", action="store_true", help="one shared icon system, gbp palette")
    args = ap.parse_args()

    if args.unified:
        apply_unified()

    for p in PRODUCTS:
        out = OUT / p["id"]
        out.mkdir(parents=True, exist_ok=True)
        css = ICON_CSS[p["id"]]
        files = {
            "icon.svg": icon(p["label"], p["mark"]),
            "icon-animated.svg": icon_animated(p["label"], p["mark"], css),
            "logo.svg": logo(p["label"] + " wordmark", p["word"], p["tag"], p["mark"]),
            "logo-animated.svg": logo_animated(
                p["label"] + " wordmark", p["word"], p["tag"], p["mark"], to6s(css)
            ),
        }
        for type_name, emit in LOCKUP_EMITTERS:
            for variant in ("dark", "light"):
                files[f"{type_name}-{variant}.svg"] = emit(p, variant, animated=False)
                files[f"{type_name}-animated-{variant}.svg"] = emit(p, variant, animated=True)
        if args.unified:
            files.update(kit_svgs(p))
            files.update(kit_texts(p))
        for name, content in files.items():
            target = out / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        missing = kit_rasters(p, out) if args.unified else []
        if missing:
            print(f"  raster misses for {p['id']}: {missing}")
        if args.install:
            assets = Path(p["assets"])
            assets.mkdir(parents=True, exist_ok=True)
            for src in out.rglob("*"):
                if src.is_file():
                    dst = assets / src.relative_to(out)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
            shutil.copy2(out / "icon.svg", SITE_PRODUCTS / p["site_file"])
    print(f"wrote {len(PRODUCTS) * 28} lockups + full kit under {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
