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

## 3. Notes
- The 300 ms delay prevents a new FFmpeg process for each mouse movement.
- The app does not delete the `.family_safe_preview` folder. See [[Backlog]] item B-04.
- `probe_media` calls `request_preview(0)` from a worker thread. See [[Backlog]] item B-05.
