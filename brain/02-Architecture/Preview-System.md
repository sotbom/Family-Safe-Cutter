---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, preview]
---

# Preview System

## 1. Sequence
1. A handle moves. The code calls `request_preview(seconds)`.
2. `request_preview` cancels the last scheduled job. It schedules a new job after 300 ms.
3. `generate_preview` kills the last preview process if it runs.
4. FFmpeg writes one frame to `<video folder>/.family_safe_preview/preview.png`.
5. A helper thread waits for FFmpeg. Then it sends `("preview", path)` to the UI queue.
6. `show_preview` loads the PNG into a `tk.PhotoImage`.

## 2. FFmpeg command
```
ffmpeg -hide_banner -loglevel error -ss <t> -i <source> -frames:v 1 -vf scale=900:-2 -y preview.png
```
`-ss` before `-i` gives a fast seek.

## 3. Cut clip with audio (PLAY AROUND CUT, B-15)
The frame preview has no sound. To check a cut with sound, the user selects a cut in the list and clicks `▶ PLAY AROUND CUT` (or double-clicks the cut).
1. `play_selected_cut` gets the clip times from `cut_clip_range`: 3 s (`CUT_CLIP_PADDING`) before the cut start to 3 s after the cut end, inside 0 and the duration.
2. The clip shows the **original** video. The cut is not removed, and other cuts are not removed.
3. A worker thread (`render_cut_clip`) runs FFmpeg. It writes `%TEMP%\FamilySafeCutter-clips\cut-clip-<time>.mp4`.
4. The worker sends `clip_ready` or `clip_error`. On `clip_ready`, `os.startfile` opens the clip in the default media player.
5. `cleanup_cut_clips` deletes old clips before each new clip and when the app closes. A clip that is open in a player is locked. The app skips it and deletes it the next time.

Command (`build_cut_clip_command`):
```
ffmpeg -hide_banner -loglevel error -ss <clip start> -i <source> -t <length> -map 0:v:0 -map 0:<first audio> -c:a aac -b:a 192k -sn -dn -vf scale='min(1280,iw)':-2 -c:v libx264 -preset ultrafast -crf 23 -pix_fmt yuv420p -movflags +faststart -y clip.mp4
```
- Without audio streams, `-an` replaces the audio options.
- Only the first audio stream. No subtitles.
- The app cannot play audio itself (Tkinter only, no `ffplay.exe`). The default media player plays the clip.

## 4. Notes
- The 300 ms delay prevents a new FFmpeg process for each mouse movement.
- The app does not delete the `.family_safe_preview` folder. See [[Backlog]] item B-04.
- `probe_media` calls `request_preview(0)` from a worker thread. See [[Backlog]] item B-05.
