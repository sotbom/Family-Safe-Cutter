---
type: decision
id: ADR-019
status: accepted
updated: 2026-12-07
tags: [adr, packaging, installer]
---

# ADR-019 — Windows setup with Inno Setup, for all users, zip kept

## Context
Before, users got only `FamilySafeCutter-Windows-x64.zip` and extracted it by hand. The user wants a real Windows setup. Windows must show the program in **Settings → Apps**, with an uninstaller. Backlog item B-20. The app writes nothing to the registry or to its own folder. It writes its files next to the videos. (Since 4.0, the PNG preview fallback uses the temp folder in AppData and deletes it at close, [[ADR-022-Optional-Cut-List-File-And-Temp-Preview]].)

## Decision
1. Use **Inno Setup 6** (free). The script is `installer/FamilySafeCutter.iss`. It packs the PyInstaller folder `dist/FamilySafeCutter` ([[ADR-002-PyInstaller-Onedir]]).
2. Install **for all users** in `C:\Program Files\Family-Safe Cutter` (`{autopf}`, `PrivilegesRequired=admin`). Decided by the user on 2026-12-07.
3. A fixed `AppId` GUID `{3D9388A9-F64B-481D-8CB7-A51E4C9FF0B4}`. Do not change it. A new setup with the same AppId upgrades the installed version.
4. The version is not in the script. `build.yml` reads `APP_VERSION` from `FamilySafeCutter.py` and gives `/DAppVersion=…` to `ISCC.exe`.
5. Pages: the MIT license (`LICENSE`), then `THIRD-PARTY-NOTICES.txt`. A Start menu shortcut. A desktop shortcut is optional (not selected by default).
6. The uninstaller removes only the installed files. The script has no `[UninstallDelete]` section, so user files are never deleted.
7. `build.yml` makes the setup after the zip and uploads the artifact `FamilySafeCutter-Setup-x64`. `release.yml` puts the setup and the zip in the release. **The zip stays** as a portable option.
8. PyInstaller runs with `--noupx` (UPX-packed files often cause antivirus false alarms).

## Consequences
- Windows shows "Family-Safe Cutter" in Settings → Apps with publisher `sotbom`, version, icon and size, and it can uninstall it.
- The setup asks for the admin "Yes" (UAC) one time for install and for uninstall.
- The setup is not signed. SmartScreen can still show "Windows protected your PC" ([[ADR-020-No-Signing-Now-SignPath-Planned]]).
- `tests/test_installer_script.py` checks the AppId, the version source and the installed folder. Inno Setup is not on the development PC: GitHub Actions is the only compile test.
- The build takes longer (LZMA2 compression of about 570 MB of programs).
