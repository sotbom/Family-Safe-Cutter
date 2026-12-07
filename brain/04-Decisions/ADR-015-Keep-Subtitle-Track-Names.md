---
type: decision
id: ADR-015
status: accepted
updated: 2026-12-07
tags: [adr, subtitles, export, metadata]
---

# ADR-015 — Keep the language, name and default mark of each subtitle track

## Context
The export wrote all subtitle tracks with the language `und` and no name (B-06). Example: Arcane S01E01 has 33 SubRip tracks (eng, eng "SDH", ara, cze …). After the export, a player could not tell English from English SDH or from other languages. So it could select a different track.
The fix changes the protected export command ([[ADR-001-Keep-V3-Export-Pipeline]]).

## Decision
- The export keeps all SubRip tracks.
- `subtitle_metadata_args` adds `-metadata:s:s:N language=…`, `title=…` (only if present) and `-disposition:s:N` from each source stream. For MP4/MOV it also sets `handler_name` to the title.
- `export_video` only appends these options after `-c:s`. All `-i` inputs stay first.
- The tags are set one by one. The app does not copy all stream tags from the source, because MKV statistics tags (`DURATION`, `NUMBER_OF_FRAMES`) are wrong after a cut.

The user approved this exact change of the protected command on 2026-12-07.

## Consequences
- The player subtitle menu shows real names and languages.
- A player selects the default track of the source.
- No track selection in the app. All 33 tracks stay (also in a small file). A selection can be a later idea.
