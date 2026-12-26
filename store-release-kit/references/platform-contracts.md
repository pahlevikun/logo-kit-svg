# Platform contracts

This contract records the December 2026 Daylight targets. Confirm current platform specs and the requested app's enabled slots at the start of a release. [Apple screenshots](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/), [Apple previews](https://developer.apple.com/help/app-store-connect/reference/app-information/app-preview-specifications/), [Apple creatives](https://developer.apple.com/help/app-store-connect/reference/app-information/creative-assets-specifications/), [Play preview assets](https://support.google.com/googleplay/android-developer/answer/9866151?hl=en), [YouTube encoding](https://support.google.com/youtube/answer/1722171?hl=en).

## Apple

| Slot | Screenshot pixels | Preview pixels |
| --- | --- | --- |
| iPhone Dynamic Island medium | 1179 × 2556 or 1206 × 2622, and rotations | 886 × 1920 or 1920 × 886 |
| iPhone Duo outer | 1398 × 2034 or 2034 × 1398 | Apple lists the same two preview encodes as iPhone above |
| iPhone Duo inner | 2007 × 2853 or 2853 × 2007 | Same encoded sizes. Preserve the native layout with fitting or use a separate marketing edition |
| iPad 13-inch | 2064 × 2752 or 2048 × 2732, and rotations | 1200 × 1600 or 1600 × 1200 |
| Watch Ultra 4 / Series 12 | 422 × 514 / 416 × 496 | Use screenshots for the Watch listing |
| Watch Series 9 / 6 / 3 | 396 × 484 / 368 × 448 / 312 × 390 | A derived export proves size only |

Use opaque RGB images. Apple App Previews are 15–30 seconds. Default to progressive H.264 High, level up to 4.0, at 30 fps or below, 10–12 Mbps target, AAC stereo 256 kbps at 44.1 or 48 kHz, up to 500 MB. Put native app usage first in listing versions and disclose Plus or subscription features. Promotional frames, device unfolding, elaborate scenes, and a CTA go into a separately labeled marketing cut when needed. See [Apple’s capture guidance](https://developer.apple.com/app-store/app-previews/).

| Creative | Export | Keep focal art inside |
| --- | --- | --- |
| Universal | 5244 × 2950 PNG | x 1921, y 660, w 1402, h 962 |
| Header | 3840 × 1646 PNG | x 1097, y 493, w 1646, h 661 |
| Search results | 3840 × 2560 or 1920 × 1280 | x 836, y 765, w 2168, h 1030 at the larger size |

Supply one universal image or custom images for both placements when requested. Verify artwork cropping in App Store Connect. Keep Apple bezel licenses with their source and use Apple frames only for Apple products.

## Android and YouTube

- Feature graphic uses 1024 × 500. Use an opaque PNG or JPEG. The Play app icon has a separate 512 × 512, 32-bit PNG specification with alpha and a 1024 KB maximum. This image-pack verifier does not validate icons.
- Daylight phone exports use 1080 × 1920. The tablet and desktop sets use 16:9, at 1920 × 1080 (7-inch) and 2560 × 1440 (10-inch and desktop). For these slots the request specified 320–3840 px, 1080–7680 px, and 1080–7680 px per side, respectively. Use up to eight tablet screenshots and four to eight desktop screenshots. Use PNG/JPEG under 8 MB.
- Foldable pack uses 3–8 screenshots at 960–3840 px per side and up to 8 MB each. Include unfolded 1:1 and 4:3 plus folded 10:16 when the listing asks for these three. Other accepted ratios in the brief were 3:4, 16:10, 16:9, and 9:16. For Play foldable features and badging, use native captures and verify the required hardware profiles. Keep illustrated alternatives labeled.
- YouTube and Play films can share a 1920 × 1080 framing language. Deliver independent edits when their copy and audience differ. Play listing references the hosted YouTube URL under Play's rules. Check visibility, embedding, ads, and age settings at upload. Keep unsupported Apple-only features out of the Android cut.
- XR was out of scope in this case. Add it only for an explicit request and a verified XR build.
