## Family-Safe-Cutter 4.0

All changes since version 3.0.

### New in 4.0
- **Cut list file is your choice**: the checkbox **ALSO SAVE THE CUT LIST FILE (.fscuts.json)** in 04 // OUTPUT.
  Hover the **(i)** mark to read what the file does. The cut list is always stored inside the video too.
- The PNG preview (only used when the player does not work) is no longer saved in a `.family_safe_preview`
  folder next to your video. It is in your temp folder (AppData) and is deleted when you close the app.
  You can delete old `.family_safe_preview` folders from earlier versions.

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

### Download
**Recommended: the Windows setup**
1. Download `FamilySafeCutter-Setup-x64.exe` below and run it.
2. If Windows shows "Windows protected your PC", select **More info**, then **Run anyway**. The program is not digitally signed yet.
3. Start **Family-Safe Cutter** from the Start menu. To remove it: **Settings → Apps → Installed apps → Family-Safe Cutter → Uninstall**.

**Portable (no setup)**
1. Download `FamilySafeCutter-Windows-x64.zip` below.
2. Extract the whole zip to a folder.
3. Start `FamilySafeCutter.exe`. FFmpeg and mpv are included.

### Licenses
Family-Safe-Cutter is MIT-licensed. It includes FFmpeg and mpv (GPL).
See `THIRD-PARTY-NOTICES.txt` and the `licenses` folder (in the program folder or in the zip).
