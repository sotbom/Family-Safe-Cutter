---
type: context
status: active
updated: 2026-12-06
tags: [state]
---

# Current State

> [!note] Update this note at the end of each work session.

## 1. Version
- Version: `2.0` on branch `ci/build-workflow` (`APP_VERSION` in `FamilySafeCutter.py`). The window title (`APP_TITLE`) and the header label show `V2.0`. The last release is `v1.1` (2026-10-03). Release `v2.0` waits for the merge and the tag.
- Branch for development: `main`. Each task uses its own branch and pull request ([[ADR-005-Branch-And-PR-Per-Task]]). Claude cloud sessions use `claude/...` branches.
- Open branch: `ci/build-workflow` (`build.yml`, version 2.0, B-10). Waits for the user to publish, merge and push the tag `v2.0`. B-27 is merged (pull request #8).
- Builds: `build.yml` runs tests and a test build on each pull request and push to `main`. A tag `v*` starts `release.yml`, which reuses `build.yml` and makes the GitHub Release ([[ADR-008-Build-Workflow-For-Each-Change]]).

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
- [x] In-app player with sound and subtitles, keys Space / D / F / C / Esc / S, red cut overlay (B-27). Merged in pull request #8. It replaces PLAY AROUND CUT (B-15).
- [x] Windows exe built by GitHub Actions, FFmpeg bundled, no console window (releases v1.0 and v1.1).
- [ ] `build.yml` (tests + test build for each change) and the new `release.yml` — not run on GitHub yet.
- [ ] License files in the zip (B-10) — the build checks them. Not run on GitHub yet.

## 3. Automatic tests
- Unit tests in `tests/` check `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `is_mp4_family_output`, `terminate_process`, `explorer_select_command`, the player helpers (B-27) and the version value.
- Run them with `python -m unittest -v`. See [[PROC-002-Run-From-Source]] and [[ADR-006-Standard-Library-Unittest]].
- Result on 2026-12-06: 94 tests, 91 pass, 3 expected failures. The expected failures show the possible defect B-22 and the closed limits B-23 and B-24 (see [[Backlog]]).

## 4. Not yet verified
- CANCEL in the packaged exe. The test used `pythonw.exe` (no console, like the exe), not the exe itself. Check it after the next release.
- OPEN FOLDER (B-11): the Explorer window was not opened in an automatic test. The user does this test.
- Player (B-27): mpv closes during an export and starts again after it. Tested with a cancelled export, not with a full successful export (the PC had too little free memory).
- Player (B-27): tested with generated videos, not with a real film. Not tested at 100 % or 150 % display scaling (only 125 %). Not tested in the packaged exe.
- Version 2.0 exe: not built yet. Test it with [[PROC-005-Manual-Export-Test]] after the release.

## 5. Recent changes
| Date | Change | Note |
|---|---|---|
| 2026-12-06 | `build.yml`: tests and a test build for each pull request and push to `main`. `release.yml` reuses it. Version 2.0. B-10: third-party notice and GPL text in the zip. | [[2026-12-06-Build-Workflow-And-Release-2-0]] |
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
- The user publishes `ci/build-workflow`, makes the pull request, waits for the green check and merges.
- The user pushes the tag `v2.0` ([[PROC-003-Make-A-Release]]). Then check the run and the release.
- Test the v2.0 exe (player, CANCEL, OPEN FOLDER).
- The user changes the FFmpeg line in `CLAUDE.md` (mpv is bundled now) and adds `build.yml` to the commands section.
- Later: verify defects B-04 (preview folder stays) and B-05 (Tk call from a worker thread).
