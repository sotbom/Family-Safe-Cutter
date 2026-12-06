---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: feature/open-output-folder
tags: [session, export, ui]
---

# 2026-12-06 — OPEN FOLDER button (B-11)

## Goal
Add a button that opens the output folder after an export (backlog B-11).

## User decisions
- The button selects the new file in Explorer.
- The button is in the status bar, between EXPORT and CANCEL.

## Changes
- `FamilySafeCutter.py`:
  - New state `last_output_file` in `__init__`.
  - New button OPEN FOLDER in the status bar. It is disabled at start.
  - New helper `explorer_select_command(path)`. It gives the text `explorer /select,"<file>"` with backslashes.
  - New method `open_output_folder`. If the file exists, Explorer opens and selects it. If only the folder exists, Explorer opens the folder. If both are gone, an error dialog shows.
  - `poll_ui_queue`, message `success`: sets `last_output_file` and enables the button.
  - `start_export`: disables the button. A failed or cancelled export does not enable it again.
  - The protected export code did not change.
- `tests/test_open_folder.py`: new. 4 tests for `explorer_select_command`.
- `brain/`: [[Code-Map]], [[UI-Theme]], [[Threading-and-UI-Queue]], [[PROC-005-Manual-Export-Test]] (step 13, step 14, step 21), [[Backlog]], [[Current-State]].

## Tests
- [x] Syntax check — result: OK.
- [x] `python -m unittest` — result: 64 tests, 61 pass, 3 expected failures (known).
- [x] Window test (script): the app starts, the button is disabled. After a `success` message, the button is enabled and `last_output_file` is set.
- [ ] Click OPEN FOLDER after a real export — the user does this before the merge. The automatic tests did not open Explorer.

## Decisions
- No ADR. Two small code decisions:
  - The Explorer command is one text, not a list. With a list, Python puts the quotes around all of `/select,<file>`, and Explorer then opens the wrong folder.
  - The Explorer call does not use `subprocess_kwargs`. That rule is for FFmpeg and FFprobe. Explorer must show its window.

## Problems
- none.

## Next
- The user tests OPEN FOLDER and merges the pull request.
- Then: B-15 (play a short clip around a cut).
