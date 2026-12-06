---
type: context
status: active
updated: 2026-12-06
tags: [glossary, ste]
---

# Glossary

Use each term with only this meaning. Do not use synonyms.

| Term | Meaning | Do not use |
|---|---|---|
| source video | The input file that the user opens. The app does not change it. | original, input clip |
| output video | The new file that the export writes. | result, render |
| cut | A time range (start, end) that the export removes. Stored in `self.cuts`. | clip, edit, removal |
| kept segment | A time range that the export keeps. From `calculate_kept_segments`. | part, chunk |
| handle | The START or END marker on the timeline. | cursor, pin |
| active handle | The handle that the arrow keys move. `self.active_handle`. | selected marker |
| timeline | The canvas that shows the duration, the cuts and the handles. | scrubber |
| preview | One PNG frame that FFmpeg makes at a time position. Since B-27, only when mpv is missing. | thumbnail |
| player | The mpv video area in `[ 02 // PLAYER ]`. It plays the source video with sound. See [[Player]]. | viewer, monitor |
| playhead | The player position. The orange line on the timeline. `self.player_position`. | cursor, scrubber |
| cut overlay | The transparent red box in the player when the playhead is inside a cut. | highlight, mask |
| export | The full FFmpeg operation that writes the output video. | render, encode job |
| retime | To change subtitle timestamps to match the output video. | resync, shift |
| attachment | A file inside an MKV, for example a font. | embedded file |
| stream | One audio, video, subtitle or attachment track in a file. | track |
| UI queue | `self.ui_queue`, the message queue from worker threads to the GUI. | event bus |
| CRF | The x264 quality value. Very High = 16, High = 18, Balanced = 20. | bitrate |
| Brain | This Obsidian vault in `brain/`. | wiki, notes |
