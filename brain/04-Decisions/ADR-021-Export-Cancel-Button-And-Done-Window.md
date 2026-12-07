---
type: decision
id: ADR-021
status: accepted
updated: 2026-12-07
tags: [adr, ui, export]
---

# ADR-021 — One EXPORT / CANCEL button and an EXPORT COMPLETE window

## Context
The status bar had three buttons: EXPORT, OPEN FOLDER and CANCEL. EXPORT was green also when no video was loaded. CANCEL and OPEN FOLDER were gray most of the time. After an export, a small Windows message box showed only the path. The user asked for a clearer flow on 2026-12-07.

## Decision
1. One button does export and cancel (`set_export_button`):
   - `no_media`: gray and disabled, until `probe_media` sends `media_loaded`.
   - `ready`: green `>> EXPORT FAMILY-SAFE VIDEO`.
   - `cancel`: red `[X] CANCEL EXPORT` while the export runs. A click asks "Cancel the current export?".
   - `cancelling`: red, disabled, `STOPPING EXPORT...`.
2. The CANCEL and OPEN FOLDER buttons are removed.
3. After an export, the app reads the new file with ffprobe in a worker thread (`export_report_worker`) and shows the EXPORT COMPLETE window (`show_done_window`): file, folder, size, length before and after, removed time and number of cuts, video, audio and subtitle tracks, quality, export time. **OPEN IN FOLDER** opens Explorer with the file selected (`open_output_folder`). ADD SUBTITLE uses the same window.
4. A click on a cut in the 03 // CUTS list highlights the cut on the timeline and moves the player (paused) to the cut start. Double-click still goes to 3 s before the cut.

## Consequences
- The user sees at once if the app is ready to export, and where to cancel.
- The removed time uses the rounded lengths, so the three numbers agree.
- If ffprobe cannot read the new file, the window shows the planned length and no track rows.
- The export engine ([[ADR-001-Keep-V3-Export-Pipeline]]) did not change.
