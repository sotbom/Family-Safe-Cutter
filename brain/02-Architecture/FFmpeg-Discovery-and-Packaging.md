---
type: architecture
status: active
updated: 2026-12-07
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
Two workflows. See [[ADR-008-Build-Workflow-For-Each-Change]].

| Workflow | Trigger | Result |
|---|---|---|
| `.github/workflows/build.yml` | Push to `main` or pull request to `main` (not for `brain/**` or `*.md` only) | Unit tests only. |
| `.github/workflows/build.yml` | Manual run, or a call from `release.yml` for a tag `vN.0` | Tests, exe, zip and setup as workflow artifacts (14 days). No release. |
| `.github/workflows/release.yml` | Tag `v[0-9]+.0`, or manual run | Runs `build.yml`, then makes the GitHub Release (tag only). |

`build.yml`, job `test` (Windows, no LFS files):
1. Checkout without LFS. Install Python 3.12.
2. Syntax check. `python -m unittest -v`.

`build.yml`, job `build` (Windows, after `test`, only for a manual run or a tag `v*`, see [[ADR-009-Build-Exe-Only-For-Releases]]):
1. Checkout without LFS. Restore `.git/lfs` from the Actions cache. `git lfs pull`.
2. Check that `assets/ffmpeg.exe`, `assets/ffprobe.exe`, `assets/mpv.exe`, `icon.ico` exist, and that each exe is larger than 1 MB (not an LFS pointer).
3. Install Python 3.12 and PyInstaller.
4. Run:
   ```
   pyinstaller --clean --noconfirm --noupx --onedir --windowed --name FamilySafeCutter
     --icon icon.ico --add-data "assets;assets" --add-data "icon.ico;." FamilySafeCutter.py
   ```
5. Copy `LICENSE` (as `LICENSE.txt`), `THIRD-PARTY-NOTICES.txt` and `licenses/` next to the exe (B-10).
6. Check the exe, the bundled files in `dist/FamilySafeCutter/_internal/` and the license files.
7. Make `FamilySafeCutter-Windows-x64.zip`. Upload it as the artifact `FamilySafeCutter-Windows-x64`.
8. Make the setup: find `ISCC.exe` (Inno Setup 6; install it with Chocolatey if it is missing), read `APP_VERSION`, run `ISCC /DAppVersion=<version> installer\FamilySafeCutter.iss`. The result is `dist/FamilySafeCutter-Setup-x64.exe`.
9. Check that the setup is larger than 50 MB. Upload it as the artifact `FamilySafeCutter-Setup-x64`.

`--noupx`: UPX-packed files often cause antivirus false alarms. See [[ADR-019-Inno-Setup-Installer]] and [[ADR-020-No-Signing-Now-SignPath-Planned]].

`release.yml`, job `release` (Ubuntu, tag only): download the two artifacts, then make the GitHub Release with the setup and the zip.
The text is `.github/RELEASE_NOTES.md` plus the generated list of pull requests.

## 4. Third-party licenses (B-10)
- FFmpeg: gyan.dev full build, `--enable-gpl --enable-version3` → GPLv3.
- mpv: shinchiro/mpv-winbuild-cmake build → GPLv2 or later.
- `THIRD-PARTY-NOTICES.txt` gives the versions, the source links and a written offer. `licenses/GPL-3.0.txt` is the license text.
- When you change an exe in `assets/`, update the version and source links in `THIRD-PARTY-NOTICES.txt`.

## 5. Windows setup
- Script: `installer/FamilySafeCutter.iss` ([[ADR-019-Inno-Setup-Installer]]).
- Install folder: `C:\Program Files\Family-Safe Cutter` (all users). Fixed AppId: do not change it.
- The uninstaller removes only the installed files. The app writes nothing to its own folder or the registry. Only the PNG preview fallback uses `%LOCALAPPDATA%\Temp\FamilySafeCutter`, and the app deletes it when it closes.
- The files are not signed ([[ADR-020-No-Signing-Now-SignPath-Planned]], `CODE_SIGNING_POLICY.md`).

See [[PROC-003-Make-A-Release]] and [[ADR-002-PyInstaller-Onedir]].
