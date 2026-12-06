---
type: procedure
id: PROC-003
status: active
updated: 2026-12-06
tags: [procedure, release]
---

# PROC-003 — Make a release

## Applicability
Use this procedure to publish a new Windows exe on GitHub.
The workflows are described in [[FFmpeg-Discovery-and-Packaging]] and [[ADR-008-Build-Workflow-For-Each-Change]].

## Procedure
> [!warning] Do the full test in [[PROC-005-Manual-Export-Test]] before a release.

### A. Prepare the release (on a branch)
1. Make a branch, for example `release/2.1`.
2. Change `APP_VERSION` in `FamilySafeCutter.py` to the new version (for example `"2.1"`). The window title and the header label use this value.
3. Change `.github/RELEASE_NOTES.md`: write the new version and the changes since the last release.
4. Commit. In GitHub Desktop, select **Publish branch** (or **Push origin**).
5. Select **Create Pull Request**. On GitHub, wait for the check **FamilySafeCutter Build** to show a green tick (unit tests only, about 15 seconds).
   If the check is red, open **Details** and read the failed step.
6. Select **Merge pull request**.
7. In GitHub Desktop, select the `main` branch. Select **Fetch origin**, then **Pull origin**.

### B. Make the tag
1. In GitHub Desktop, open the **History** tab on `main`.
2. Right-click the newest commit (the merge commit). Select **Create Tag...**.
3. Type the tag name, for example `v2.1`. The name must start with `v`. Select **Create Tag**.
4. Select **Push origin**. GitHub Desktop pushes the tag together with the branch.

### C. Check the release
1. On GitHub, open **Actions**. Open the run of **FamilySafeCutter Windows Release** for the tag.
2. Wait for the 3 jobs to finish: `Unit tests`, `Build Windows x64`, `Publish GitHub Release` (about 5 minutes).
3. Open **Releases**. Download `FamilySafeCutter-Windows-x64.zip`.
4. Extract the zip. Start `FamilySafeCutter.exe`.
5. Do [[PROC-005-Manual-Export-Test]] with the exe.
6. Update [[Current-State]].

## Alternative (terminal)
1. Type `git tag v2.1` on the updated `main`.
2. Type `git push origin v2.1`.

> [!note] Do not use "Draft a new release" on the GitHub web page.
> The release workflow makes the release itself. A second release made by hand can conflict with it.

## Test build without a release
A pull request or a push to `main` runs only the unit tests. It does not build the exe ([[ADR-009-Build-Exe-Only-For-Releases]]).
To get a test exe without a release:
1. On GitHub, open **Actions** → **FamilySafeCutter Build**.
2. Select **Run workflow**. Select the branch (for example `main`). Select **Run workflow**.
3. When the run is finished, open it. The zip is in the **Artifacts** section at the bottom of the run page, for 14 days.

> [!tip] Do a manual run on `main` some days before a release. Then the release run uses the cached LFS files and does not download them again.
