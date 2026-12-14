# Family kit — one theme across many product repos

Use when the user wants a **coherent icon family** across N repos (one developer page, one product grid, one site). Reference pattern: an App Store developer page (e.g. Originator Inc.) — every icon reads as the same family, each keeps its own character.

A family ships **one shared grammar + one mark per product**, then each product still gets the normal per-repo pipeline (brief → concepts → four assets → kit tier) with the grammar as a fixed input.

## Router

| Mode | Trigger | Checkpoint |
|------|---------|------------|
| **family** | "one theme", "unify icons", "audit my repos and brand them", a roster file | One checkpoint after grammar + metaphor table; then generate per product without re-asking |

`family` mode composes on top of the normal modes: inside one product's kit you still run `one_shot`/`explore`/`mark_only` phases — only the palette, tile, and motion signature are inherited, never re-decided.

## Step 1 — Roster

The roster is the source of truth for what ships. Build it from whatever the user points at (a `stations.ts`, a directory of repos, a `products` public dir, or a hand list) and save it as `family-roster.json` next to the audit output:

```json
{
  "family": "Levidev Studio",
  "products": [
    {
      "id": "applydiff",
      "name": "ApplyDiff",
      "repo": "/abs/path/to/repo  |  git@github.com:org/repo.git",
      "site_icon": "/abs/path/to/site/public/products/applydiff-icon.svg",
      "character": "one-line metaphor note, optional at audit time"
    }
  ]
}
```

- `id` — kebab-case; drives filenames (`<id>-icon.svg`).
- `repo` — local path preferred. A git URL means **remote-only**: the audit reports `remote_only` and the agent must `git clone` to a scratch dir (or fetch the README + icon) before drawing. Never invent facts for a repo you could not read.
- `site_icon` — the icon the site currently renders (optional but recommended; it is what gets replaced).

## Step 2 — Audit (before any drawing)

```bash
python3 scripts/family_audit.py --roster family-roster.json \
  --out-md family-audit.md --out-json family-audit.json
```

The audit reports, per product: repo reachable, README found, `assets/brand-tokens.json` colors, existing icon files, **canonical lockup coverage** (`n/24` — see matrix below), current site icon, and the dominant hex fills already in use. Read it end to end before proposing grammar: existing marks often carry the right metaphor already — keep the glyph, re-theme the palette.

## Step 3 — Family brief + grammar (the "one theme")

Fill [templates/family-brief.md](../templates/family-brief.md). The grammar is the binding contract:

- **Tile** — container shape + radius (default: rounded square `rx≈18–19%` of 512) and tile fill for dark and light variants.
- **Palette ramp** — a small named ramp (e.g. `tile`, `paper`, `ink`, `accent`, `accent2`, `line`) sourced from the studio/brand repo tokens — never invented. Each product picks its mark colors **only** from this ramp.
- **Accent allocation** — how accents spread across products: either *uniform* (every mark uses the same accent) or *allocated* (each product claims one accent from the ramp; no two siblings share the same primary accent).
- **Stroke + shape language** — stroke width family, corner treatment, flat vs outlined, so ten different glyphs still look like siblings.
- **Motion signature** — one choreography all animated variants share (e.g. staged stroke-dash draw → core pop), with the same durations family-wide.
- **Per-product character** — one line each: the metaphor the mark keeps. Character lives in the glyph, not the palette.

Checkpoint: show the grammar + the ten metaphor lines + the family board of *existing* marks (or quick glyph sketches). Wait for approval before the batch run.

## Step 4 — Per-product generation

For each roster entry, run the normal pipeline with the grammar fixed:

- Tokens come from the family ramp, not the repo's old palette. The product's own tokens are demoted to *character hints* (which accent feels native to it).
- The mark keeps its metaphor; palette, tile, stroke, and motion come from the grammar.
- Record per-product deviations as decisions in the family brief (e.g. "tabshelf keeps its coral folded corner because that fold *is* the mark").

### Canonical lockup matrix (per product `assets/`)

The "complete" family member ships these types, each in `{light,dark}` × `{static,animated}` = **24 SVGs**:

| Type | Role |
|------|------|
| `icon-only-*` | Square mark on the family tile |
| `full-icon-*` | Mark + wordmark lockup (square-ish) |
| `wordmark-*` | Wordmark only |
| `wordmark-text-*` | Wordmark + tagline |
| `wordmark-text-wide-*` | Wide wordmark lockup |
| `banner-*` | 904×256 README/hero banner |

Naming: `<type>-{light|dark}.svg` and `<type>-animated-{light|dark}.svg`. A product that only has `icon.svg` + `logo.svg` covers 2 of 24 — the audit counts this.

## Step 5 — Family board (proof of coherence)

```bash
python3 scripts/family_board.py --title "Levidev Studio" \
  --marks public/products/*-icon.svg --names "ApplyDiff" "Levistack" … \
  --theme-bg "#14110d" --theme-fg "#e9e1ce" -o family-board.svg
```

One row per grid row, names under each tile — the App-Store-developer-page check. Render it to PNG and **look at it**: if one icon shouts louder than its siblings (heavier fill, different radius, off-palette color), fix it before export.

## Step 6 — Site export

Copy each product's chosen site icon into the site's products dir and update the roster/`stations.ts`-equivalent reference if filenames change. Prefer `icon-only-light.svg` content for dark site surfaces; record which file was exported in the family brief so a re-run is reproducible.

## Rules

