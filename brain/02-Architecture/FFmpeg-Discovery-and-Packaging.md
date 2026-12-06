---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, ffmpeg, packaging]
---

# FFmpeg Discovery and Packaging

## 1. Discovery
`find_executable(name)` looks **only** in the assets folder from `get_assets_dir`.
It does not use `PATH`. It does not use `C:\ffmpeg`. (The README is wrong here. See [[Backlog]] B-01.)

| Run mode | `get_assets_dir` result |
|---|---|
| Source (`python FamilySafeCutter.py`) | `<repo>/assets` |
| PyInstaller onedir | `sys._MEIPASS` → `<exe folder>/_internal/assets` |
| PyInstaller onefile | `sys._MEIPASS` (temporary `_MEI...` folder) `/assets` |

`find_ffmpeg` first checks `self.ffmpeg_override`. No UI control sets it now.
`find_mpv` finds `assets/mpv.exe` the same way (B-27). See [[Player]].

## 2. Hidden console windows
`subprocess_kwargs` adds `STARTUPINFO(SW_HIDE)` and `CREATE_NO_WINDOW` on Windows.
Use it on each subprocess call.

## 3. Build (GitHub Actions)
Workflow: `.github/workflows/release.yml`. Trigger: tag `v*` or manual run.
1. Checkout with Git LFS.
2. Check that `assets/ffmpeg.exe`, `assets/ffprobe.exe`, `assets/mpv.exe`, `icon.ico` exist.
3. Install Python 3.12 and PyInstaller.
4. Run:
   ```
   pyinstaller --clean --noconfirm --onedir --windowed --name FamilySafeCutter
     --icon icon.ico --add-data "assets;assets" --add-data "icon.ico;." FamilySafeCutter.py
   ```
5. Check the exe and the bundled files in `dist/FamilySafeCutter/_internal/`.
6. Make `FamilySafeCutter-Windows-x64.zip`. Upload it as a build artifact.
7. For a tag, make a GitHub Release with the zip and generated notes.

See [[PROC-003-Make-A-Release]] and [[ADR-002-PyInstaller-Onedir]].
