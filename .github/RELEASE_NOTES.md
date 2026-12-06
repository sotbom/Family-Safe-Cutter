## Family-Safe-Cutter 2.0

### New
- **In-app player** (bundled mpv): watch the video with sound and subtitles inside the app.
  Keys: `Space` play / pause, `D` / `F` one frame back / forward, `C` mark a cut
  (press once for start, again for end), `Esc` cancel the cut mark, `S` next subtitle track.
  Cut sections show a red overlay, and the playhead shows on the timeline.
- **OPEN FOLDER** button: after "EXPORT COMPLETE", it opens Explorer and selects the new file.

### Fixed
- **MP4 / MOV export** with subtitles or fonts now works (subtitles as `mov_text`, fonts skipped).
- **CANCEL** now stops FFmpeg and deletes the partial file.
- The header label shows the correct version.
- The player closes during an export to free memory, and starts again after it.

### Download
1. Download `FamilySafeCutter-Windows-x64.zip` below.
2. Extract the whole zip to a folder.
3. Start `FamilySafeCutter.exe`. FFmpeg and mpv are included.

### Licenses
Family-Safe-Cutter is MIT-licensed. It includes FFmpeg and mpv (GPL).
See `THIRD-PARTY-NOTICES.txt` and the `licenses` folder in the zip.
