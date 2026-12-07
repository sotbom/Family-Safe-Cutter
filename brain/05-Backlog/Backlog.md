---
type: backlog
status: active
updated: 2026-12-07
tags: [backlog]
---

# Backlog

Status values: `idea`, `to-verify` (possible defect, found by code reading, not tested), `ready`, `on-hold` (the user stopped it for now), `done`.
When an item is done, move it to the "Done" table and write the session log link.

## 1. Possible defects (found by code reading on 2026-12-06)
| ID | Item | Status | Area |
|---|---|---|---|
| B-05 | `probe_media` (worker thread) calls `request_preview`, which calls `root.after`. Also `export_video` reads `quality_var` (via `get_crf`) in the worker thread. Tk calls from a worker are not safe. Since B-27, only without mpv. A test script without `mainloop` got "main thread is not in main loop" on this path. | to-verify | [[Threading-and-UI-Queue]] |
| B-09 | `ffmpeg_override` exists, but no UI control sets it (dead code). | idea | [[FFmpeg-Discovery-and-Packaging]] |
| B-22 | `calculate_kept_segments`: a cut that starts after the video end gives a kept segment past the end (duration 100, cut (120, 130) gives (0, 120)). Low risk: the timeline handles stay inside the video. Test: `test_cut_that_starts_after_the_end`. | to-verify | [[Timeline-and-Cuts]] |

## 2. Features and improvements
| ID | Item | Status |
|---|---|---|
| B-07 | Support more subtitle formats (ASS/SSA retime; keep fonts and styles). | idea |
| B-12 | Recent files list. | idea |
| B-13 | About dialog with version and GitHub link. | idea |
| B-14 | Save and load a cut list (JSON project file) for a video. | idea |
| B-16 | Edit a cut in the list (change start or end). | idea |
| B-17 | Hardware encoding option (NVENC / QSV) for faster export. | idea |
| B-18 | Keep chapters, retimed to the new timeline. | idea |
| B-19 | Split `FamilySafeCutter.py` into modules (tests exist now, see B-08 and [[ADR-006-Standard-Library-Unittest]]). | idea |
| B-28 | Out-of-memory export: show a clear message ("the PC ran out of memory; close programs or restart") when the FFmpeg error has `Cannot allocate memory` or `malloc ... failed`. The handler is in `poll_ui_queue` (not protected). | idea |
| B-29 | Use fewer video encoder threads (for example `-threads:v 4`): export peak memory 1.27 GB → 0.87 GB, a bit slower. Changes the protected export command ([[ADR-001-Keep-V3-Export-Pipeline]]). | idea |
| B-30 | Tie mpv to the app with a Windows job object, so mpv stops when the app crashes or is killed. | idea |
| B-31 | Add a `CHANGELOG.md`, or keep old release texts. Now `.github/RELEASE_NOTES.md` holds only the text of the next release. | idea |
| B-38 | Check the expected size with a high-bitrate 1080p source (for example a Blu-ray rip): `python tools/check_size_estimate.py VIDEO`. B-37 measured only 720p web video (about 750 kbit/s). | idea |
| B-42 | Export: let the user choose which subtitle tracks to keep (for example only English and English SDH). In 2.3 the export keeps all SubRip tracks ([[ADR-015-Keep-Subtitle-Track-Names]]). | idea |
| B-43 | ADD SUBTITLE for a video that was cut two times: combine the two cut lists, so the `.srt` of the first original works. | idea |
| B-45 | Build the PyInstaller bootloader from source in `build.yml` (fewer antivirus false alarms than the prebuilt bootloader). See [[ADR-020-No-Signing-Now-SignPath-Planned]]. | idea |
| B-46 | Code signing with SignPath Foundation: the user applies; after approval, add the signing step to `build.yml` (the user adds the secrets). See [[ADR-020-No-Signing-Now-SignPath-Planned]]. On hold: the user decided on 2026-12-07 to ignore SignPath for now. | on-hold |
| B-25 | Output types other than MKV/MP4/MOV ("All files", for example `.webm`, `.avi`) use the MKV rules (`srt`, attachments). The export can fail for them. Limit the save dialog, or set rules for each type. | idea |

