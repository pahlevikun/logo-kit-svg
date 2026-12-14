#!/usr/bin/env python3
"""Compose a family board SVG — all product icons as one row of siblings.

The App-Store-developer-page check: same tile, same radius, names under each.
Read the rendered PNG before shipping — one icon louder than the rest means
the family grammar slipped.
"""

from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from svglib_repo import nested_mark  # noqa: E402

DEFAULT_COLS = 5


def family_board(
    marks: list[Path],
    names: list[str],
    title: str,
    theme_bg: str,
    theme_fg: str,
    muted: str,
    cols: int,
) -> str:
    cell, gap, pad = 176, 28, 36
    rows = (len(marks) + cols - 1) // cols
    width = pad * 2 + cols * cell + (cols - 1) * gap
    height = pad * 2 + 48 + rows * (cell + 44) - gap
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{html.escape(title)} family board">',
        f'<rect width="{width}" height="{height}" rx="24" fill="{theme_bg}"/>',
        f'<text x="{pad}" y="{pad + 8}" fill="{theme_fg}" font-family="system-ui,sans-serif" font-size="18" font-weight="600" letter-spacing="0.4">{html.escape(title)}</text>',
        f'<text x="{pad}" y="{pad + 28}" fill="{muted}" font-family="system-ui,sans-serif" font-size="11">{len(marks)} marks · one theme</text>',
    ]
    for i, mark in enumerate(marks):
        col, row = i % cols, i // cols
        x = pad + col * (cell + gap)
        y = pad + 48 + row * (cell + 44)
        name = names[i] if i < len(names) else mark.stem
        lines.append(nested_mark(mark.resolve(), x, y, cell))
        lines.append(
            f'<text x="{x + cell / 2:g}" y="{y + cell + 26}" fill="{theme_fg}" font-family="system-ui,sans-serif" font-size="12" font-weight="500" text-anchor="middle">{html.escape(name)}</text>'
        )
    lines.append("</svg>")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("marks", nargs="+", type=Path, help="icon SVGs, one per product")
    ap.add_argument("--names", nargs="*", default=[], help="display names in mark order")
    ap.add_argument("--title", default="Family board")
    ap.add_argument("--theme-bg", default="#14110d")
    ap.add_argument("--theme-fg", default="#e9e1ce")
    ap.add_argument("--muted", default="#B2A994")
    ap.add_argument("--cols", type=int, default=DEFAULT_COLS, help="tiles per row")
    ap.add_argument("-o", "--output", type=Path, required=True)
    args = ap.parse_args(argv)

    missing = [str(m) for m in args.marks if not m.is_file()]
    if missing:
        print(f"error: missing marks: {', '.join(missing)}", file=sys.stderr)
        return 1

    svg = family_board(
        args.marks, args.names, args.title, args.theme_bg, args.theme_fg, args.muted, max(1, args.cols)
    )
    args.output.write_text(svg + "\n", encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
