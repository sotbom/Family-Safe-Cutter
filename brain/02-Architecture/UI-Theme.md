---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, ui]
---

# UI Theme

Style: minimal "hacker terminal". Dark green background, bright green accents, monospace font.

## 1. Colors (module constants)
| Name | Value | Use |
|---|---|---|
| BG | `#080C0A` | Window background |
| PANEL | `#0D1410` | Panels |
| PANEL_2 | `#101A14` | Inner panels |
| BORDER | `#1E3928` | Borders |
| GREEN | `#39FF88` | Accents, START handle |
| GREEN_DIM | `#208A4A` | Secondary accents |
| GREEN_DARK | `#123D25` | Dark accents |
| TEXT | `#D9FFE5` | Text |
| TEXT_DIM | `#71977E` | Labels |
| RED | `#FF5264` | Cuts, END handle, errors |
| RED_DARK | `#4D1820` | Cut fill |
| PLAYHEAD | `#FFC04D` | Player position (timeline line, PLAYHEAD text) (B-27) |

Font: Cascadia Mono. Styles are in `build_style`.

## 2. Panels (top to bottom)
1. `[ 01 // INPUT MEDIA ]`
2. `[ 02 // PLAYER ]` (mpv video, PLAYHEAD text, key help line; red overlay inside a cut)
3. `[ 03 // CUT TIMELINE ]`
4. `[ 04 // CUTS ]` (REMOVE SELECTED, CLEAR ALL; double-click a cut = player to 3 s before it)
5. `[ MEDIA STREAMS ]`
6. `[ 05 // OUTPUT ]` (output path, quality)
7. Export information line
8. Status bar: progress, status, FFMPEG / FFPROBE / MPV status, EXPORT, OPEN FOLDER, CANCEL. OPEN FOLDER is disabled until an export is complete (B-11).

Window: 1180 wide. Height: screen height − 70 px, 680 to 980 px (`window_layout`). Player: 480 px high on tall screens, else 400 px. Minimum 900 × 680. The main area scrolls with the mouse wheel.

## 3. Red cut overlay (B-27)
When the playhead is inside a cut, mpv draws a transparent red box (`&H3C3CFF&`, alpha `&HA0&`), a red border, and the text `CUT NN // start → end`. It is only on the screen. It is not in the output video.
