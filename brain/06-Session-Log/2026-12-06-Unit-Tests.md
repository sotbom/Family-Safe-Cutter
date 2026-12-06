---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: test/unit-tests
tags: [session, tests]
---

# 2026-12-06 — Unit tests for cuts and subtitle timing

## Goal
Add unit tests for the pure logic in `FamilySafeCutter.py` (backlog B-08), with no change to the application code.

## Changes
- `tests/__init__.py`: new, empty. It makes `tests/` a package, so that `python -m unittest` finds the tests.
- `tests/helpers.py`: new. `make_app(cuts, duration)` makes a `FamilySafeCutter` object with `FamilySafeCutter.__new__`. This does not run `__init__`, so no Tk window opens.
- `tests/test_srt_time.py`: 15 tests for `srt_time_to_seconds` and `seconds_to_srt_time` (parse, format, rounding carry, round trip).
- `tests/test_cuts.py`: 20 tests for `normalize_cuts` and `calculate_kept_segments` (sort, merge, touching cuts, cut at start or end, output length).
- `tests/test_retime_srt.py`: 16 tests for `retime_srt`. Each test writes a small SRT file in a temporary folder (move, remove, clip, split across a cut, CRLF, BOM, renumbering).
- `README.md`: new section "Running the tests". `tests/` added to "Project Structure".
- `FamilySafeCutter.py`: no change. The protected export code ([[ADR-001-Keep-V3-Export-Pipeline]]) is only read and called.
- `brain/`: [[ADR-006-Standard-Library-Unittest]], [[PROC-002-Run-From-Source]], [[Code-Map]], [[Subtitle-Retiming]], [[Rules-and-Constraints]], [[Backlog]], `CLAUDE.md`.

## Tests
- [x] `python -m unittest -v` — result: 51 tests, 48 pass, 3 expected failures. Run on Python 3.15 (the project uses 3.12; the tests use no new features).
- [x] `git diff main -- FamilySafeCutter.py` — result: empty. The app code did not change.
- [ ] [[PROC-005-Manual-Export-Test]] — not done. Not necessary: the app code did not change.
- [ ] Tests on Python 3.12 — not done on this PC.

## Decisions
- [[ADR-006-Standard-Library-Unittest]]

## Problems
The tests found three possible defects. They are marked `@unittest.expectedFailure` in the tests and added to [[Backlog]] as `to-verify`. They are not fixed.
- B-22: a cut that starts after the video end gives a kept segment past the end. Example: duration 100, cut (120, 130) gives `(0, 120)`. Low risk: the timeline handles stay inside the video.
- B-23: an SRT file with two blank lines between blocks gives a block with two number lines (for example `2` and `2`). The cause: the block text starts with an empty line, and the renumber step writes the number on that empty line.
- B-24: an SRT time line with position tags (`... --> 00:00:02,000 X1:100 X2:200`) does not parse. `retime_srt` removes that subtitle and shows no message.

Follow-up check for B-23 and B-24:
- `retime_srt` only reads the SRT copy that FFmpeg writes in `extract_subtitle`.
- Test with the bundled FFmpeg: an SRT file with both problems went in. FFmpeg wrote one blank line between blocks, and it changed the position tags to `{\an5}`. The result was the same through an MKV file.
- Thus the app cannot reach B-23 and B-24. The user decided not to change the protected code. Both items are closed in [[Backlog]]. Their tests stay as expected failures, with a comment.

## Next
- The user publishes the branch `test/unit-tests` and merges the pull request.
- Verify defects B-03, B-02, B-04, B-05.
