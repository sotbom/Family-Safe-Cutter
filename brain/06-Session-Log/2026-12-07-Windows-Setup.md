---
type: session-log
date: 2026-12-07
status: done
tool: Claude Code (local)
branch: feature/windows-installer
tags: [session]
---

# 2026-12-07 — Windows setup with uninstaller (B-20)

## Goal
Make a Windows setup that installs Family-Safe Cutter as a program with an uninstaller, and decide what to do about the SmartScreen warning.

## Changes
- `brain/01-Context/Current-State.md`: release `v3.0` is done. The tag filter `v[0-9]+.0` worked. The user tested the v3.0 exe: all works.
- `installer/FamilySafeCutter.iss` (new): Inno Setup script. Program Files for all users, Start menu shortcut, optional desktop shortcut, fixed AppId, uninstaller ([[ADR-019-Inno-Setup-Installer]]).
- `.github/workflows/build.yml`: PyInstaller with `--noupx`. New steps make, check and upload `FamilySafeCutter-Setup-x64.exe` (artifact `FamilySafeCutter-Setup-x64`). Inno Setup comes from the runner, or from Chocolatey if it is missing.
- `.github/workflows/release.yml`: the release has the setup and the zip.
- `tests/test_installer_script.py` (new): 9 tests for the script and the version source.
- `FamilySafeCutter.py`: `APP_VERSION = "3.1"`. Local tag `v3.1` (not pushed).
- `.github/RELEASE_NOTES.md`: draft for 4.0, "New in 3.1".
- `README.md`: install with the setup (Option A), portable zip (Option B), uninstall, SmartScreen note.
- `CODE_SIGNING_POLICY.md` (new): signing status "planned", SignPath text, team roles, privacy policy.

## Tests
- `python -W error::SyntaxWarning -m unittest`: 192 tests, OK (3 expected failures).
- Syntax check: OK.
- [x] The setup was not compiled on this PC (no Inno Setup). The manual **Run workflow** on `main` (after pull request #17) built it.
- [x] Install, start, upgrade and uninstall test by the user ([[PROC-003-Make-A-Release]], section E): all works.

## Decisions
- [[ADR-019-Inno-Setup-Installer]]
- [[ADR-020-No-Signing-Now-SignPath-Planned]]
- The setup goes out in release `v4.0`, after the user tests it (decided by the user).

## Problems
- none

## Next
- The user publishes the branch and runs **FamilySafeCutter Build** by hand on it. Then the user tests the setup.
- The user applies to SignPath Foundation and sends the files to the Microsoft false-positive portal.
