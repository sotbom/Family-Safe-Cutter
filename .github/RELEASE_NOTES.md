## Family-Safe-Cutter 4.0 (draft)

> Draft: development version 3.3. Change the title and remove this note for the 4.0 release.

### New in 3.3
- **One EXPORT / CANCEL button**: EXPORT is gray until a video is loaded, and green when it is ready.
  During the export, the same button is a red **CANCEL** button. The separate CANCEL button is gone.
- **Export complete window**: after the export, a window shows the new video: file name, folder, size,
  length before and after, removed time and number of cuts, video, audio and subtitle tracks,
  quality and export time. **OPEN IN FOLDER** opens Explorer with the video selected.
  The OPEN FOLDER button in the status bar is gone. ADD SUBTITLE uses the same window.
- **Click a cut** in the 03 // CUTS list: the cut is highlighted on the timeline, and the player goes to the start of the cut.

### New in 3.1
- **Windows setup**: `FamilySafeCutter-Setup-x64.exe` installs the program in Program Files,
  with a Start menu shortcut and an optional desktop shortcut.
  Windows shows it in **Settings → Apps** (name, publisher, version, icon, size), and you can uninstall it there.
  A new setup upgrades the installed version. Your videos and cut lists are never removed.
- The portable zip `FamilySafeCutter-Windows-x64.zip` is still available.
- The program is not digitally signed yet, so Windows can still show "Windows protected your PC"
  (select **More info → Run anyway**).

## Family-Safe-Cutter 3.0

All changes since version 2.0.

### New in 2.3
- **Subtitle tracks keep their language and name** in the exported video (for example English, English SDH, Arabic).
  Before, all tracks were "Unknown", so a player could select a different track.
- **+ ADD SUBTITLE**: add a corrected `.srt` (made for the original, uncut video) to a video that the app cut.
  The app moves the subtitle times to match the cuts. Video and audio are copied, not encoded again.
  The export stores its cut list for this (inside the video and in `<video>.fscuts.json`).
- Fixed: the export failed ("Invalid data found when processing input") when a subtitle track had no text
  after the cuts. Now that track is left out.

### New in 2.2
- **Output folder and file name are separate**: choose the folder with CHOOSE FOLDER, and type the file name.
  The default name is `<source name>-fs.mkv`. Type `.mp4` or `.mov` at the end for MP4 or MOV.
  A name typed by hand is now always used (before, only SAVE AS changed the output file).
- The **quality dropdown** is dark with white text, also when it is open.
- The export time (elapsed / remaining) is now at the right of the quality row, not on a separate line.

### New in 2.1
- **New logo and app icon**: a green timeline bar with a red cut.
- **Input file in the header**: the path field and BROWSE are now in the top row. This gives more space to the player.
- **New cut keys in the player**:
  - `C` sets a mark (a yellow line on the timeline). `C` again adds the cut between the two marks.
  - `X` cuts left of the playhead (to the mark, or to the video start).
  - `V` cuts right of the playhead (to the mark, or to the video end).
  - `Esc` cancels a mark, or undoes the last cut.
- **Quality presets** High, Balanced (default) and Low, with an **expected file size**.

### Download
1. Download `FamilySafeCutter-Windows-x64.zip` below.
2. Extract the whole zip to a folder.
3. Start `FamilySafeCutter.exe`. FFmpeg and mpv are included.

### Licenses
Family-Safe-Cutter is MIT-licensed. It includes FFmpeg and mpv (GPL).
See `THIRD-PARTY-NOTICES.txt` and the `licenses` folder in the zip.
