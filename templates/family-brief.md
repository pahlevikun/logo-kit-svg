# Family Brief Worksheet

Fill from `family-audit.md` + the studio/brand repo tokens before drawing any mark. See [references/family-kit.md](../references/family-kit.md).

## 0. Routing

- **Family name:** `___`
- **Roster:** `family-roster.json` — `__` products (`__` local, `__` cloned, `__` remote-only-unread)
- **Kit tier per product:** `lite` | `medium` | `full` (default `lite`; may vary per product — record below)
- **Site export target:** `___/public/products/` | none
- **Context sources** (roster, audit, token files read): `___`

## 1. Shared grammar (the "one theme")

- **Tile shape / radius:** rounded square, `rx = ___` on 512 viewBox
- **Tile fill — dark variant:** `#______` (source: `___`)
- **Tile fill — light variant:** `#______` (source: `___`)
- **Palette ramp (named, from real tokens):**
  - `tile` `#______` · `paper` `#______` · `ink` `#______`
  - `accent` `#______` · `accent2` `#______` · `line` `#______`
- **Accent allocation:** `uniform` | `allocated` (each product claims one; no sharing)
- **Mark style:** flat glyph | outlined glyph — stroke width `__`px on 512 grid
- **Motion signature (all animated variants):** `___` (e.g. staged stroke-dash draw → core pop, `4.6s` icon / `6s` banner)
- **Wordmark font stack:** `___`
- **Anti-patterns (family clichés to avoid):** `___`

## 2. Per-product character + allocation

| id | name | metaphor (the mark is X doing Y) | accent | existing mark kept? | tier | notes |
|----|------|----------------------------------|--------|---------------------|------|-------|
| `___` | `___` | `___` | `accent` | yes / no / n/a | lite | `___` |

Rules for this table: one metaphor line per product (cut any direction that cannot state it); `existing mark kept` means the glyph survives and only palette/tile change.

## 3. Decisions and deviations

- `___` (each deviation from the ramp or a remote-only repo handled by clone; cite source)

## 4. Export map

| id | site icon written | source file |
|----|-------------------|-------------|
| `___` | `public/products/<id>-icon.svg` | `assets/icon-only-light.svg` |

## 5. Done checklist

- [ ] Audit artifacts written (`family-audit.md`, `family-audit.json`)
- [ ] Grammar approved at checkpoint
- [ ] Lockup matrix coverage per product recorded (target `24/24` or agreed minimum)
- [ ] `family-board.svg` rendered + visually inspected as one row of siblings
- [ ] Site icons exported; filenames keep `<id>-icon.svg`
