---
type: procedure
id: PROC-005
status: active
updated: 2026-12-06
tags: [procedure, test]
---

# PROC-005 — Manual export test

## Applicability
Do this test after each change and before each release.

## Test media
Use a short MKV (2–5 min) with: 2 audio streams, 1 SRT subtitle stream, 1 font attachment.
Keep test media outside the repository.

## Procedure
> [!caution] Do not use the only copy of a video. The export can replace the output file.

1. Start the app (source or exe).
2. Make sure that FFMPEG, FFPROBE and MPV show ONLINE.
3. Open the test video.
4. Make sure that the duration and the stream counts are correct.
5. Drag the START handle. Make sure that the preview changes.
6. Click the timeline. Press `→` 10 times. Make sure that the handle moves 1 s.
7. Press `Shift` + `→`. Make sure that the handle moves 1 s.
8. Add a cut near the start. Add a second cut in the middle.
9. Add a third cut that overlaps the second cut. Make sure that the two cuts merge.
10. Remove one cut. Add it again.
11. Player (B-27): press Space. Make sure that the video plays in the app with sound and subtitles. Press Space again to pause. Press F and D. Make sure that the picture moves one frame. Press C, play on, press C again. Make sure that a new cut shows in the list and on the timeline. Play through a cut. Make sure that the red overlay shows only inside the cut. Click a cut in the list. Make sure that the cut is highlighted on the timeline (yellow border) and that the player goes to the start of the cut. Double-click a cut. Make sure that the player goes to 3 s before it.
12. Before a video is loaded, make sure that EXPORT is gray and does nothing. After the load, make sure that it is green. Click EXPORT. Make sure that the button changes to a red CANCEL button. Make sure that the status shows `MPV ● OFF (EXPORT)` and the player shows "PLAYER IS OFF TO SAVE MEMORY". After the export, make sure that the player shows the same frame again.
13. Make sure that the progress bar and the ETA change.
14. Wait for the "EXPORT COMPLETE" window. Make sure that it shows the file, folder, size, length, removed time, tracks, quality and export time. Make sure that the button is a green EXPORT button again.
15. Click OPEN IN FOLDER. Make sure that Explorer opens the output folder and selects the new file (B-11).
16. Open the output video in a media player (for example VLC or MPV).
17. Make sure that the cut sections are not in the output.
18. Make sure that the audio is in sync on each audio stream.
19. Make sure that the subtitles are in sync after each cut.
20. Make sure that the subtitle font is correct (attachment).
21. Start a new export. Click the red CANCEL button during the export, then Yes.
22. Make sure that the app stops the export and deletes the partial output file. Make sure that no `ffmpeg.exe` process stays in Task Manager (B-03). Make sure that no EXPORT COMPLETE window opens, and that the button is a green EXPORT button again.
23. Close the app during an export. Make sure that no `ffmpeg.exe` process stays in Task Manager.

## Result
Write the result in the session log. See [[Session-Log]].
