---
name: store-release-kit
description: "Build, revise, and verify App Store, Google Play, and YouTube release assets from existing brand art and native app captures. Use for app previews, promo videos, voice-over swaps, device-specific screenshot decks, iPhone Duo, tablets, Watch, Android foldables, store headers, search creatives, and consolidating a release folder. Pure SVG identity and README banners belong to logo-kit-svg."
---

# Store release kit

Turn a product's existing identity and real app screens into a coherent campaign with device-specific proofs and a documented upload pack. The Wellness Log Daylight case records working examples and the corrections that shaped them.

## 1. Inventory and agree on the target

- Read the user's latest direction, prior accepted revisions, and local project notes. Resolve file URLs as local paths. Identify the exact source edit, soundtrack, capture, brand art, language, and destination for each requested deliverable. When asked to consolidate a prior session, keep decisions, evidence, and open gaps in the case record.
- Select the requested slots in [platform contracts](references/platform-contracts.md). Verify current store requirements against the store's own documentation and the user's console before claiming upload readiness.
- Fill [the brief](references/release-brief.md) with input provenance, target dimensions, approved changes, and quality checks. Distinguish a store listing preview, a promotional film, a screenshot, and a creative placement. State any material assumptions. Ask only for information unavailable from authorized inputs.
- For revisions, preserve approved tracks, frames, copy, editability, and files outside scope. Write new versions separately by default. If the user authorizes replacing the named file, verify the new file first and keep a recoverable copy of the previous version.

## 2. Capture, design, and produce

- **Screenshot decks and store artwork:** follow [capture and screenshot workflow](references/screenshots.md). Match the chosen campaign across devices. Show native layouts with useful sample data. Preserve the UI proportions and all relevant controls. Reuse the user's App Store Screenshots or StoreShots projects when present.
- **Preview video, trailer, or audio revision:** follow [motion and audio workflow](references/motion-audio.md). Storyboard the target device before rendering. Keep text clear during muted playback. Use a short conversational narration, UI actions synchronized with the result, and a soundtrack matched to the approved reference. Keep native listing footage and framed marketing editions labeled by their intended use.
- **End-to-end example:** read [the Wellness Log case](references/daylight-case.md) and inspect the [sample index](references/samples.md). Local paths in that case describe the source project and are optional inputs. Use the project's licensed fonts, artwork, recordings, and mockup frames.

## 3. Verify the real deliverables

- Run the CLI doctor and package verifier described in [verification](references/verification.md). Inspect a contact sheet at thumbnail scale and at full size. Check opening and closing, transition midpoint, tap frame, resulting state, device cutouts, poster crop, subtitle timing, and playback after muxing.
- Check dimensions, ratios, count, nontransparent screenshot files, codec, sampling, channels, frame cadence, duration, and full decode. For audio-only or visual-only revisions compare preserved streams. The local verifier checks media files. Store acceptance, actual device behavior, and visual or listening review require their own evidence.
- When changing contract or validation logic, run the bounded exhaustive checks and their broken variant from [verification](references/verification.md). Review [evaluation cases](evals/) when changing routing or deliverable behavior.

## 4. Hand off

Provide one release directory, platform and slot folders, downloadable assets, a working local gallery when helpful, and a machine-readable manifest. State which assets are native, simulator, derived, concept, or promotional, with outstanding verification beside the affected slot. Keep publishing separate and use the user's explicit authorization for any upload.

Bundled helpers use Python 3.9+, FFmpeg and ffprobe where indicated. The reference case includes optional local capture, editor, Canvas, and packaging code.