1. **Audit before art** — never draft a family mark for a repo you have not read; remote-only entries are cloned or flagged, not guessed.
2. **Grammar wins** — when a repo's existing palette fights the family ramp, the ramp wins; the product keeps glyph and metaphor.
3. **Character is per-product** — ten identical marks is a failure; ten unrelated marks is a failure. Same language, different words.
4. **Names follow the site** — exported filenames keep the site's existing `<id>-icon.svg` convention so the catalog does not break.
5. **Board before ship** — the family board is the coherence proof; ship when the row reads as one family.

## Done when

- `family-roster.json` + audit artifacts exist; every product is `local` or `cloned`, not `remote_only`-unread.
- Family brief is filled: grammar, ramp (cited tokens), accent allocation, motion signature, metaphor per product.
- Every product's `assets/` covers the lockup matrix agreed at checkpoint (minimum: icon-only dark+light, static+animated).
- Family board rendered and visually inspected; site icons exported to the products dir.

## The unified mark system (folded-corner squircle, "Stowly-style")

The proven family grammar — documented here as the reference implementation. Every product shares one container; character lives in a white pictogram glyph and the product's native hue.

### Geometry (512 inner grid, rendered inside the family tile)

- **Squircle** — `M150 0H384L512 128V362A150 150 0 0 1 362 512H150A150 150 0 0 1 0 362V150A150 150 0 0 1 150 0Z`, rx 150, top-right corner diagonally cut.
- **Fold flap** — triangle `M384 0L512 128H384Z` in the shared signature coral `#f27b5c` (dark) / `#d15a3e` (light). The fold is the family signature; keep it shallow enough that no glyph collides with it (glyphs stay clear of x>350, y<180).
- **Base gradation** — the squircle fill is a slight diagonal `linearGradient` (x1=0 y1=0 x2=1 y2=1): base mixed 16% toward white at top-left, 20% toward black at bottom-right. Flat fills read cheap next to this; do not skip the gradient. Gradient ids must be unique per product (embed the base hex in the id) because boards inline many marks into one document.
- **Tile** — outer rounded rect `x24 y24 464×464 rx104`: `#14110d` + stroke `#2f2a21` (dark), `#fbf4e6` + stroke `#c9bfa6` (light). Page bg `#14110d` / `#f0e7d6`.

### Glyph rules

- One pictogram per product, drawn white (`#ffffff`) on the dark-mode squircle. Chunky strokes (26–44px) or solid fills; no thin lineart.
- Keep the product's original metaphor (branch, mug, hash, wheel, bubble, bag, cloud+key, bracket+check, bookmark). Watch silhouette reads: a rounded rect + one arc is a padlock, not a bag — bags need a trapezoid body.
- Negative-space details (keyholes, segment gaps, rivets) use the exact base-color hex so they swap with the squircle in light mode.

### Light mode — inversion, not darkening

Do not darken the same hue for light mode; it reads muddy. The product hue **migrates** from background to foreground:

- dark: saturated base squircle + white glyph
- light: luminous tint squircle (base hue mixed heavily toward white) + glyph in the product's vivid native hue

Special schemes may invert fully (evidence-first: dark slate squircle + paper bracket + peach check becomes paper squircle + ink bracket + deep peach check). Implement as a per-product hex-swap map applied to the mark string; gradient stops recompute from the swapped base.

### Animation choreography (one timing grid, all products)

```
t=0     squircle pop        (.pop)
t=.25s  flap pop            (.pop.d2)
t=.5s   glyph main beat     (.draw.d3 or .pop.d3)
t=.75s  glyph detail beat   (.draw.d4 or .pop.d4)
loop    4.6s icons, 6s wordmark/banner; fade-out before reset, never a snap
```

Draw-on (stroke-dasharray/dashoffset) for every stroke-based element — branch spines, rings, handles, hash bars (drawn as thick strokes, same silhouette as rounded rects). Filled silhouettes pop at the same beat. Every animated file embeds its CSS in `<defs><style>` and carries the `prefers-reduced-motion` reset; static files carry no CSS so classes are inert.

### Full collateral inventory (per product `assets/`)

Beyond the 24-file lockup matrix:

- `cover-en.svg` / `cover-id.svg` — 1200×675 light covers; localized taglines live in the generator, never machine-translated at build time
- `gbp/` — PNG rasters of the canonical lockups (naming mirror: `icon-only.png`, `logo-symbol.png`, `logo-wordmark.png`, `logo-dark.png`, `wordmark*.png`, `logo-text-*.png`, `banner*.png`, `cover-*.png`)
- `kit/social/` — og-image + twitter-card 1200×630, github-social-preview 1280×640, square-1080 (SVG+PNG)
- `kit/platform/` — web favicons + site.webmanifest + head-snippet, android chrome PNGs 48–512 + play-store-icon + adaptive-icon.xml, ios apple-touch-icon 180 + AppIcon-1024
- `kit/brandkit-board.svg` — all lockups on one board, the per-product coherence proof
- `posts/` — start + services cards EN/ID 1080×1080 (SVG+PNG)
- `linkedin-banner/company-cover.svg` 1128×191 (+2x PNG), `youtube-banner/channel-banner.svg` 2048×1152 + channel-icon 800×800
- studio-level pieces (letterhead, schema jsonld) do not belong in product kits

### Reference generator

`scripts/family_assets.py` is the worked implementation the Levidev family ships with: per-product config table (base hue, light inversion map, glyph markup), the swap machinery, gradient generation, choreography, collateral emitters, and `rsvg-convert` rasterization (`--width/--height` long flags — the short `-H` is not portable). Copy it into the family workspace and adapt the `PRODUCTS` table; the system sections above are the spec it implements.

Raster rules: rasterize **static** files only (animated CSS is ignored by rsvg), at native viewBox size unless a platform contract says otherwise, and confirm the PNG visually — rasters are shipped artifacts, not byproducts.
