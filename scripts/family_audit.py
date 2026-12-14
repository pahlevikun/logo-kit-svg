#!/usr/bin/env python3
"""Audit a roster of product repos for family branding work.

Reads family-roster.json, scans each repo for brand facts (README,
brand-tokens.json, existing icons, canonical lockup coverage) and writes a
markdown report plus a machine-readable JSON sibling.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

LOCKUP_TYPES = [
    "icon-only",
    "full-icon",
    "wordmark",
    "wordmark-text",
    "wordmark-text-wide",
    "banner",
]
LOCKUP_VARIANTS = ["light", "dark", "animated-light", "animated-dark"]
HEX_RE = re.compile(r"#[0-9a-fA-F]{6}\b")
MAX_PALETTE = 6


def _is_remote(repo: str) -> bool:
    return repo.startswith(("http://", "https://", "git@", "ssh://"))


def _top_fills(path: Path, limit: int = MAX_PALETTE) -> list[str]:
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    colors = Counter(m.group(0).lower() for m in HEX_RE.finditer(raw))
    return [c for c, _ in colors.most_common(limit)]


def _readme_title(repo: Path) -> str:
    for name in ("README.md", "readme.md", "README"):
        p = repo / name
        if p.is_file():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip().lstrip("#").strip()
                if line:
                    return line[:80]
    return ""


def _token_colors(tokens_path: Path) -> dict[str, str]:
    try:
        data = json.loads(tokens_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return {k: str(v) for k, v in data.items() if isinstance(v, str) and HEX_RE.fullmatch(v)}


def _lockup_coverage(assets: Path) -> tuple[int, list[str]]:
    missing: list[str] = []
    for t in LOCKUP_TYPES:
        for v in LOCKUP_VARIANTS:
            if not (assets / f"{t}-{v}.svg").is_file():
                missing.append(f"{t}-{v}.svg")
    return len(LOCKUP_TYPES) * len(LOCKUP_VARIANTS) - len(missing), missing


def audit_product(product: dict[str, str]) -> dict[str, object]:
    repo = product.get("repo", "")
    entry: dict[str, object] = {
        "id": product.get("id", ""),
        "name": product.get("name", ""),
        "repo": repo,
        "character": product.get("character", ""),
    }

    site_icon = product.get("site_icon", "")
    if site_icon and Path(site_icon).is_file():
        entry["site_icon"] = site_icon
        entry["site_icon_palette"] = _top_fills(Path(site_icon))
    elif site_icon:
        entry["site_icon"] = site_icon
        entry["site_icon_missing"] = True

    if _is_remote(repo):
        entry["status"] = "remote_only"
        return entry

    repo_path = Path(repo).expanduser()
    if not repo_path.is_dir():
        entry["status"] = "missing"
        return entry

    entry["status"] = "local"
    entry["readme_title"] = _readme_title(repo_path)

    tokens = repo_path / "assets" / "brand-tokens.json"
    if tokens.is_file():
        entry["token_colors"] = _token_colors(tokens)

    assets = repo_path / "assets"
    icons: list[str] = []
    if assets.is_dir():
        icons = sorted(p.name for p in assets.glob("icon*.svg"))
        palette: list[str] = []
        for icon in sorted(assets.glob("icon*.svg")):
            for color in _top_fills(icon, limit=3):
                if color not in palette:
                    palette.append(color)
                if len(palette) >= MAX_PALETTE:
                    break
        covered, missing = _lockup_coverage(assets)
        entry["lockup_coverage"] = covered
        entry["lockup_missing"] = missing
    else:
        entry["lockup_coverage"] = 0
        palette = []
    entry["icon_files"] = icons
    entry["icon_palette"] = palette
    entry["kit_dir"] = (assets / "kit").is_dir()
    return entry


def render_markdown(family: str, entries: list[dict[str, object]]) -> str:
    lines = [
        f"# Family audit — {family}",
        "",
        "| id | repo | readme | tokens | icons | lockups | site icon | palette |",
        "|----|------|--------|--------|-------|---------|-----------|---------|",
    ]
    for e in entries:
        readme = "yes" if e.get("readme_title") else "-"
        tokens = ",".join((e.get("token_colors") or {}).keys()) or "-"
        icons = str(len(e.get("icon_files") or []))
        total = len(LOCKUP_TYPES) * len(LOCKUP_VARIANTS)
        lockups = f"{e.get('lockup_coverage', 0)}/{total}" if e.get("status") == "local" else "-"
        site = "yes" if e.get("site_icon") and not e.get("site_icon_missing") else "-"
        palette = " ".join(e.get("icon_palette") or e.get("site_icon_palette") or []) or "-"
        lines.append(
            f"| {e['id']} | {e['status']} | {readme} | {tokens} | {icons} | {lockups} | {site} | {palette} |"
        )
    lines.append("")
    for e in entries:
        if e.get("status") == "remote_only":
            lines.append(f"- **{e['id']}** is remote-only — clone before drawing: `{e['repo']}`")
        if e.get("status") == "missing":
            lines.append(f"- **{e['id']}** repo path not found: `{e['repo']}`")
        if e.get("site_icon_missing"):
            lines.append(f"- **{e['id']}** site icon missing: `{e['site_icon']}`")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--roster", required=True, type=Path, help="family-roster.json")
    ap.add_argument("--out-md", type=Path, help="markdown report path")
    ap.add_argument("--out-json", type=Path, help="JSON report path")
    args = ap.parse_args(argv)

    roster = json.loads(args.roster.read_text(encoding="utf-8"))
    entries = [audit_product(p) for p in roster.get("products", [])]
    family = roster.get("family", "family")
    report = {"family": family, "products": entries}

    md = render_markdown(family, entries)
    if args.out_md:
        args.out_md.write_text(md, encoding="utf-8")
    else:
        sys.stdout.write(md)
    if args.out_json:
        args.out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    unread = [e["id"] for e in entries if e.get("status") in ("remote_only", "missing")]
    if unread:
        print(f"warning: unread repos: {', '.join(unread)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
