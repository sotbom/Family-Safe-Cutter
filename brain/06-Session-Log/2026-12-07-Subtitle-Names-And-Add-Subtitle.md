---
type: session-log
date: 2026-12-07
status: in-progress
tool: Claude Code (local)
branch: feature/subtitle-names-and-add-srt
tags: [session]
---

# 2026-12-07 — Subtitle names in the export and ADD SUBTITLE (version 2.3)

## Goal
Keep the subtitle language and name in the export (B-06), and add a corrected `.srt` to a cut video later, retimed automatically (B-41).

## Changes
- `FamilySafeCutter.py`: `subtitle_metadata_args` (language, title, default mark per track; `handler_name` for MP4/MOV). See [[ADR-015-Keep-Subtitle-Track-Names]].
- `FamilySafeCutter.py`: cut record (`build_cut_record`, `parse_cut_record`, `find_cut_record`, `cut_record_args`, `write_cut_sidecar`, `cut_timeline`). Tag `FAMILY_SAFE_CUTS` and sidecar `<output>.fscuts.json`. See [[ADR-016-Store-Cut-List-In-Export]].
- Protected `export_video`: only appends the two option groups above (approved by the user). `start_export` makes `export_cut_json`. `poll_ui_queue` writes the sidecar on `success`.
- `FamilySafeCutter.py`: `+ ADD SUBTITLE` button, panel and worker (`add_subtitle_worker`). See [[ADR-017-Add-Subtitle-To-Cut-Video]] and [[Subtitle-Tracks-And-Add-Subtitle]].
- New `TCheckbutton` style (dark). `.gitignore`: `.family_safe_addsub_*/`.
- `APP_VERSION` = `2.3`.
- Tests: `tests/test_subtitle_metadata.py`, `tests/test_cut_record.py`, `tests/test_add_subtitle.py`.
- Brain: new note [[Subtitle-Tracks-And-Add-Subtitle]] (with the user explanation about changing subtitle text), ADR-015 to ADR-017, [[Code-Map]], [[Subtitle-Retiming]], [[Export-Pipeline]], [[Backlog]].

## Tests
- [x] `python -W error::SyntaxWarning -m unittest`: 179 tests, 176 pass, 3 expected failures (B-22, B-23, B-24). Syntax check OK.
- [x] Real `export_video` without a window, on a 60 s part of Arcane S01E01 (33 SubRip tracks, cuts 10–20 s and 35–40 s), to MKV and MP4: ffprobe shows `eng`, `eng "SDH"`, `ara`, `cze` …, the default mark, the tag `FAMILY_SAFE_CUTS`, and the sidecar. Output in the scratchpad; the source was not changed.
- [x] Real `add_subtitle_worker` on these two files with a Windows-1252 `.srt` of the uncut part: a 34th track "English (corrected)", default, tag kept, sidecar written. The times are the same as the track from the export.
- [x] The app window and the ADD SUBTITLE panel open without errors (no screenshot).
- [x] First user test in the app: the export failed ("Invalid data found when processing input", `subtitle_000_retimed.srt`). Cause and fix: see Problems (B-44). After the fix: `python -m unittest` 183 tests, 180 pass, 3 expected failures. Real `export_video` on the full Arcane S01E01 with the cut 240–2501 s: export OK, 32 of 33 tracks, the empty English track skipped.
- [ ] [[PROC-005-Manual-Export-Test]] and ADD SUBTITLE in the app by the user, after the fix — result: not yet.
- [ ] PotPlayer subtitle menu with the new export: not yet (user test).

## Decisions
- [[ADR-015-Keep-Subtitle-Track-Names]] — keep all tracks, with their names.
- [[ADR-016-Store-Cut-List-In-Export]] — cut list in the file tag and in a sidecar.
- [[ADR-017-Add-Subtitle-To-Cut-Video]] — retime with the unchanged `retime_srt`, copy all streams.
- [[ADR-018-Skip-Empty-Subtitle-Tracks]] — skip a track with no text after the cuts.

## Problems
- B-44 (found by the user, also in 2.2): when a subtitle track has no text in the kept parts, `retime_srt` writes an empty `.srt`. FFmpeg cannot read it and stops the export. The first Arcane track (English, not SDH) starts at 4:37, so a short export made it empty. Fix: `prepare_subtitles` skips such a track ([[ADR-018-Skip-Empty-Subtitle-Tracks]], approved by the user).
- The user saw subtitle text that changed between plays in PotPlayer. Cause: probably a different track (all tracks were `und` before 2.3) or PotPlayer's own AI (real-time) subtitles. The app does no speech recognition. Explanation in [[Subtitle-Tracks-And-Add-Subtitle]].
- Windows PowerShell 5.1 removes `"` inside native command arguments, and `Set-Content -Encoding utf8` adds a BOM. Use a message file for `git commit -F`, and Python or the Edit tool for file changes.

## Next
- User test in the app (export + ADD SUBTITLE + PotPlayer). Then local tag `v2.3`.
- Publish the branch and merge the pull request with GitHub Desktop.
