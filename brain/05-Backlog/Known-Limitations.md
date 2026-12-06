---
type: backlog
status: active
updated: 2026-12-06
tags: [limitations]
---

# Known Limitations

- Only SubRip (SRT) subtitles are retimed. The export skips other subtitle formats.
- The export always re-encodes: video libx264, audio AAC 320k. There is no stream copy.
- Only the first video stream is kept.
- Chapters are removed (`-map_chapters -1`).
- MP4/MOV output: subtitles become `mov_text` (plain text, no fonts), and attachments (fonts) are not kept. Use MKV output to keep them.
- The app runs on Windows only. It looks only for `ffmpeg.exe` and `ffprobe.exe`.
- The preview is one still frame. There is no playback.
- Cut precision is limited by the 0.1 s keyboard step and the mouse position (the trim filter itself is frame-accurate).

See [[Backlog]] for planned changes.
