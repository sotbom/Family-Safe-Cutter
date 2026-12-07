---
type: decision
id: ADR-014
status: accepted
updated: 2026-12-07
tags: [adr, ui, output]
---

# ADR-014 — Separate output folder and file name, default "-fs"

## Context
The OUTPUT panel had one long field with the full output path and a SAVE AS dialog. The file name was hard to read and to change. The default name ended with ` - Family.mkv`. Also, a change typed in the field was ignored: only SAVE AS changed `output_file`.

## Decision
- The OUTPUT panel has two fields: FOLDER (with CHOOSE FOLDER, a folder dialog) and FILE NAME. The user can type in both.
- Default after BROWSE: the folder of the source video, and the name `<source name>-fs.mkv` (`default_output_name`).
- `start_export` joins the two fields with `build_output_path` (pure, unit-tested). It sets `output_file` from them. So a typed change is always used.
- `build_output_path` rules: folder and name must not be empty. The name must not contain `< > : " / \ | ? *` or control characters. Spaces and dots at the end are removed. A name without `.mkv`, `.mp4`, `.mov` or `.m4v` gets `.mkv`.
- The SAVE AS dialog (`choose_output`) is removed.

Decided by the user on 2026-12-07.

## Consequences
- The user sees and edits the file name directly.
- The output type comes from the name (`.mp4` → MP4 rules, see `is_mp4_family_output`).
- A name like `Show.S01E01` gets `.mkv` (`Show.S01E01.mkv`), because `.S01E01` is not a video extension.
- A folder that does not exist gives the error "The output folder does not exist." at EXPORT (as before).