## 3. Done
| ID | Item | Session |
|---|---|---|
| B-04 | The `.family_safe_preview/` folder stayed beside the source video. Now the PNG preview is in `%LOCALAPPDATA%\Temp\FamilySafeCutter`, deleted when the app closes ([[ADR-022-Optional-Cut-List-File-And-Temp-Preview]]). | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| B-50 | Checkbox ALSO SAVE THE CUT LIST FILE (.fscuts.json) with an (i) help mark; the done window shows if the file was saved ([[ADR-022-Optional-Cut-List-File-And-Temp-Preview]]). | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| B-47 | One EXPORT / CANCEL button: gray without media, green when loaded, red CANCEL during the export. The CANCEL button is removed ([[ADR-021-Export-Cancel-Button-And-Done-Window]]). | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| B-48 | EXPORT COMPLETE window with the facts of the new video and OPEN IN FOLDER. The OPEN FOLDER button is removed. ADD SUBTITLE uses the same window. | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| B-49 | Click a cut in the list: highlight on the timeline, player to the cut start. | [[2026-12-07-Export-Button-Done-Window-Cut-Click]] |
| B-20 | Windows setup (Inno Setup): Program Files, Start menu, optional desktop shortcut, entry in Settings → Apps, uninstaller, upgrade in place. The zip stays ([[ADR-019-Inno-Setup-Installer]]). Tested by the user: all works. | [[2026-12-07-Windows-Setup]] |
| B-44 | Found by the user in the 2.3 test (also in 2.2): an export failed with "Invalid data found when processing input", because a subtitle track had no text after the cuts (empty `.srt`). Fixed: `prepare_subtitles` skips such a track ([[ADR-018-Skip-Empty-Subtitle-Tracks]]). | [[2026-12-07-Subtitle-Names-And-Add-Subtitle]] |
| B-06 | Confirmed (all 33 tracks of Arcane S01E01 were `und` after the export) and fixed: each subtitle track keeps its language, name and default mark ([[ADR-015-Keep-Subtitle-Track-Names]]). | [[2026-12-07-Subtitle-Names-And-Add-Subtitle]] |
| B-41 | The export stores its cut list (tag `FAMILY_SAFE_CUTS` and `<output>.fscuts.json`). New `+ ADD SUBTITLE`: puts a corrected `.srt` for the original video into the cut video, retimed, no re-encode ([[ADR-016-Store-Cut-List-In-Export]], [[ADR-017-Add-Subtitle-To-Cut-Video]]). | [[2026-12-07-Subtitle-Names-And-Add-Subtitle]] |
| B-39 | Dark quality dropdown: dark field and open list, white text, no white or blue highlight. | [[2026-12-07-Output-Name-And-Dark-Dropdown]] |
| B-40 | OUTPUT: separate FOLDER (CHOOSE FOLDER) and FILE NAME fields, default `<name>-fs.mkv`. Fixed: a typed output path was ignored. | [[2026-12-07-Output-Name-And-Dark-Dropdown]] |
| B-36 | `tests/test_player.py`: raw strings for the Windows paths. The tests now run with no `SyntaxWarning`. | [[2026-12-07-UI-UX-Refresh]] |
| B-37 | `tools/check_size_estimate.py` compares the estimate with real encodes. `SIZE_SOURCE_CAP` changed to 1.6 / 0.95 / 0.58 (measured). Estimate now 2–4 % from the real size on 720p web video. | [[2026-12-07-UI-UX-Refresh]] |
| B-32 | New logo and `icon.ico` (green timeline bar, red cut). `tools/make_icon.py`. | [[2026-12-07-UI-UX-Refresh]] |
| B-33 | Input path field and BROWSE in the header. INPUT MEDIA panel removed, panels renumbered 01–04. | [[2026-12-07-UI-UX-Refresh]] |
| B-34 | Player keys: C = mark (yellow line), C again = cut between the marks, X = cut left to the mark or start, V = cut right to the mark or end, Esc = cancel the mark or undo the last cut. | [[2026-12-07-UI-UX-Refresh]] |
| B-35 | Quality presets High / Balanced / Low (CRF 18 / 23 / 28) and an expected file size. | [[2026-12-07-UI-UX-Refresh]] |
| B-10 | `THIRD-PARTY-NOTICES.txt` (FFmpeg GPLv3, mpv GPLv2+, versions, source links, written offer) and `licenses/GPL-3.0.txt`. `build.yml` puts them and `LICENSE.txt` next to the exe. | [[2026-12-06-Build-Workflow-And-Release-2-0]] |
| B-27 | In-app player: bundled mpv in the player panel, with sound and subtitles. Keys Space, D / F (one frame), C (cut start, then cut end), Esc, S. Red overlay in cuts. Playhead on the timeline. Larger player. Replaces B-15. B-26 (idea for the B-15 clip) is closed. | [[2026-12-06-In-App-Player]] |
| B-15 | `▶ PLAY AROUND CUT`: clip in the default media player. Merged in pull request #7, then replaced by the in-app player (B-27) on the same day. | [[2026-12-06-Cut-Clip-Preview]] |
| B-11 | OPEN FOLDER button in the status bar. It is enabled after "EXPORT COMPLETE". It opens Explorer and selects the new file. If the file is gone, it opens the folder. | [[2026-12-06-Open-Output-Folder]] |
| B-03 | Confirmed and fixed: with a console, FFmpeg continued after cancel. Without a console, the partial output file stayed. Now `terminate_process` kills FFmpeg and waits for the exit. | [[2026-12-06-Cancel-Export]] |
| B-02 | Confirmed and fixed: MP4/MOV export failed with SRT subtitles and with font attachments. Now MP4/MOV output uses `mov_text` and skips attachments. MKV does not change. | [[2026-12-06-MP4-Subtitles]] |
| B-21 | One version value: `APP_VERSION`. The window title and the header label use it. The old label ` // V4.0` is gone. | [[2026-12-06-Version-Label]] |
| B-23 | Closed, not reachable. `retime_srt` fails on an SRT file with two blank lines between blocks. But it only reads the SRT copy from `extract_subtitle`, and FFmpeg removes the extra blank lines. No code change ([[ADR-001-Keep-V3-Export-Pipeline]]). The test stays as an expected failure. | [[2026-12-06-Unit-Tests]] |
| B-24 | Closed, not reachable. `retime_srt` fails on SRT position tags (`X1:100 ...`). FFmpeg changes these tags to `{\an5}` in the copy from `extract_subtitle`. No code change. The test stays as an expected failure. | [[2026-12-06-Unit-Tests]] |
| B-08 | Unit tests (`unittest`) for `normalize_cuts`, `calculate_kept_segments`, `retime_srt`, SRT time helpers. | [[2026-12-06-Unit-Tests]] |
| B-01 | README refreshed: bundled FFmpeg, correct file name, release download. | [[2026-12-06-README-Refresh]] |
| — | Export ETA display | before 2026-12-06 |
| — | Windows exe with bundled FFmpeg | before 2026-12-06 |
