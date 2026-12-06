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
- Open branches: `feature/open-output-folder` (B-11) and `feature/cut-clip-preview` (B-15, made from the B-11 branch). Both wait for the user's test. Merge B-11 first. `fix/cancel-export` is merged (pull request #6).
- Releases: tags `v*` start the Windows build.

## 2. What works (confirmed by the user)
- [x] Open video and probe streams.
- [x] Frame preview with 300 ms debounce.
- [x] Timeline with START and END handles (mouse and keyboard).
- [x] Multiple cuts, merge of overlapping cuts, remove and clear.
- [x] Export with libx264 + AAC 320k, all audio streams.
- [x] SRT subtitle retiming.
- [x] MKV attachments copied.
- [x] MP4/MOV output with subtitles (`mov_text`), fonts skipped (B-02, merged in pull request #5).
- [x] Progress bar, elapsed time, ETA.
- [x] Cancel export stops FFmpeg and deletes the partial file (B-03, merged in pull request #6).
- [ ] OPEN FOLDER button after export (B-11) — unit tests and a window test pass. Waits for the user's test in the app.
- [ ] PLAY AROUND CUT (B-15) — unit tests pass. The bundled FFmpeg made correct clips (with and without audio) in a test. Waits for the user's test in the app.
- [x] Windows exe built by GitHub Actions, FFmpeg bundled, no console window.

## 3. Automatic tests
- Unit tests in `tests/` check `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `is_mp4_family_output`, `terminate_process`, `explorer_select_command`, `cut_clip_range`, `build_cut_clip_command` and the version value.
- Run them with `python -m unittest -v`. See [[PROC-002-Run-From-Source]] and [[ADR-006-Standard-Library-Unittest]].
- Result on 2026-12-06: 79 tests, 76 pass, 3 expected failures. The expected failures show the possible defect B-22 and the closed limits B-23 and B-24 (see [[Backlog]]).

## 4. Not yet verified
- CANCEL in the packaged exe. The test used `pythonw.exe` (no console, like the exe), not the exe itself. Check it after the next release.
- OPEN FOLDER (B-11): the Explorer window was not opened in an automatic test. The user does this test.
- PLAY AROUND CUT (B-15): the media player was not opened in an automatic test. A clip that is open in a player when the app closes stays in `%TEMP%\FamilySafeCutter-clips` until the next clip.

## 5. Recent changes
| Date | Change | Note |
|---|---|---|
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
- The user tests OPEN FOLDER and merges the `feature/open-output-folder` pull request first.
- Then the user tests PLAY AROUND CUT and merges the `feature/cut-clip-preview` pull request.
- Later: verify defects B-04 (preview folder stays) and B-05 (Tk call from a worker thread).
