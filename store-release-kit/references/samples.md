# Daylight sample index

The case study linked from SKILL.md explains the creative decisions. These examples use Wellness Log demo data. The audio masters, reference trailers, app builds, installed tool dependencies, and session logs stay in their source project. The clip here is silent.

| Input or expected output | Sample |
| --- | --- |
| Campaign style anchor | [iPhone Medium hero](../assets/daylight/iphone-medium-today.png) |
| Foldable art direction | [Duo outer](../assets/daylight/duo-outer-today.png) and [Duo inner](../assets/daylight/duo-inner-today.png) |
| Tablet and wearable | [iPad trends](../assets/daylight/ipad-trends.png) and [Ultra Watch capture](../assets/daylight/watch-ultra.png), and [Watch Series 12 capture](../assets/daylight/watch-series-12.png) |
| Store creative | [Universal](../assets/daylight/apple-universal.png), [Header](../assets/daylight/apple-header.png), [Search](../assets/daylight/apple-search.png), and [Play feature graphic](../assets/daylight/play-feature.png) |
| Illustrated Android | [Phone](../assets/daylight/play-phone.png), [tablet 7](../assets/daylight/play-tablet-7.png), [tablet 10](../assets/daylight/play-tablet-10.png), and [desktop](../assets/daylight/play-desktop.png) |
| Native foldable inputs | [Open square](../assets/daylight/foldable-open-square.png), [open 4:3](../assets/daylight/foldable-open-four-three.png), and [closed 10:16](../assets/daylight/foldable-closed.png) |
| Motion output | [iPhone storyboard](../assets/daylight/portrait-storyboard.jpg), [Duo storyboard](../assets/daylight/duo-storyboard.jpg), and [silent Duo opening](../assets/daylight/duo-opening-silent.mp4) |
| YouTube deliverable | [Closing scene thumbnail](../assets/daylight/youtube-thumbnail.jpg) |
| Input contract | [Runnable manifest example](../assets/daylight/manifest.example.json) |

## Reference code

The [source layout](../assets/daylight/source-layout/) preserves the campaign scripts and their relative paths in the original asset workspace. They require the original source inputs or equivalents supplied by the user. The standalone verifier runs independently.

- **Daylight/Source** contains Canvas and landscape rendering, phone rotation, reusable artwork, VO retiming and mixing, Android planning, editor seeding and gallery verification.
- **Daylight/Source/Portrait** contains portrait rendering, red tap rings, capsule rise, shot mapping, organic masks and frame counts. Replay with equivalent iOS recordings, brand art and fonts under Art, browser dependencies, and the approved audio master.
- **Store-Release/Source** contains the simulator capture helper, screenshot and creative exports, iPad compilation, device films, themed decks, editor integration, index and media QA. Capture requires a matching build, target simulator, and active display. The Watch promo uses the original project's score when the user provides it.

Review project-specific paths, scripts that refresh editor state, and flags before reusing the case code.

### Source file inventory

**Daylight/Source**

- [artwork.cjs](../assets/daylight/source-layout/Daylight/Source/artwork.cjs)
- [check.cjs](../assets/daylight/source-layout/Daylight/Source/check.cjs)
- [editors.cjs](../assets/daylight/source-layout/Daylight/Source/editors.cjs)
- [motion.html](../assets/daylight/source-layout/Daylight/Source/motion.html)
- [phone-motion.html](../assets/daylight/source-layout/Daylight/Source/phone-motion.html)
- [phone-render.cjs](../assets/daylight/source-layout/Daylight/Source/phone-render.cjs)
- [plan.cjs](../assets/daylight/source-layout/Daylight/Source/plan.cjs)
- [render.cjs](../assets/daylight/source-layout/Daylight/Source/render.cjs)
- [review.cjs](../assets/daylight/source-layout/Daylight/Source/review.cjs)
- [sound.py](../assets/daylight/source-layout/Daylight/Source/sound.py)
- [voice-edit.py](../assets/daylight/source-layout/Daylight/Source/voice-edit.py)

**Daylight/Source/Portrait**

- [portrait.js](../assets/daylight/source-layout/Daylight/Source/Portrait/portrait.js)
- [render.cjs](../assets/daylight/source-layout/Daylight/Source/Portrait/render.cjs)
- [scenes.cjs](../assets/daylight/source-layout/Daylight/Source/Portrait/scenes.cjs)

**Store-Release/Source**

- [capture-ios.sh](../assets/daylight/source-layout/Store-Release/Source/capture-ios.sh)
- [creative.cjs](../assets/daylight/source-layout/Store-Release/Source/creative.cjs)
- [device-film.js](../assets/daylight/source-layout/Store-Release/Source/device-film.js)
- [device-films.cjs](../assets/daylight/source-layout/Store-Release/Source/device-films.cjs)
- [index.cjs](../assets/daylight/source-layout/Store-Release/Source/index.cjs)
- [ipad-preview.py](../assets/daylight/source-layout/Store-Release/Source/ipad-preview.py)
- [screens.cjs](../assets/daylight/source-layout/Store-Release/Source/screens.cjs)
- [seed-editors.cjs](../assets/daylight/source-layout/Store-Release/Source/seed-editors.cjs)
- [themed-screen.js](../assets/daylight/source-layout/Store-Release/Source/themed-screen.js)
- [themed-screens.cjs](../assets/daylight/source-layout/Store-Release/Source/themed-screens.cjs)
- [verify-device-films.cjs](../assets/daylight/source-layout/Store-Release/Source/verify-device-films.cjs)
- [verify.cjs](../assets/daylight/source-layout/Store-Release/Source/verify.cjs)

The [media profiles](../scripts/contracts.json) drive the CLI and bounded check. The [agent interface](../agents/openai.yaml) sets the Codex display name.
