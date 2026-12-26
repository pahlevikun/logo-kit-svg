# Verification and evidence

## Launch, doctor, drive, observe

The verifier is a short-lived CLI. It reads the supplied pack and manifest. An optional report is its only write. Use a separate data directory if you drive an editor.

```sh
python3 scripts/verify_release.py --doctor
python3 scripts/verify_release.py --root assets/daylight --manifest assets/daylight/manifest.example.json --report /tmp/store-release-evidence.json
```

The doctor prints the local FFmpeg and ffprobe versions or exits for missing tools. The sample command decodes the images and validates their actual slots. Every image requires a named set and profile. Group one locale, device position, orientation, and variant together. Use distinct sets for alternate decks.

Video rows may add integer frames and same_audio_as or same_video_as paths under the release root. These compare SHA-256 of demuxed media packets. Copies can match even if containers differ. The verifier does not evaluate bitrate targets, creative safe areas, SRT, UX, supported OS versions, or platform upload processing. Review those separately.

| Journey | How to drive | Observable proof |
| --- | --- | --- |
| Inspect a store pack | Doctor, verifier against actual slot rows, open report, compare manifest paths to gallery | Full decode, group coverage, filenames and hashes |
| Apply an audio-only change | Map the original video with stream copy and set the row's same_video_as | Same video packets and matching audio duration |
| Apply a visual-only change | Map the specified audio stream with copy and set same_audio_as | Exact approved audio packets and visible action timing |
| Review a UI interaction | Play the export and inspect outline, tap, state change and transition frames | Native controls respond and remain legible |
| Review artwork | Open the contact sheet, smallest and largest files, and platform crop tool | Focal art and controls stay inside the frame |

Keep evidence outside scratch. Stop only instances started for this task. Use /maintain-verification-skill when an app changes enough to invalidate its journey.

## Bounded exhaustive verification

**Property.** A Daylight foldable set must have legal sizes, an open square, an open 4:3, and a closed 10:16. Missing a display breaks the requested listing coverage.

```sh
python3 scripts/check_foldable_model.py
python3 scripts/check_foldable_model.py --mutate
```

The first passes. The second fails with a counterexample because it removes the outer-screen requirement from a copy of the real profile. The checker invokes check_group and allowed_size for every multiset of zero to nine screenshots drawn from one representative per allowed ratio plus an invalid ratio and undersized square. Order is irrelevant to that predicate. Video, intermediate boundaries, screenshot authenticity, and upload processing are outside the model. The tool is Python's standard-library enumerator.

Coverage maps to scripts/contracts.json (play-foldable), scripts/verify_release.py (allowed_size and check_group), and scripts/check_foldable_model.py (expected). The first reviewed revision is the commit introducing these files. Run both variants after changes to those functions or the profile. Record the new revision only after confirming that the model is still aligned. Use /maintain-formal-verification-skill for later changes.
