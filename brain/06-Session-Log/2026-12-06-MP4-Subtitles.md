---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: fix/mp4-subtitles
tags: [session, export, subtitles]
---

# 2026-12-06 — MP4/MOV export with subtitles and fonts (B-02)

## Goal
Verify backlog B-02 (MP4 output with SRT subtitles) and fix it if it is real.

## Verification (before the fix)
A small MKV was made with the bundled FFmpeg: video, audio, one SRT subtitle, one font attachment. The test used the same command as `export_video`.

| Output | Subtitles | Subtitles + font |
|---|---|---|
| `.mkv` | works | works |
| `.mp4` | fails | fails |
| `.mov` | fails | fails |

- Error: "Could not find tag for codec subrip ... not currently supported in container".
- With `-c:s mov_text`, MP4 and MOV work, but a font attachment still makes them fail ("codec ttf not supported in container").

## Changes
- `FamilySafeCutter.py`: new static method `is_mp4_family_output(path)` (true for `.mp4`, `.mov`, `.m4v`).
- `export_video` (protected; the user approved the plan): for MP4/MOV output, use `-c:s mov_text` and do not add `-map 0:t?` and `-c:t copy`. Send the status `EXPORTING // FONTS SKIPPED (MP4/MOV CANNOT STORE THEM)` through `ui_queue`. The `-i` order and the filter graph did not change. MKV output did not change.
- `tests/test_output_format.py`: new. Tests `is_mp4_family_output`.
- `README.md`: "Subtitle Handling" and "Matroska Attachments" tell what happens with MP4/MOV output.
- `brain/`: [[Export-Pipeline]], [[Code-Map]], [[Known-Limitations]], [[Subtitle-Retiming]], [[Backlog]], [[Current-State]].

## Tests
- [x] Syntax check — result: OK.
- [x] `python -m unittest` — result: 55 tests, 52 pass, 3 expected failures (known).
- [x] Real `export_video` (object without window, bundled FFmpeg), 6 cases: MKV/MP4/MOV, with and without a font. Result: all 6 work. MKV keeps `subrip` and the font. MP4/MOV have `mov_text`. The "FONTS SKIPPED" message is sent.
- [x] The same test with the old code from `main` — result: all 4 MP4/MOV cases fail. Thus the test finds the defect.
- [x] Subtitle times in the MP4 output: cut 2 s – 3 s, a subtitle at 4 s moved to 3 s. Correct.
- [ ] [[PROC-005-Manual-Export-Test]] with a real video to MP4 — the user does this before the merge. Look at the subtitles in a player.

## Decisions
- none (fix inside the current design; [[ADR-001-Keep-V3-Export-Pipeline]] stays).

## Problems
- Other output types ("All files", for example `.webm`, `.avi`) still use the MKV rules. Added to [[Backlog]] as B-25 (idea).

## Next
- The user does one real MP4 export with subtitles and merges the pull request.
- Next task: B-03 (cancel in the packaged exe).
