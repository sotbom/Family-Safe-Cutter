---
type: architecture
status: active
updated: 2026-12-07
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
| CUT_MARK | `#FFF04D` | Yellow dashed line on the timeline where C was pressed (waiting mark) |

Font: Cascadia Mono. Styles are in `build_style`.

## 2. Panels (top to bottom)
1. Header: logo, `FAMILY-SAFE CUTTER // V<APP_VERSION>`, input path field (it fills the free width), BROWSE at the right. There is no INPUT MEDIA panel ([[ADR-012-Logo-And-Input-In-Header]]).
2. `[ 01 // PLAYER ]` (mpv video, PLAYHEAD text, key help line; red overlay inside a cut)
3. `[ 02 // CUT TIMELINE ]`
4. `[ 03 // CUTS ]` (REMOVE SELECTED, CLEAR ALL; click a cut = highlight on the timeline (bright red, yellow border) and player to the cut start; double-click a cut = player to 3 s before it)
5. `[ MEDIA STREAMS ]`
6. `[ 04 // OUTPUT ]`: FOLDER field + CHOOSE FOLDER, FILE NAME field (default `<source name>-fs.mkv`), quality preset High / Balanced / Low (dark dropdown), `EXPECTED SIZE // ~N MB (ESTIMATE)`, and at the right end of the same row the export information (`EXPORT IDLE`, `ELAPSED … // REMAINING …`). Below: checkbox ALSO SAVE THE CUT LIST FILE (.fscuts.json) and a green `(i)` mark with a hover help box (`add_tooltip`). See [[ADR-014-Separate-Output-Folder-And-Name]].
7. Status bar: progress, status, FFMPEG / FFPROBE / MPV status, and one EXPORT / CANCEL button: gray (disabled) without media, green when a video is loaded, red `[X] CANCEL EXPORT` during the export ([[ADR-021-Export-Cancel-Button-And-Done-Window]]).
8. After an export: the EXPORT COMPLETE window (dark, Cascadia Mono): the facts of the new file, OPEN IN FOLDER and CLOSE. ADD SUBTITLE uses the same window.

Window: 1180 wide. Height: screen height − 70 px, 680 to 980 px (`window_layout`). Player: 480 px high on tall screens, else 400 px. Minimum 900 × 680. The main area scrolls with the mouse wheel.

## 3. Red cut overlay (B-27)
When the playhead is inside a cut, mpv draws a transparent red box (`&H3C3CFF&`, alpha `&HA0&`), a red border, and the text `CUT NN // start → end`. It is only on the screen. It is not in the output video.

## 4. Logo and app icon
The mark is a green bar (the video timeline) with a red section in the middle (the cut). The bar has a gap on each side of the red section. Colors: `GREEN`, `RED`, tile `BG` with a `BORDER` edge.
- `icon.ico`: 16, 24, 32, 48, 64, 128 and 256 px (PNG entries). The window (`iconbitmap`) and PyInstaller (`--icon`, `--add-data`) use it.
- `tools/make_icon.py` makes `icon.ico` and `tools/icon-preview.png` (standard library only). Run `python tools/make_icon.py` from the repository folder. The app does not run this script.
- The header draws the same mark on a small `tk.Canvas` (three rectangles). It needs no image file.

## 5. Dropdown (combobox)
The clam theme gives a `readonly` combobox a white field and blue selected text. `build_style` changes this:
- `style.map("TCombobox", ...)`: field `#09110C`, text `TEXT`, selected text with no highlight, in the `readonly` state.
- The open list is a Tk `Listbox`. `root.option_add("*TCombobox*Listbox.*", ...)` sets its colors: background `#09110C`, text `TEXT`, selected line `GREEN_DARK` with `GREEN` text, font Cascadia Mono.
- The option database must be set before a combobox is made. `build_style` runs first in `build_ui`.
