---
type: decision
id: ADR-016
status: accepted
updated: 2026-12-07
tags: [adr, export, metadata, subtitles]
---

# ADR-016 — Store the cut list in the export (file tag and sidecar)

## Context
The user wants to add a corrected `.srt` to a cut video later. The `.srt` is made for the original video. To move its times, the app must know the cuts of that export. Before 2.3, the cut list was lost after the export.

## Decision
- The cut record is JSON: `app`, `format` (1), `version`, `source` (file name only), `source_duration`, `cuts` (merged, in seconds). ASCII only.
- The export stores it as the global tag `FAMILY_SAFE_CUTS` (`-metadata`). For MP4/MOV it adds `-movflags +use_metadata_tags`, because the MP4 muxer drops unknown tags without it.
- After "EXPORT COMPLETE", the app also writes `<output>.fscuts.json` (the sidecar). A write error is not fatal. Since 4.0 the user can switch the sidecar off ([[ADR-022-Optional-Cut-List-File-And-Temp-Preview]]); the file tag is always written.
- Readers use the tag first, then the sidecar (`find_cut_record`).
- A new `format` number is necessary for a change that old readers cannot read.

The user selected "inside the file and a sidecar" and approved the change of the protected command on 2026-12-07.

## Consequences
- ADD SUBTITLE works when only one of the two is available (for example the video was renamed, so the sidecar is not found; or another program removed the tags).
- One more small file next to each export.
- Measured: the tag stays in MKV and MP4, also after a `-c copy` remux with `-map_metadata 0`.
- The full path of the source is not stored (privacy). Only the file name.
