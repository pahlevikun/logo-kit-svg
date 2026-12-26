# Family polish patterns

This reference records reusable decisions from the Levidev Studio family work. It is a pattern guide, not a template to copy blindly.

## When a family already exists

Inspect the current mark before proposing a new metaphor. If the user asks to polish it, preserve the recognizable geometry, count of parts, and main silhouette. Improve proportion, joins, weight, spacing, color relationships, and motion. A polish pass can change treatment while keeping recognition intact.

For a roster, audit the existing icons first. Preserve each product's semantic glyph and apply a shared family grammar through the tile, palette roles, corner language, contrast, and motion pacing. The family should read as one system at a glance while each icon keeps its own subject.

## Explore before export

Use an exploration gallery when the user asks for directions or when the identity is undecided. Present three materially different treatments of the same brief. Each card should include the mark at full size, a small-size sample, a monochrome sample, light and dark variants, and an animated preview. Label the direction with a plain name and one sentence that explains the design decision.

Keep exploration assets in a separate `options/` or `concepts/` directory. Do not replace the active `assets/` files until the user chooses a direction. The gallery should make the choice visible without requiring the user to inspect SVG source.

## Light and dark surfaces

Light and dark are two compositions, not a global color substitution. Keep each theme's background and the icon plate distinct so the mark remains readable at a glance.

- Give the outer banner surface and the icon plate different gradient stop pairs.
- Use the real brand tokens for both pairs. A dark surface can be a tinted brand color or a deep neutral from the palette.
- Keep the foreground mark contrast stable when the surface changes.
- Show the same mark in light, dark, and monochrome. A dark preview with a black plate is not a dark theme decision.
- Use gradients as quiet depth. Keep them static and bounded by the tile or banner shape. Do not use moving background sweeps.

## Color roles

Record the roles before selecting values. Typical roles are `surface`, `plate`, `primary mark`, `secondary mark`, `text`, and `shadow`. The icon plate may use a stronger gradient than the outer banner, but both must remain within the source palette. Check the pair visually at full size and at 16–32 px.

## Motion

Animate the mark's construction or a meaningful accent. Use a shared loop with a readable hold. Include `prefers-reduced-motion: reduce` and verify that the animation stops. Test the animation in a browser by sampling more than one time in the loop. A CSS rule present in the file is not evidence that the artwork moves.

Use a different motion class for each meaningful part only when it improves the read. A small lift, slide, draw, pulse, or reveal can be enough. Avoid animating the entire plate or background.

## Wordmarks and typography

When a family has an established typeface, use it for every brand label in the family. Convert typography to paths for standalone SVG deliverables when font loading cannot be assumed. Keep copy layers separate from the mark so the icon remains reusable.

## README safety

Treat existing README text as product documentation. Read it before embedding assets and preserve it line-for-line unless the user asks for copy changes. Add or update only the asset embed block and links required by the logo task. When a README is absent, create a short brand-kit README from verified product facts and state its source.

## Presentation board

A useful board shows the active mark, its light/dark pair, monochrome mark, wordmark or lockup, and the direction options when the work is exploratory. Include a link to the SVG and PNG assets. Render the board to PNG and inspect it. The board is a review surface, so it should make contrast, scale, and theme differences obvious.

## Levidev family example

The Levidev Studio exploration kept the existing L made from two vertical bars and two horizontal bars. Three treatments were shown before selection. The selected treatment added rounded weight and a small layered shadow while preserving the four-bar silhouette. Light used paper, stone, and rose. Dark used a rose-derived plate and a separate dark stone banner surface. The result shipped static and animated icons, lockups, banners, platform exports, social cards, and a presentation board.

Study the included examples under `examples/levidev-family/` for board rhythm and theme comparison. They are reference artifacts only. Rebuild the geometry from the current repo's tokens and approved assets.

## Verify what ships

| Surface | Check on the actual output |
|---|---|
| Review gallery | Open from disk and use theme, playback, and selection controls. Decode the visible images after each switch. Check narrow and wide layouts and links after extracting any ZIP. |
| Motion | Observe visible geometry or paint changes at two or more meaningful times in a real browser, then repeat with reduced motion. A PNG export is a still. |
| Platform PNGs | Open the shipped files and compare pixel dimensions and color mode to the platform manifest. For example, an iOS marketing asset must be opaque RGB, and smaller slots must not inherit the source render's 1024-pixel dimensions. |
| README | Compare the pre-edit and post-edit text outside the requested embed. For an absent README, verify the new copy against product facts. |

When maintaining these checks, rerun them on the current assets first. Prove a changed check can fail on a scratch copy, for example by giving a platform slot the wrong size or using identical icon and banner gradient stops. Record coverage and gaps. These are bounded artifact and browser checks.

The studio case separated three stages: the first lab explored product metaphors and motion, the second compared A/B against the existing marks and kept legacy selections, and the kit catalog exported the selected variants. In the studio-only review, the layered four-bar L was selected, then recolored in the original palette. The final banner used separate plate and surface gradients after a visual review exposed the blending. Follow the target's own font rules. The portfolio used Lekuk with Fraunces support, while the studio lockup used Lekuk throughout.
