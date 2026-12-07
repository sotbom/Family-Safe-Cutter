---
type: decision
id: ADR-017
status: accepted
updated: 2026-12-07
tags: [adr, subtitles, feature]
---

# ADR-017 — ADD SUBTITLE: retime with the export code, copy all streams

## Context
The user wants to put a corrected `.srt` (made for the original video) into a video that the app cut. The subtitle times must match the cuts. Encoding the video again is slow and lowers the quality. `retime_srt` is protected ([[ADR-001-Keep-V3-Export-Pipeline]]).

## Decision
- A `+ ADD SUBTITLE` button in the header opens a small panel. The work runs in a worker thread (`add_subtitle_worker`) with `ui_queue` messages.
- The cut list comes from the file tag or the sidecar ([[ADR-016-Store-Cut-List-In-Export]]).
- Retime: `cut_timeline(record)` makes a window-less object with `cuts` and `duration`. Its `retime_srt` is the unchanged export code. So the result is the same as in the export.
- Before the retime, `decode_srt_bytes` reads UTF-8 (BOM), UTF-16 (BOM), UTF-8 or Windows-1252. FFmpeg then cleans the text, as in the export.
- FFmpeg copies all streams (`-map 0 -c copy`) and adds one track (`srt` for MKV, `mov_text` for MP4/MOV) with the language and name from the panel. No video or audio encode.
- The output is a new file with the same file type (default `<video>-sub.<ext>`). The app never changes the cut video.

Decided with the user on 2026-12-07.

## Consequences
- Fast (seconds), no quality loss, all old tracks and fonts stay.
- Works only for videos exported by version 2.3 or later.
- One more file on disk (the user can delete the old video).
