---
type: context
status: active
updated: 2026-12-07
tags: [state]
---

# Current State

> [!note] Update this note at the end of each work session.

## 1. Version
- Version: `4.0` (`APP_VERSION`) on `main`. Development versions before it: `v3.3` (pull request #18), `v3.1` (pull request #17), local tags only. The next development version is `4.1` (local tag only, [[ADR-013-Local-Tags-For-Development-Versions]]).
- The tag `v3.2` is on GitHub (annotated, on the merge commit of pull request #17, `APP_VERSION` 3.1). It did not start a release (filter `v[0-9]+.0`). So the next development version was `3.3`, not `3.2`.
- Last release: `v4.0` (2026-12-07), https://github.com/sotbom/Family-Safe-Cutter/releases/tag/v4.0 . The user merged `release/4.0` (pull request #19) and pushed the tag `v4.0` from `main`. The release has `FamilySafeCutter-Setup-x64.exe` and `FamilySafeCutter-Windows-x64.zip` (first release with the setup, checked by Claude on GitHub).
- Releases before it: `v3.0` (2026-12-07, pull request #16, first run of the tag filter `v[0-9]+.0`), `v2.0` (2026-12-06). Zip: 234,017,994 bytes (v1.1: 186,093,474 bytes, without mpv).
- Branch for development: `main`. Each task uses its own branch and pull request ([[ADR-005-Branch-And-PR-Per-Task]]). Claude cloud sessions use `claude/...` branches.
- Open branch: `docs/release-4-0-result` (this note only). `release/4.0` is merged (pull request #19).
- Code signing: none. The user sent the files to the Microsoft false-positive portal on 2026-12-07. SignPath Foundation is on hold (the user decided) ([[ADR-020-No-Signing-Now-SignPath-Planned]]).
- Builds: `build.yml` runs only the unit tests on each pull request and push to `main` (not for docs-only changes). The exe is built only for a tag `vN.0` or a manual **Run workflow**. A tag `vN.0` starts `release.yml`, which reuses `build.yml` and makes the GitHub Release ([[ADR-008-Build-Workflow-For-Each-Change]], [[ADR-009-Build-Exe-Only-For-Releases]]).
- Release plan: each development step gets the next version (2.1, 2.2 …) and a local tag only. The last development version becomes 3.0, the next GitHub Release ([[ADR-013-Local-Tags-For-Development-Versions]]).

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
- [x] Since pull request #11: pull requests and pushes to `main` run only `Unit tests`. `Build Windows x64` shows as skipped (checked on GitHub by the user and by Claude). A commit that changes only `CLAUDE.md` started no workflow.
- [x] `build.yml` (tests + test build for each change): green on pull request #9 and on `main`. The new `release.yml`: green for `v2.0` (tests 15 s, build 2 min, release 21 s).
- [x] LFS cache: the first 2 runs downloaded the LFS files. The release run used the cache (restore 4 s, `git lfs pull` 3 s).
- [x] License files in the zip (B-10): the build step checked them. The zip was not opened by hand.
- [x] `feature/ui-ux-refresh` (version 2.1, 2026-12-07, from source): new icon, input field and BROWSE in the header, cut keys C (yellow mark) / X / V / Esc, quality presets with EXPECTED SIZE. Checked by the user ("All works"). Merged in pull request #13.
- [x] `feature/output-name-and-dark-dropdown` (version 2.2, 2026-12-07, from source): dark quality dropdown, FOLDER / CHOOSE FOLDER and FILE NAME fields with the `-fs` default. Checked by the user ("All works").

- [x] Version 3.3 (setup from a manual run on `feature/export-dialog-and-buttons`): gray / green / red EXPORT-CANCEL button, EXPORT COMPLETE window with OPEN IN FOLDER, cut click. Checked by the user: "all works".
- [x] Version 3.1 Windows setup (B-20): a manual **Run workflow** on `main` built `FamilySafeCutter-Setup-x64.exe`. The user installed it, used the app, checked Settings → Apps, ran the setup again (upgrade) and uninstalled it: "all works" ([[PROC-003-Make-A-Release]] E).
- [x] Release `v3.0` (2026-12-07): the tag filter `v[0-9]+.0` started `release.yml`, and the release was made. The user downloaded the v3.0 exe and tested it (player, CANCEL, OPEN FOLDER, ADD SUBTITLE): "all works".
- [x] `feature/subtitle-names-and-add-srt` (version 2.3, 2026-12-07, from source): subtitle tracks keep language and name, cut list stored, + ADD SUBTITLE, B-44 fix. Checked by the user in the app ("All works").

## 3. Automatic tests
- Unit tests in `tests/` check the output folder and name (`tests/test_output_path.py`), the quality presets and the expected size (`tests/test_estimate.py`), `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `is_mp4_family_output`, `terminate_process`, `explorer_select_command`, the player helpers (B-27) and the version value.
- Run them with `python -m unittest -v`. See [[PROC-002-Run-From-Source]] and [[ADR-006-Standard-Library-Unittest]].
- Since 2.3 also: subtitle track metadata (`tests/test_subtitle_metadata.py`), the cut record (`tests/test_cut_record.py`) and the ADD SUBTITLE helpers (`tests/test_add_subtitle.py`).
- Result on 2026-12-07 (branch `feature/subtitle-names-and-add-srt`): 183 tests, 180 pass, 3 expected failures. The expected failures show the possible defect B-22 and the closed limits B-23 and B-24 (see [[Backlog]]).

## 4. Not yet verified
- Version 4.0 changes (cut list checkbox, (i) help, preview folder): tested by Claude in the real app with a generated video. After the release the user said "everything good now"; a separate test of each item was not reported.
- The result of the Microsoft false-positive submission (Defender) is not known yet.
- The files are not signed. SmartScreen still shows a warning ([[ADR-020-No-Signing-Now-SignPath-Planned]]).
- Version 2.3: ADD SUBTITLE with an MP4 cut video and with a `.srt` in Windows-1252 was tested by Claude only (without the window), not by the user.
- Version 2.1: no full export with the new presets in the app. `tools/check_size_estimate.py` compared the estimate with real encodes (B-37). Not checked with a high-bitrate 1080p source (B-38).
- OPEN FOLDER (B-11): the Explorer window was not opened in an automatic test. The user does this test.
- Player (B-27): mpv closes during an export and starts again after it. Tested with a cancelled export, not with a full successful export (the PC had too little free memory).
- Player (B-27): tested with generated videos, not with a real film. Not tested at 100 % or 150 % display scaling (only 125 %). The user tested it in the v3.0 exe.

## 5. Recent changes
| Date | Change | Note |
|---|---|---|
| 2026-12-07 | Release `v4.0` published (setup + zip). The user sent the files to Microsoft as a false positive. SignPath on hold. | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| 2026-12-07 | Version 4.0 prepared (`release/4.0`): checkbox for the cut list file with an (i) help mark; PNG preview moved to `%LOCALAPPDATA%\Temp\FamilySafeCutter` (B-04 done); release notes for 3.1, 3.3 and 4.0. The user tested 3.3: all works. | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| 2026-12-07 | Version 3.3: one EXPORT / CANCEL button (gray, green, red); EXPORT COMPLETE window with the facts of the new video and OPEN IN FOLDER (OPEN FOLDER and CANCEL buttons removed); click a cut = highlight on the timeline + player to the cut start. The user tested the Windows setup: all works. | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| 2026-12-07 | Version 3.1: Windows setup (Inno Setup) with Start menu shortcut, entry in Settings → Apps and uninstaller (B-20). `build.yml` makes it, `release.yml` publishes it with the zip. PyInstaller `--noupx`. No code signing now; SignPath Foundation planned. | [[2026-12-07-Windows-Setup]] |
| 2026-12-07 | Release `v3.0` published. First run of the tag filter `v[0-9]+.0`. The user tested the v3.0 exe: all works. | [[PROC-003-Make-A-Release]] |
| 2026-12-07 | Version 2.3: exported subtitle tracks keep language, name and default mark (B-06). The export stores its cut list (tag + `.fscuts.json`). New `+ ADD SUBTITLE` puts a corrected `.srt` into a cut video, retimed, no re-encode (B-41). Fixed B-44: a subtitle track with no text after the cuts stopped the export; now it is skipped. | [[2026-12-07-Subtitle-Names-And-Add-Subtitle]] |
| 2026-12-07 | Version 2.2: dark quality dropdown; OUTPUT has separate FOLDER and FILE NAME fields, default `<name>-fs.mkv`; a typed output name is now used (before it was ignored). | [[2026-12-07-Output-Name-And-Dark-Dropdown]] |
| 2026-12-07 | Version 2.1 (local tag). Development versions get local tags only; `release.yml` starts only for `vN.0`. B-36 (test warnings) and B-37 (size estimate measured and tuned) done. | [[2026-12-07-UI-UX-Refresh]] |
| 2026-12-07 | UI/UX refresh: new logo and icon, input field in the header, cut keys C (yellow mark, then cut) / X and V (cut to the mark, else to the start or end) / Esc = cancel or undo, quality presets High / Balanced / Low with expected size. | [[2026-12-07-UI-UX-Refresh]] |
| 2026-12-06 | The exe is built only for a tag `v*` or a manual run. Pull requests run only the unit tests. Docs-only changes start no workflow. | [[2026-12-06-Build-Only-For-Releases]] |
| 2026-12-06 | Release `v2.0` published by GitHub Actions. `build.yml`: tests and a test build for each pull request and push to `main`. `release.yml` reuses it. B-10: third-party notice and GPL text in the zip. | [[2026-12-06-Build-Workflow-And-Release-2-0]] |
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
- Check later if Defender and SmartScreen still warn for the v4.0 files (result of the Microsoft submission).
- Later: verify defect B-05 (Tk call from a worker thread). SignPath (B-46) only when the user asks.
