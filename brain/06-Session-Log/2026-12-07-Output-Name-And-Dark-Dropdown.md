---
type: session-log
date: 2026-12-07
status: in-progress
tool: Claude Code (local)
branch: feature/output-name-and-dark-dropdown
tags: [session]
---

# 2026-12-07 — Output folder and name, dark dropdown (version 2.2)

## Goal
Make the quality dropdown dark, and show the output folder and the output file name in separate fields (default `-fs`).

## Changes
- `build_style`: `style.map("TCombobox", ...)` for the `readonly` state and `option_add("*TCombobox*Listbox.*")` for the open list. The dropdown is dark with white text. See [[UI-Theme]].
- OUTPUT panel: FOLDER field + CHOOSE FOLDER, FILE NAME field. The SAVE AS button and `choose_output` are removed. New `choose_output_folder`, `default_output_name`, `build_output_path`. `output_var` replaced by `output_folder_var` and `output_name_var`.
- `choose_input`: default folder = source folder, default name = `<source name>-fs.mkv`.
- `start_export`: sets `output_file` from the two fields. Before, a path typed in the field was ignored (only SAVE AS set `output_file`). `export_video` did not change.
- `tests/test_output_path.py` (new).
- Version 2.2, local tag `v2.2` ([[ADR-013-Local-Tags-For-Development-Versions]]). `.github/RELEASE_NOTES.md`: "New in 2.2".
- `README.md`: output fields and `-fs`.

## Tests
- [x] `python -W error::SyntaxWarning -m unittest`: 136 tests, OK, 3 expected failures.
- [x] Syntax check: OK.
- [ ] The user checks the GUI: dark dropdown and its open list, FOLDER / CHOOSE FOLDER, FILE NAME with `-fs`, an export with a changed name. Result:

## Decisions
- [[ADR-014-Separate-Output-Folder-And-Name]]

## Problems
- The old output field ignored typed changes. Fixed by the new design.

## Next
- The user tests the GUI, then publishes and merges the branch with GitHub Desktop.
