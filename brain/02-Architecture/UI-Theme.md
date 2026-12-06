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

Font: Cascadia Mono. Styles are in `build_style`.

## 2. Panels (top to bottom)
1. `[ 01 // INPUT MEDIA ]`
2. `[ 02 // FRAME PREVIEW ]`
3. `[ 03 // CUT TIMELINE ]`
4. `[ 04 // CUTS ]` (REMOVE SELECTED, CLEAR ALL, `▶ PLAY AROUND CUT`)
5. `[ MEDIA STREAMS ]`
6. `[ 05 // OUTPUT ]` (output path, quality)
7. Export information line
8. Status bar: progress, status, FFMPEG / FFPROBE status, EXPORT, OPEN FOLDER, CANCEL. OPEN FOLDER is disabled until an export is complete (B-11).

Window: 1120 × 850, minimum 900 × 680. The main area scrolls with the mouse wheel.
