---
type: context
status: active
updated: 2026-12-06
tags: [state]
---

# Current State

> [!note] Update this note at the end of each work session.

## 1. Version
- Version: `1.1` (`APP_VERSION` in `FamilySafeCutter.py`). The window title (`APP_TITLE`) and the header label show `V1.1`.
- Branch for development: `main`. Each task uses its own branch and pull request ([[ADR-005-Branch-And-PR-Per-Task]]). Claude cloud sessions use `claude/...` branches.
- Open branch: `feature/in-app-player` (B-27, waits for the user's test, publish and merge). B-11 and B-15 are merged (pull request #7).
- Releases: tags `v*` start the Windows build.

## 2. What works (confirmed by the user)
- [x] Open video and probe streams.
- [x] Frame preview with 300 ms debounce (now the fallback when mpv is missing).
- [x] Timeline with START and END handles (mouse and keyboard).
- [x] Multiple cuts, merge of overlapping cuts, remove and clear.
- [x] Export with libx264 + AAC 320k, all audio streams.
- [x] SRT subtitle retiming.
- [x] MKV attachments copied.
- [x] MP4/MOV output with subtitles (`mov_text`), fonts skipped (B-02, merged in pull request #5).
- [x] Progress bar, elapsed time, ETA.
- [x] Cancel export stops FFmpeg and deletes the partial file (B-03, merged in pull request #6).
- [x] OPEN FOLDER button after export (B-11, merged in pull request #7).
- [ ] In-app player with sound and subtitles, keys Space / D / F / C / Esc / S, red cut overlay (B-27) — 21 real player checks pass with the bundled mpv. Waits for the user's test in the app. It replaces PLAY AROUND CUT (B-15).
- [x] Windows exe built by GitHub Actions, FFmpeg bundled, no console window.

## 3. Automatic tests
- Unit tests in `tests/` check `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `is_mp4_family_output`, `terminate_process`, `explorer_select_command`, the player helpers (B-27) and the version value.
- Run them with `python -m unittest -v`. See [[PROC-002-Run-From-Source]] and [[ADR-006-Standard-Library-Unittest]].
- Result on 2026-12-06: 94 tests, 91 pass, 3 expected failures. The expected failures show the possible defect B-22 and the closed limits B-23 and B-24 (see [[Backlog]]).

## 4. Not yet verified
- CANCEL in the packaged exe. The test used `pythonw.exe` (no console, like the exe), not the exe itself. Check it after the next release.
- OPEN FOLDER (B-11): the Explorer window was not opened in an automatic test. The user does this test.
- Player (B-27): mpv closes during an export and starts again after it. Tested with a cancelled export, not with a full successful export (the PC had too little free memory).
- Player (B-27): tested with generated videos, not with a real film. Not tested at 100 % or 150 % display scaling (only 125 %). Not tested in the packaged exe.

## 5. Recent changes
| Date | Change | Note |
|---|---|---|
| 2026-12-06 | B-27: the user's export failed: the PC ran out of memory (about 1 GB free, export needs about 1.3 GB). Now the player closes during the export to free its memory. | [[2026-12-06-In-App-Player]] |
| 2026-12-06 | B-27: in-app player (bundled mpv) with sound and subtitles, larger, keys Space / D / F / C, red overlay in cuts, playhead on the timeline. B-15 clip removed. | [[2026-12-06-In-App-Player]] |
| 2026-12-06 | B-15: `▶ PLAY AROUND CUT` makes a short clip (3 s before and after the selected cut) and opens it in the default media player, with sound. | [[2026-12-06-Cut-Clip-Preview]] |
| 2026-12-06 | B-11: OPEN FOLDER button in the status bar. After "EXPORT COMPLETE", it opens Explorer and selects the new file. | [[2026-12-06-Open-Output-Folder]] |
| 2026-12-06 | B-03 confirmed and fixed: CANCEL now kills FFmpeg and waits, so the partial file is deleted. Before, FFmpeg continued when the app had a console. | [[2026-12-06-Cancel-Export]] |
| 2026-12-06 | B-02 confirmed and fixed: MP4/MOV export failed with subtitles or fonts. Now `mov_text` subtitles, fonts skipped for MP4/MOV. MKV does not change. | [[2026-12-06-MP4-Subtitles]] |
| 2026-12-06 | One version value `APP_VERSION` (B-21). The header label shows `V1.1`, not `V4.0`. | [[2026-12-06-Version-Label]] |
| 2026-12-06 | Unit tests added (B-08), `unittest` from the standard library. README has a "Running the tests" section. Found: B-22 (to-verify). B-23 and B-24 closed: FFmpeg cleans the SRT first, so the app cannot reach them. | [[2026-12-06-Unit-Tests]] |
| 2026-12-06 | README refreshed (B-01): bundled FFmpeg, correct file name, release download. Work method decided: [[ADR-005-Branch-And-PR-Per-Task]]. | [[2026-12-06-README-Refresh]] |
| 2026-12-06 | Project Brain and `CLAUDE.md` added. Old handoff moved to `07-Reference`. | [[2026-12-06-Brain-Setup]] |
| before | Icon added, pipeline updated, file name and title bar updated. | git log |

## 6. Next step
- The user tests the player and merges the `feature/in-app-player` pull request.
- The user changes the FFmpeg line in `CLAUDE.md` (mpv is bundled now).
- B-10: third-party notice for FFmpeg and mpv.
- Later: verify defects B-04 (preview folder stays) and B-05 (Tk call from a worker thread).
