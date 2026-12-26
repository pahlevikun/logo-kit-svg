# Case study: Wellness Log Daylight

This case distills the campaign conversation, accepted artifacts, observed regressions, and fixes. Product copy, dimensions, and artwork are case-specific examples. Preserve the user's active project and theme when applying the workflow elsewhere.

| Request or correction | Input and process | Shipped result or remaining caveat |
| --- | --- | --- |
| Read prior logo work and preserve the Levidev mark | Brand catalog, chosen option B, original colors, two vertical plus two horizontal bars, Lekuk, separate light/dark gradients | Existing logo-kit-svg retains identity workflows. Studio charcoal can tint instead of going black. Test mark/plate contrast, gradient presence, and wordmark legibility per theme. Preserve README prose when updating embeds. |
| Make the wellness promo joyous and immersive | Reference the user's old promo, local Brand Lab meadow and motion, and supplied examples for visual pacing | Fullscreen 1920 × 1080 YouTube and Play cuts, 36 and 30 seconds, with original artwork, real UI examples, brand cover, subtitle and reusable illustrations. Previous versions remained separate. |
| Improve hard-to-understand VO | Shorten whole sentences, edit the supplied English recording, give spaces between thoughts, duck music, keep tone warm | Roughly 30% fewer words. Sound failed authentication in this run. The revised VO reused the recording and disclosed it. |
| Put a rotating phone in opening and closing | Reuse Today capture inside a phone and hold the settled front view | Motion added to revised widescreen edits. Download CTA appears in YouTube and is omitted in Play. |
| Make the App Store cut follow the old branded promo | Old portrait composition, latest approved audio, native iOS staging recordings, title per feature | 886 × 1920 30-second branded iPhone MP4 with matching AAC packets; a native-footage App Preview remains separate. User later requested replacing the specified original, so it was archived before installation. |
| Add tap and morph polish | Real simulator actions, red outline before tap, ripple on press, ascending capsules, organic scene mask | Marked Taken, Add 250 ml, and mood. Removed the simulator return label beside one native Dynamic Island. Contact sheets captured before, during, and after the action. |
| Rebuild large-screen assets | Native Android staging viewport captures with example data | Five slides each for foldable, tablet 7-inch, tablet 10-inch, desktop. Required three foldable ratios, no cut-off centered portrait shell. Raw uploads and illustrated gallery have separate folders. Prior emulator run showed duplicated Wi-Fi glyphs after resize, so recapture and review status chrome. |
| Add Apple devices, Header, and Search | iPhone Medium reference, real Duo outer and inner landscape, iPad 13, Watch Ultra 4 and Series 12, licensed art templates | Device screenshots, iPad native-footage preview, Apple creative trio, Watch sizes, Play feature graphic, and a unified release folder. Legacy Watch sizes were derived. Inactive Duo display first returned black. Select open pose and confirm app content. |
| Make device versions immersive and match iPhone Medium | Approve one visual language, use actual UI for each device, shape scenes around visible advantages | Four dedicated marketing cuts (Duo, iPad, Watch, foldable) plus 37 matching illustrations. Remove the split seam when Duo finishes opening. Local manifest covered 108 assets. Store upload and physical hardware certification were still separate. |

### Input map

- Brand Lab campaign supplied the meadow, flowers, green layers, sprout, and title rhythm. External sample links are references for composition and timing.
- The active project stored original portraits under `Video/`, the landscape campaign in `Daylight/`, later edits in `Daylight/Voice-Edit/` and `Daylight/App-Store/`, and per-slot exports in `Store-Release/`.
- Capture builds need locale, demo state, Plus status when showing those features, and exact simulator IDs. Never copy identifiers, user home paths, personal logs, raw transcripts, credentials, or local cache files into a public skill.
- Earlier session work around README/25-logo publishing and the Levidev mark feeds the identity boundary. It is outside this skill's execution scope. Earlier site i18n or deployment requests did not grant publishing authorization for this media workflow.

### Known checks

- Inspect the video at transition midpoints and confirm every planned feature actually appears. A prior iPad edit encoded only 743 video frames over a 30-second audio track. The corrected implementation asserts each segment's frame count before concatenation, then verifies the final count.
- Normalize variable-frame-rate simctl before exact cuts. Inspect footage beyond launch and before return to Home. Direct seeks into VFR recordings once selected the wrong closing screen.
- Do not accept `yuvj420p` just because `-pix_fmt yuv420p` was specified. Normalize to TV-range BT.709, probe the result, and decode it.
- Foldable 1:1/4:3/10:16 represent actual layouts at their intended display sizes. They are separate from illustrations that may be better suited for marketing.
- A local pack can pass metadata without passing App Store Connect processing. Report both states.

- The forward audit exposed two remaining product-asset checks. Several wide views render scroll content behind the floating bottom navigation, so inspect controls at rest and scrolled. An RGB app icon can open normally yet miss Play's alpha-channel export requirement. Device-specific upload validation remains separate from both checks.
