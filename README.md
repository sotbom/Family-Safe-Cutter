# FamilySafeCutter

 **FamilySafeCutter** is a Windows desktop application for creating family-safe versions of video files by removing unwanted sections while preserving the remaining media.

 The application provides a graphical timeline-based workflow for selecting sections to remove, previewing the media, and exporting the processed video through FFmpeg.

 ## Features

 - Simple desktop GUI built with Python and Tkinter
- Supports common video formats:
  - MKV
  - MP4
  - MOV
  - M4V
  - WebM
  - AVI
  - TS
- Media information detection through FFprobe
- Interactive video timeline
- Select start and end points for cuts
- Add multiple cut sections
- Remove individual cuts or clear all cuts
- Fine timeline adjustment:
  - `←` / `→` — move by 0.1 seconds
  - `SHIFT + ←` / `SHIFT + →` — move by 1 second
- Built-in video player with sound and subtitles (bundled mpv):
  - `SPACE` play / pause, `D` / `F` one frame back / forward
  - `C` sets a mark (a yellow line on the timeline), `C` again adds the cut between the two marks
  - `X` cuts left of the playhead (to the mark, or to the video start), `V` cuts right of the playhead (to the mark, or to the video end)
  - `ESC` cancels a mark, or undoes the last added cut
  - A red overlay shows when the playback is inside a cut
- Displays detected media stream information
- Handles audio streams during export
- Handles subtitle streams
- Retimes supported SRT subtitles after cuts
- Preserves Matroska attachment streams when present
- Encoding quality presets (High, Balanced, Low) with an expected file size
- Export progress reporting
- Export cancellation
- Prevents overwriting the source video
- Output folder and file name are separate fields. The default is the source folder and `<source name>-fs.mkv`; you can change both. Type `.mp4` or `.mov` at the end of the name for MP4 or MOV output
- Windows FFmpeg console windows are hidden during processing

 ## How It Works

 FamilySafeCutter does not directly decode and encode video itself.

 Instead, it uses:

 - **FFprobe** to inspect the input media and detect duration and available streams.
- **FFmpeg** to perform the final video export.
- **mpv** to play the video, with sound and subtitles, inside the application window.

 The application determines which portions of the video should be removed and builds an FFmpeg filter graph containing the remaining portions.

 For subtitle streams using the SubRip (`.srt`) format, the application extracts the subtitles, adjusts their timestamps according to the removed sections, and adds the retimed subtitles to the exported video.

## Requirements

### Operating System

**Windows 10 or 11 (64-bit).** The application uses the bundled `ffmpeg.exe`, `ffprobe.exe` and `mpv.exe`, so it runs on Windows only.

### FFmpeg

You do **not** need to install FFmpeg.

`ffmpeg.exe` and `ffprobe.exe` are bundled in the `assets/` folder of this repository (stored with Git LFS) and inside the release download. The application uses **only** these bundled copies. It does not use an FFmpeg installation on your system `PATH`.

### mpv (video player)

