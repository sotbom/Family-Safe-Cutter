## Family-Safe-Cutter 3.0

> Draft. Development versions since 2.0 add their changes here. The text is used for the 3.0 release.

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
