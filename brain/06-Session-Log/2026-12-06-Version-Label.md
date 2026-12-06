---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: fix/version-label
tags: [session, ui]
---

# 2026-12-06 — One version value (B-21)

## Goal
Show the same version in the window title and in the header label (backlog B-21).

## Changes
- `FamilySafeCutter.py`: new constant `APP_VERSION = "1.1"` (line 17). `APP_TITLE` uses it. The header label now uses `f" // V{APP_VERSION}"`, not the fixed text `" // V4.0"`. All lines after line 15 moved down by 3.
- `tests/test_version.py`: new. Two tests: the title ends with the version, and the old fixed label text is gone.
- Not changed: the temporary folder prefix `.family_safe_v4_` and the "V4" comments in the export code. Users do not see them, and the export code is protected ([[ADR-001-Keep-V3-Export-Pipeline]]).
- `brain/`: [[Code-Map]] (line numbers +3), [[PROC-003-Make-A-Release]] (change `APP_VERSION`), [[Current-State]], [[Backlog]].

## Tests
- [x] Syntax check (`ast.parse`) — result: OK.
- [x] `python -m unittest` — result: 53 tests, 50 pass, 3 expected failures (known, see [[Backlog]]).
- [x] `APP_TITLE` prints `FAMILY-SAFE CUTTER - V1.1`.
- [ ] Look at the header label in the running app — the user does this before the merge.
- [ ] [[PROC-005-Manual-Export-Test]] — not necessary. Only a label text changed.

## Decisions
- none (small fix, no design choice).

## Problems
- `CLAUDE.md` line 13 still says the version is in `APP_TITLE`. It must say `APP_VERSION`. The Claude Code safety check does not let Claude change its own instruction file without the user. The user makes this one-line change.

## Next
- The user updates `CLAUDE.md` line 13.
- The user runs `python FamilySafeCutter.py`, checks that the header shows `// V1.1`, and merges the pull request.
- Then: verify defects B-03 and B-02.