The built-in player uses `assets/mpv.exe` (a Windows build of [mpv](https://mpv.io), from [shinchiro/mpv-winbuild-cmake](https://github.com/shinchiro/mpv-winbuild-cmake), also stored with Git LFS). You do not need to install it. The app ignores your own mpv settings. If `mpv.exe` is missing, the app still works and shows single preview frames instead of the player.

### Python (only to run from source)

Python **3.12** is recommended (the release build uses 3.12).

The application uses only the Python standard library. No third-party Python packages are required.

## Installation

### Option A: Windows setup (recommended)

1. Open the [Releases page](https://github.com/sotbom/Family-Safe-Cutter/releases).
2. Download `FamilySafeCutter-Setup-x64.exe` from the latest release (from version 4.0).
3. Run it. The program is installed in `C:\Program Files\Family-Safe Cutter`, with a Start menu shortcut (a desktop shortcut is optional).
4. To remove the program: **Settings → Apps → Installed apps → Family-Safe Cutter → Uninstall**. Your videos and cut lists are not removed.

> The program is not digitally signed yet. Windows can show **"Windows protected your PC"**. Select **More info**, then **Run anyway**. See `CODE_SIGNING_POLICY.md`.

### Option B: Portable zip (no setup)

1. Download `FamilySafeCutter-Windows-x64.zip` from the latest release.
2. Extract the zip to a folder.
3. Run `FamilySafeCutter.exe`.

Keep the `_internal` folder beside `FamilySafeCutter.exe`. It contains the bundled FFmpeg.

### Option C: Run from source

1. Install [Python 3.12](https://www.python.org/downloads/) and [Git LFS](https://git-lfs.com/).

2. Clone the repository and download the bundled FFmpeg files:

```
git clone https://github.com/sotbom/Family-Safe-Cutter.git
cd Family-Safe-Cutter
git lfs pull
```

3. Make sure `assets\ffmpeg.exe` and `assets\ffprobe.exe` are real programs (about 100 MB or more each), not small text files. If they are small, Git LFS did not download them. Run `git lfs pull` again.

4. Run the application:

```
python FamilySafeCutter.py
```

### Running the tests

The unit tests check the cut and subtitle timing logic. They use only the Python standard library (`unittest`), so you do not need to install anything. They do not open a window and do not need FFmpeg.

From the repository folder, run:

```
python -m unittest -v
```

The last line must show `OK`. Some tests are marked "expected failure": they show known possible bugs that are listed in `brain/05-Backlog/Backlog.md`.

### Building the Windows release

Only major versions are released. Push a tag `vN.0` (for example `v3.0`). Development versions (2.1, 2.2 …) are tagged only locally. The GitHub Actions workflow `.github/workflows/release.yml` builds the exe with PyInstaller, makes the setup with [Inno Setup](https://jrsoftware.org/isinfo.php) (`installer/FamilySafeCutter.iss`), and attaches `FamilySafeCutter-Setup-x64.exe` and `FamilySafeCutter-Windows-x64.zip` to a GitHub Release.

 ## Usage

 1. Launch FamilySafeCutter.
2. Select the video file you want to process.
3. Allow the application to analyze the media streams.
4. Play the video in the player (`SPACE`), or use the timeline to navigate through the video.
5. Press `C` where an unwanted section starts and `C` again where it ends (or select the start and end points on the timeline and add the cut). To remove everything before or after the playhead, press `X` (before) or `V` (after). `ESC` undoes the last cut.
6. Use `D` / `F` to move one frame at a time for an exact position. Cut sections show a red overlay in the player.
7. Repeat the process for additional sections.
8. Review the cut list. Click a cut: it is highlighted on the timeline and the player goes to its start.
9. Select the desired encoding quality. The app shows the expected file size.
10. Check the output folder (CHOOSE FOLDER) and the file name. The default name ends with `-fs`. Select or clear **ALSO SAVE THE CUT LIST FILE (.fscuts.json)**: hover the **(i)** mark for help. The cut list is always stored inside the video too; the file is a second copy that `+ ADD SUBTITLE` can use.
11. Start the export. The EXPORT button is gray until a video is loaded, and green when it is ready. During the export it is a red CANCEL button.
12. FamilySafeCutter uses FFmpeg to generate the processed video. When it is done, a window shows the facts of the new video (size, length, removed time, tracks, export time). **OPEN IN FOLDER** opens Explorer with the new video selected.

 The original source video is not overwritten.

 ## Timeline Controls

 | Key | Action |
| --- | --- |
| `←` | Move timeline position backward by 0.1 seconds |
| `→` | Move timeline position forward by 0.1 seconds |
| `SHIFT + ←` | Move timeline position backward by 1 second |
| `SHIFT + →` | Move timeline position forward by 1 second |

## Player Controls

| Key | Action |
| --- | --- |
| `SPACE` | Play / pause |
| `F` | One frame forward |
| `D` | One frame back |
| `C` | First press: mark at the playhead (yellow line on the timeline). Second press (anywhere): the cut between the two marks is added |
| `X` | Cut left of the playhead: from the mark (if the mark is left of the playhead), else from the video start |
| `V` | Cut right of the playhead: to the mark (if the mark is right of the playhead), else to the video end |
| `ESC` | Cancel a mark. Without a mark: undo the last added cut |
| `S` | Next subtitle track (or subtitles off) |
| Click a cut in the list | Highlight the cut on the timeline and move the player (paused) to the start of the cut |
| Double-click a cut | Move the player to 3 seconds before that cut |

The keys do not work while the cursor is in a text field (for example the output file name).

## Subtitle Handling

 FamilySafeCutter supports subtitle processing for **SubRip (`.srt`)** subtitles.

 When sections are removed from a video, the application adjusts subtitle timestamps so that subtitles remain synchronized with the resulting video.

 Subtitle timing is recalculated based on the portions of the video that remain after the selected cuts are applied.

 In MKV output the subtitles stay SubRip. MP4 and MOV files cannot store SubRip, so for MP4/MOV output the subtitles are converted to the MP4 subtitle format (`mov_text`).

 Each exported subtitle track keeps its language, name (for example "SDH") and default mark, so your player's subtitle menu shows "English", "English SDH", "Arabic" … instead of "Unknown".

### Add a corrected subtitle later (`+ ADD SUBTITLE`)

 The export stores its cut list inside the video and in a small file next to it (`<video>.fscuts.json`). Later you can add a corrected `.srt` that was made for the **original, uncut** video:

1. Click **+ ADD SUBTITLE** (top right).
2. Choose the cut video and the `.srt` file.
3. Set the language (for example `eng`) and a track name.
4. Click **>> ADD SUBTITLE**.

 The app moves the subtitle times to match the cuts and writes a new file `<video>-sub.mkv` (or `.mp4`). Video and audio are copied, not re-encoded, so this takes only seconds. The `.srt` can be UTF-8 or Windows-1252. This works only for videos exported by version 2.3 or later.

 ## Matroska Attachments

 When working with Matroska (`.mkv`) files, FamilySafeCutter can preserve supported attachment streams when exporting the processed media.

 This can be useful for MKV files containing embedded resources such as fonts used by subtitle streams.

 Attachments are kept only in MKV output. MP4 and MOV files cannot store them, so the app skips them for MP4/MOV output and shows "FONTS SKIPPED" in the status bar.

 ## Encoding Quality

FamilySafeCutter provides three encoding quality presets (libx264, preset `medium`):

| Preset | CRF | Result |
| --- | --- | --- |
| **High** | 18 | Very close to the source, large file |
| **Balanced** (default) | 23 | Good quality, medium file |
| **Low** | 28 | Smaller file, visible quality loss |

Next to the preset the app shows the **expected file size**. It is an estimate from the kept duration (after the cuts), the video resolution, frame rate and bitrate, and AAC 320 kbit/s for each audio stream. The real size can be different, because it depends on the picture content.

 ## FFmpeg Processing

 FamilySafeCutter relies on FFmpeg for media processing rather than implementing its own video codec pipeline.

 The general workflow is:

```
Input Video
    │
    ▼
   FFprobe
    │
    ├── Detect duration
    ├── Detect video streams
    ├── Detect audio streams
    ├── Detect subtitle streams
    └── Detect attachments
    │
    ▼
FamilySafeCutter
    │
    ├── Select sections to remove
    ├── Build remaining timeline
    └── Process subtitle timestamps
    │
    ▼
   FFmpeg
    │
    ▼
Output Video
```

 ## Project Structure

The whole application is one Python source file: `FamilySafeCutter.py`.

```
Family-Safe-Cutter/
│
├── FamilySafeCutter.py      Application source (Tkinter GUI)
├── assets/
│   ├── ffmpeg.exe           Bundled FFmpeg (Git LFS)
│   ├── ffprobe.exe          Bundled FFprobe (Git LFS)
│   └── mpv.exe              Bundled mpv player (Git LFS)
├── tests/                   Unit tests (python -m unittest)
├── icon.ico                 Application icon
├── .github/workflows/
│   └── release.yml          Builds the Windows release
├── brain/                   Project notes (Obsidian vault)
├── CLAUDE.md                Instructions for Claude Code
├── README.md
└── LICENSE
```

 ## Troubleshooting

 ### FFmpeg Not Found

The application looks for FFmpeg **only** in its own `assets` folder. Installing FFmpeg on your system or adding it to `PATH` does not help.

- **Release download:** make sure the `_internal` folder is beside `FamilySafeCutter.exe`. Extract the whole zip again if needed.
- **From source:** make sure `assets\ffmpeg.exe` and `assets\ffprobe.exe` exist and are large files (not small Git LFS pointer files). Run `git lfs pull` to download them.

 ### Export Fails

 If an export fails:

 - Check that the input video is readable.
- Make sure sufficient disk space is available.
- Verify that the bundled FFmpeg files are present (see above).
- Check that the output file is not already in use by another application.
- Review the application's FFmpeg output/error information.

 ### Subtitle Timing Issues

 Subtitle retiming currently targets supported **SRT** subtitle streams. Other subtitle formats may not receive the same timestamp adjustment behavior.

 **The subtitle text is different each time I play the video.** The subtitles in a video file are fixed text; FamilySafeCutter does no speech recognition. Usually the player chose a different track (for example "English" vs "English SDH"); pick the track by name in the player's subtitle menu. Some players (for example PotPlayer's real-time subtitles, or Windows 11 Live Captions) can make their own subtitles from the sound; that text changes between plays. Turn that feature off to see the subtitles stored in the file.

 ## License

 This project is distributed under the license included in the repository.

 See the `LICENSE` file for details.

 ## Disclaimer

 FamilySafeCutter is intended for personal media processing and editing.

 Users are responsible for ensuring that their use of the application and any media they process complies with applicable laws, licenses, copyrights, and terms of service.

 ## Contributing

 Contributions, bug reports, and suggestions are welcome.

 Before submitting a pull request, please ensure that changes are tested on Windows and that existing functionality remains intact.

 ## Repository

 GitHub:

 https://github.com/sotbom/Family-Safe-Cutter