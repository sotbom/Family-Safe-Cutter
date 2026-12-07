---
type: procedure
id: PROC-003
status: active
updated: 2026-12-07
tags: [procedure, release, installer]
---

# PROC-003 — Make a release

## Applicability
Use this procedure to publish a new Windows exe on GitHub. Only major versions (`3.0`, `4.0` …) are released. Development versions (2.1, 2.2 …) get only a local tag (section D). See [[ADR-013-Local-Tags-For-Development-Versions]].
The workflows are described in [[FFmpeg-Discovery-and-Packaging]] and [[ADR-008-Build-Workflow-For-Each-Change]].

## Procedure
> [!warning] Do the full test in [[PROC-005-Manual-Export-Test]] before a release.

### A. Prepare the release (on a branch)
1. Make a branch, for example `release/3.0`.
2. Change `APP_VERSION` in `FamilySafeCutter.py` to the new major version (for example `"3.0"`). The window title and the header label use this value.
3. Change `.github/RELEASE_NOTES.md`: remove the "Draft" note. Make sure that it lists the changes of all development versions since the last release.
4. Commit. In GitHub Desktop, select **Publish branch** (or **Push origin**).
5. Select **Create Pull Request**. On GitHub, wait for the check **FamilySafeCutter Build** to show a green tick (unit tests only, about 15 seconds).
   If the check is red, open **Details** and read the failed step.
6. Select **Merge pull request**.
7. In GitHub Desktop, select the `main` branch. Select **Fetch origin**, then **Pull origin**.

### B. Make the tag
1. In GitHub Desktop, open the **History** tab on `main`.
2. Right-click the newest commit (the merge commit). Select **Create Tag...**.
3. Type the tag name, for example `v3.0`. The name must be `vN.0`: `release.yml` starts only for `v[0-9]+.0`. Select **Create Tag**.
4. Select **Push origin**. GitHub Desktop pushes the tag together with the branch.

### C. Check the release
1. On GitHub, open **Actions**. Open the run of **FamilySafeCutter Windows Release** for the tag.
2. Wait for the 3 jobs to finish: `Unit tests`, `Build Windows x64`, `Publish GitHub Release` (about 5 minutes).
3. Open **Releases**. Make sure that the release has `FamilySafeCutter-Setup-x64.exe` and `FamilySafeCutter-Windows-x64.zip`.
4. Download the setup. Do section E with it.
5. Do [[PROC-005-Manual-Export-Test]] with the installed program.
6. Update [[Current-State]].

## Alternative (terminal)
1. Type `git tag v3.0` on the updated `main`.
2. Type `git push origin v3.0`.

> [!note] Do not use "Draft a new release" on the GitHub web page.
> The release workflow makes the release itself. A second release made by hand can conflict with it.

## D. Development version (local tag only)
Do these steps at the end of each development step (for example 2.1).
1. Change `APP_VERSION` to the next development version (for example `"2.2"`).
2. Add the changes to `.github/RELEASE_NOTES.md` under `### New in 2.2`.
3. Commit.
4. In a terminal in the repository folder, type `git tag v2.2`. This is a lightweight tag.
> [!warning] Do not push the tag, and do not use **Create Tag...** in GitHub Desktop for it.
> GitHub Desktop pushes the tags that it makes. A development tag on GitHub is not a release, but it is not wanted there.
5. Type `git tag -l` to see all versions.

## Test build without a release
A pull request or a push to `main` runs only the unit tests. It does not build the exe ([[ADR-009-Build-Exe-Only-For-Releases]]).
To get a test exe without a release:
1. On GitHub, open **Actions** → **FamilySafeCutter Build**.
2. Select **Run workflow**. Select the branch (for example `main`). Select **Run workflow**.
3. When the run is finished, open it. The **Artifacts** section at the bottom of the run page has two downloads, for 14 days:
   - `FamilySafeCutter-Windows-x64` (the zip),
   - `FamilySafeCutter-Setup-x64` (the setup). GitHub puts the setup in a zip. Extract it to get `FamilySafeCutter-Setup-x64.exe`.

## E. Test the Windows setup
Do this with a setup from a manual run, before a release, and with the setup of a new release.
1. Double-click `FamilySafeCutter-Setup-x64.exe`. If Windows shows **"Windows protected your PC"**, select **More info**, then **Run anyway** (the setup is not signed, [[ADR-020-No-Signing-Now-SignPath-Planned]]). Select **Yes** for "make changes to your device".
2. Accept the license. Read the third-party notices page. Optional: select **Create a desktop shortcut**. Select **Install**.
3. On the last page, keep **Launch Family-Safe Cutter** selected. Select **Finish**. The app must start. Open a short video, play it, add a cut and export it.
4. Open **Start**. Type `Family-Safe`. The shortcut must start the app.
5. Open **Settings → Apps → Installed apps**. Find **Family-Safe Cutter**: publisher `sotbom`, the version (for example 3.1), the icon and the size.
6. Run the same setup again. It must upgrade the program. Settings → Apps must show only one entry.
7. In Settings → Apps, select **…** next to Family-Safe Cutter, then **Uninstall**. Select **Yes**.
8. Make sure that `C:\Program Files\Family-Safe Cutter` and the shortcuts are gone, and that your videos and `.fscuts.json` files are still there.

> [!tip] Do a manual run on `main` some days before a release. Then the release run uses the cached LFS files and does not download them again.
