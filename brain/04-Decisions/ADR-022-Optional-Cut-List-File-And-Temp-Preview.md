---
type: decision
id: ADR-022
status: accepted
updated: 2026-12-07
tags: [adr, export, ui, preview]
---

# ADR-022 — Optional cut list file, PNG preview in the temp folder

## Context
The export always wrote `<video>.fscuts.json` next to the new video ([[ADR-016-Store-Cut-List-In-Export]]). Some users do not want this extra file. The PNG preview fallback wrote `.family_safe_preview/` into the folder of the source video and did not delete it (B-04). The user asked for both changes before release 4.0.

## Decision
1. A checkbox in 04 // OUTPUT: **ALSO SAVE THE CUT LIST FILE (.fscuts.json)**. Default: selected. A green `(i)` mark shows a help box on hover (`add_tooltip`, text `CUT_LIST_HELP`).
2. `start_export` keeps the value (`export_save_cut_list`). On `success`, the app writes the sidecar only when it is selected. The file tag inside the video is always written. The EXPORT COMPLETE window shows the row CUT LIST FILE (saved, not saved, or the error).
3. ADD SUBTITLE still writes a sidecar for its new file (no change).
4. The PNG preview goes to `preview_dir()` = `%LOCALAPPDATA%\Temp\FamilySafeCutter\preview`. The close handler deletes `%LOCALAPPDATA%\Temp\FamilySafeCutter`.

## Consequences
- No extra file next to the video when the user clears the box. ADD SUBTITLE then uses the tag in the video. If another program removes the tags, ADD SUBTITLE cannot work for that video.
- No hidden preview folder in the user's video folders. Old `.family_safe_preview` folders from earlier versions stay; the user can delete them.
- The checkbox value is not saved between app starts (the app has no settings file).
- The export temp folders `.family_safe_v4_*` and `.family_safe_addsub_*` are still made next to the output while the work runs, and deleted after it (protected export code, [[ADR-001-Keep-V3-Export-Pipeline]]).
