# Release brief and output contract

Record one row per target slot before adapting an existing edit.

| Field | Decision |
| --- | --- |
| Product, release, and locale | Product name, approved copy, source UI language |
| Reference | User-supplied path, exact version, what to carry forward |
| Inputs | Icon, palette, fonts and terms, frame license, screen recording or PNG, sample data, audio stems, subtitles |
| Change scope | Edit kind, unchanged streams or files, new path or explicit replacement |
| Slot | Platform, placement, device, display, orientation, dimensions, count, video length |
| Claims | Feature demonstrated and evidence, including entitlement, prototype, and hardware caveats |
| Acceptance | Visual and listening tests, local validator profile, any console validation left |

A useful target layout:

```text
Store-Release/
  iOS/
    iPhone-Medium/
    iPhone-Duo/{Outer,Inner-Landscape,App-Preview,Illustrated}/
    iPad-13/{Screenshots,App-Preview,Illustrated}/
    Apple-Watch/{Ultra-4,Series-12,Series-9,Series-6,Series-3,Marketing}/
    App-Store-Creatives/
  Android/{Phone,foldable,tablet-7,tablet-10,desktop,Video,Illustrated}/
  index.html
  README.md
  manifest.json
  Source/
```

Add only requested slots. Leave an explicit gap in the handoff if a capture, supported orientation, or verified capability is missing. Keep source recordings, deployment state, unapproved alternates, and stores' upload credentials outside the upload folders. A PNG link should open the full-size artifact. A video link should open the exported file. A reproducible manifest ties each path to its profile and source.
