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
- Open branch: `fix/cancel-export` (waits for the user to test CANCEL, publish and merge it). `fix/mp4-subtitles` is merged (pull request #5).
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
- [ ] Cancel export stops FFmpeg and deletes the partial file (B-03) — tested with the real export code and the bundled FFmpeg, with and without a console. Waits for the user's test in the app.
- [x] Windows exe built by GitHub Actions, FFmpeg bundled, no console window.

## 3. Automatic tests
- Unit tests in `tests/` check `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `is_mp4_family_output`, `terminate_process` and the version value.
- Run them with `python -m unittest -v`. See [[PROC-002-Run-From-Source]] and [[ADR-006-Standard-Library-Unittest]].
- Result on 2026-12-06: 60 tests, 57 pass, 3 expected failures. The expected failures show the possible defect B-22 and the closed limits B-23 and B-24 (see [[Backlog]]).

## 4. Not yet verified
- CANCEL in the packaged exe. The test used `pythonw.exe` (no console, like the exe), not the exe itself. Check it after the next release.

## 5. Recent changes
| Date | Change | Note |
|---|---|---|
| 2026-12-06 | B-03 confirmed and fixed: CANCEL now kills FFmpeg and waits, so the partial file is deleted. Before, FFmpeg continued when the app had a console. | [[2026-12-06-Cancel-Export]] |
| 2026-12-06 | B-02 confirmed and fixed: MP4/MOV export failed with subtitles or fonts. Now `mov_text` subtitles, fonts skipped for MP4/MOV. MKV does not change. | [[2026-12-06-MP4-Subtitles]] |
| 2026-12-06 | One version value `APP_VERSION` (B-21). The header label shows `V1.1`, not `V4.0`. | [[2026-12-06-Version-Label]] |
| 2026-12-06 | Unit tests added (B-08), `unittest` from the standard library. README has a "Running the tests" section. Found: B-22 (to-verify). B-23 and B-24 closed: FFmpeg cleans the SRT first, so the app cannot reach them. | [[2026-12-06-Unit-Tests]] |
| 2026-12-06 | README refreshed (B-01): bundled FFmpeg, correct file name, release download. Work method decided: [[ADR-005-Branch-And-PR-Per-Task]]. | [[2026-12-06-README-Refresh]] |
| 2026-12-06 | Project Brain and `CLAUDE.md` added. Old handoff moved to `07-Reference`. | [[2026-12-06-Brain-Setup]] |
| before | Icon added, pipeline updated, file name and title bar updated. | git log |

## 6. Next step
- The user tests CANCEL in the app and merges the `fix/cancel-export` pull request.
- Then: verify defects B-04 (preview folder stays) and B-05 (Tk call from a worker thread), or start the first feature (B-11 or B-16).
