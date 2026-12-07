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
4. FFmpeg writes one frame to `preview_dir()/preview.png`: `%LOCALAPPDATA%\Temp\FamilySafeCutter\preview` (`tempfile.gettempdir()`), not next to the video (since 4.0).
5. A helper thread waits for FFmpeg. Then it sends `("preview", path)` to the UI queue.
6. `show_preview` loads the PNG into a `tk.PhotoImage`.

## 2. FFmpeg command
```
ffmpeg -hide_banner -loglevel error -ss <t> -i <source> -frames:v 1 -vf scale=900:-2 -y preview.png
```
`-ss` before `-i` gives a fast seek.

## 3. Player (B-27)
Since B-27, the bundled mpv player shows the video in the preview area. See [[Player]].
- When mpv runs, `request_preview` seeks the player. It does not make a PNG.
- The PNG frame preview above is the fallback. It runs only when `assets/mpv.exe` is missing or mpv fails.
- The B-15 "PLAY AROUND CUT" clip is removed. The player replaces it.

## 4. Notes
- The 300 ms delay prevents a new FFmpeg process for each mouse movement.
- The close handler in `main()` deletes `%LOCALAPPDATA%\Temp\FamilySafeCutter`. B-04 is done. With mpv, the app does not make this folder. Folders `.family_safe_preview` from versions before 4.0 stay beside old videos; the user can delete them.
- `probe_media` calls `request_preview(0)` from a worker thread. See [[Backlog]] item B-05. With mpv, this call only puts a seek command into a queue (thread safe). Without mpv, it calls `root.after` from the worker.
