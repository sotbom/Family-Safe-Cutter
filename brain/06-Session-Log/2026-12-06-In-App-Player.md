---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: feature/in-app-player
tags: [session, player, preview, cuts]
---

# 2026-12-06 — In-app player with sound (B-27)

## Goal
Replace the B-15 external clip with a player in the app: video with sound and subtitles, keys to edit, a red overlay in cut sections, a larger preview.

## User decisions
- Engine: bundle mpv (not FFmpeg frames + Windows sound). See [[ADR-007-Bundle-mpv-For-In-App-Playback]].
- Keys: Space play/pause, F one frame forward, D one frame back, C cut start then cut end.
- Remove the B-15 PLAY AROUND CUT button and its clip code.

## Changes
- `assets/mpv.exe`: new, 123 MB, Git LFS. From `mpv-x86_64-20261204-git-97f1d50712.7z` (34.5 MB, GitHub release of `shinchiro/mpv-winbuild-cmake`). Only `mpv.exe` is used.
- `FamilySafeCutter.py`:
  - New section `PLAYER (B-27)`. See [[Player]].
  - The panel `[ 02 // FRAME PREVIEW ]` is now `[ 02 // PLAYER ]`, 400 or 480 px high (was 350). The window height fits the screen (`window_layout`).
  - PLAYHEAD text, key help line, `MPV` status, orange playhead on the timeline.
  - `request_preview` seeks the player when mpv runs. The PNG preview is the fallback.
  - `poll_ui_queue` runs every 30 ms (was 100 ms), for a smooth playhead.
  - B-15 code removed: constants, 6 methods, the button, the `clip_*` messages.
  - The protected export code did not change. `start_export` pauses the player.
- `tests/test_player.py`: new, 28 tests. `tests/test_cut_clip.py`: removed.
- `.github/workflows/release.yml`: checks `assets\mpv.exe` before and after PyInstaller.
- `README.md`: player, keys, mpv in requirements and project structure.
- `brain/`: [[Player]] (new), [[ADR-007-Bundle-mpv-For-In-App-Playback]] (new), [[Preview-System]], [[Threading-and-UI-Queue]], [[UI-Theme]], [[Code-Map]], [[FFmpeg-Discovery-and-Packaging]], [[Rules-and-Constraints]], [[PROC-005-Manual-Export-Test]], [[Backlog]], [[Current-State]], [[Glossary]].

## Tests
- [x] Syntax check — result: OK.
- [x] `python -m unittest` — result: 92 tests, 89 pass, 3 expected failures (known). After the follow-up: 94 tests.
- [x] Real player test (script, the real app window, bundled mpv, generated MKV with 2 audio streams and SRT subtitles): 21 of 21 checks pass. Space play/pause; seek; F/D one frame; 5 quick D = 5 frames back; 10 quick F = 10 frames forward; C, C adds the cut; red overlay on inside the cut and off after it, also during playback; Esc; double-click jump; a real mouse click on the video and then a real Space key press still controls the player (keyboard focus stays with the app); mpv stops at close.
- [x] Frame steps at 23.976 fps: exact frames (121, 128, 125, 124 from frame 120).
- [x] Screenshots: red overlay and subtitles show; the picture fits the frame at 125 % display scaling.
- [x] Fallback without mpv: MPV MISSING, PNG preview works, keys show "PLAYER OFFLINE".
- [ ] The user's test in the app with a real film — before the merge.
- [ ] Packaged exe — after the next release.

## Decisions
- [[ADR-007-Bundle-mpv-For-In-App-Playback]].
- D/F use an exact seek on the frame grid, not mpv `frame-back-step` (slow, drops quick presses).
- `--sid=1`: always show the first subtitle track.
- `__COMPAT_LAYER=DPIUNAWARE` for mpv: same display scaling as the Tk window.

## Problems
- At 125 % display scaling, mpv's picture was too big and moved. Cause: Tk is DPI unaware, mpv is DPI aware. Fix: the compatibility layer.
- With `--sid=auto`, subtitles did not show. Cause: this mpv version selects only tracks with the "default" flag. Fix: `--sid=1`.
- The first window height (980 px) was taller than a 1536 × 960 screen. Fix: `window_layout`.
- The test script without `mainloop` showed B-05 in the PNG fallback ("main thread is not in main loop"). With mpv, that call is now thread safe.

## Follow-up: export failed with "Cannot allocate memory"
The user's export failed. The error dialog showed many `[sost#0:N/srt] ... Cannot allocate memory` lines and `frame= 0`.

Verification:
- Reproduced with the real `export_video` on a generated 1080p MKV (2 audio, 20 SRT tracks). The same error occurred also with 1 SRT track.
- The exact FFmpeg command, run alone, showed the first error: `x264 [error]: malloc of size 7088704 failed`. The subtitle errors only follow it.
- The PC had 7.5 GB RAM and only 0.8–1.1 GB of free commit memory (of 30.5 GB). The largest process was `ElevocControlService` (4.2 GB).
- Measured peak memory of the export (Windows peak commit): preset medium 1,273 MB; preset ultrafast 703 MB; preset medium with 4 video threads 874 MB. When more memory was free, the same command passed.
- Conclusion: not a defect in the export code. The PC did not have enough free memory.

User decision: only "free the player memory during the export". No change to the export engine.

Change (commit `59f5eaf`): mpv closes when EXPORT starts and starts again after the export, paused at the same frame. See [[Player]] section 7.

Tests:
- [x] `python -m unittest`: 94 tests, 91 pass, 3 expected failures.
- [x] Real test (export, then cancel): mpv closes (286 MB freed, `MPV ● OFF (EXPORT)`), keys blocked, mpv starts again at 150.000 s paused, F works. 8 of 8 checks pass. The player test (21 checks) passes again.
- [ ] A full successful export with the restart: not possible on this PC at the time (free commit 0.76 GB, FFmpeg failed with `get_buffer() failed`). The restart uses the same `finished` message as the cancel test.

Problems:
- Three `mpv.exe` processes from Claude's own debug scripts (started 19:41–19:42, about 320 MB) stayed open. Claude could not close them (blocked by the auto-mode check). The user closes them in Task Manager.
- A test script without Tk `mainloop` fails in `export_video` with "main thread is not in main loop": `get_crf` reads a Tk variable from the worker thread. The real app runs `mainloop`, so this does not occur there. Same type as B-05.

## Next
- The user tests the player and merges the pull request.
- `CLAUDE.md` line about FFmpeg must change (the user pastes it).
- B-10: add the mpv license to the third-party notice.
