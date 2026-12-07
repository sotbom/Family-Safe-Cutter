---
type: decision
id: ADR-018
status: accepted
updated: 2026-12-07
tags: [adr, subtitles, export]
---

# ADR-018 — Skip a subtitle track that has no text after the cuts

## Context
The user's export of Arcane S01E01 failed: "Invalid data found when processing input" for `subtitle_000_retimed.srt` (B-44). The first track (English, not SDH) starts at 4:37. When the kept parts have no line of a track, `retime_srt` writes an empty file. FFmpeg cannot read an empty `.srt`, so the whole export stops. Version 2.2 had the same defect.
The fix changes the protected `prepare_subtitles` ([[ADR-001-Keep-V3-Export-Pipeline]]).

## Decision
- After the retime, `prepare_subtitles` checks the file with `srt_file_has_cues`. If it has no timing line, the app does not add the track to the export.
- The app sends the status `Subtitle N (<language>) has no text after the cuts - skipped`.
- The other tracks keep their order, names and default marks ([[ADR-015-Keep-Subtitle-Track-Names]]).

The user selected "skip it" on 2026-12-07. The other option was an empty track with one invisible line.

## Consequences
- The export does not fail on short or special cut lists.
- The output can have fewer subtitle tracks than the source. If the skipped track was the default track, the output has no default subtitle track. The player then selects a track itself.
- The status note is visible only for a short time (the next status replaces it).
