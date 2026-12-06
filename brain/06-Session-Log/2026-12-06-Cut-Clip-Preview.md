---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: feature/cut-clip-preview
tags: [session, preview, cuts]
---

# 2026-12-06 — PLAY AROUND CUT (B-15)

## Goal
Let the user check a cut with sound before the export (backlog B-15).

## User decisions
- The clip shows the original video. The cut is not removed.
- 3 s before the cut start to 3 s after the cut end.
- A `▶ PLAY AROUND CUT` button in `[ 04 // CUTS ]`. A double-click on a cut does the same.

## Why a clip in a media player
The app uses Tkinter only and cannot play sound. `assets/` has no `ffplay.exe`. So FFmpeg makes a short MP4 clip, and `os.startfile` opens it in the default Windows media player.

## Changes
- `FamilySafeCutter.py`:
  - New constants `CUT_CLIP_PADDING = 3.0` and `CUT_CLIP_FOLDER`.
  - New state `clip_process`, `clip_worker`.
  - New section `CUT CLIP (B-15)`: `cut_clip_range`, `build_cut_clip_command`, `get_clip_dir`, `cleanup_cut_clips`, `play_selected_cut`, `render_cut_clip`.
  - New button and double-click binding in the CUTS panel.
  - `poll_ui_queue`: new messages `clip_ready` and `clip_error`.
  - `main()` close handler: stops the clip FFmpeg and deletes old clips.
  - The protected export code did not change. The clip uses its own small FFmpeg command.
- `tests/test_cut_clip.py`: new. 15 tests for `cut_clip_range` and `build_cut_clip_command`.
- `brain/`: [[Preview-System]] (section 3), [[Threading-and-UI-Queue]], [[UI-Theme]], [[Code-Map]], [[PROC-005-Manual-Export-Test]] (step 11), [[Backlog]], [[Current-State]].

## Tests
- [x] Syntax check — result: OK.
- [x] `python -m unittest` — result: 79 tests, 76 pass, 3 expected failures (known).
- [x] Real FFmpeg test (scratchpad, not in the repository). The app's `render_cut_clip` with the bundled FFmpeg:
  - 1080p MKV with 2 audio streams, cut 5–9 s: clip 10.0 s, H.264 1280×720 + AAC.
  - Cut 1–2 s: clip starts at 0 (clamp), 5.0 s.
  - MP4 without audio, cut 17–19.5 s: clip ends at the video end (clamp), 6.0 s, video only.
  - After `cleanup_cut_clips`, the temp folder is gone.
- [x] Window test (script): the messages "NO CUTS" and "SELECT A CUT" show. During the clip, the button is disabled. After `clip_ready`, the button is enabled and `os.startfile` gets the clip path. A missing input file gives the `clip_error` dialog with the FFmpeg text.
- [ ] The real media player opens and plays the clip with sound — the user does this before the merge.

## Decisions
- No ADR. Small decisions:
  - Clips go to `%TEMP%\FamilySafeCutter-clips`, not beside the video. This does not make backlog B-04 worse.
  - Each clip has a new name (`cut-clip-<time>.mp4`). The media player can keep the last clip locked, so the same name could fail.
  - Only the first audio stream, no subtitles. Fast settings (`ultrafast`, maximum 1280 px wide): the clip is only for a check.
  - No clip during an export.

## Problems
- none.
- Note: a clip that is open in a player when the app closes stays in `%TEMP%` until the next clip.

## Next
- The user merges B-11 first, then tests and merges B-15.
- New idea B-26: an option to remove the cut in the clip (hear the join).
