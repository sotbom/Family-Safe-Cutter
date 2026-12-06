---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local)
branch: ci/build-workflow
tags: [session, ci, release]
---

# 2026-12-06 — Build workflow and release 2.0

## Goal
Add a GitHub Actions build workflow for each change, and make release `v2.0` with the release workflow.

## Changes
- `.github/workflows/build.yml` (new): job `test` (syntax check, unit tests, no LFS) and job `build` (exe, checks, license files, zip as an artifact for 14 days). LFS files in the Actions cache. A check stops the build when an exe is an LFS pointer. See [[ADR-008-Build-Workflow-For-Each-Change]].
- `.github/workflows/release.yml`: now calls `build.yml`, then a job makes the GitHub Release (tag `v*` only). Release text from `.github/RELEASE_NOTES.md` plus the generated pull request list.
- `.github/RELEASE_NOTES.md` (new): the text for `v2.0`.
- `FamilySafeCutter.py`: `APP_VERSION = "2.0"` (the user selected 2.0, because the in-app player is a large change).
- B-10: `THIRD-PARTY-NOTICES.txt` and `licenses/GPL-3.0.txt` (new). FFmpeg is the gyan.dev full build with `--enable-gpl --enable-version3` (GPLv3). mpv is the shinchiro build (GPLv2+). The notice gives the versions, the source links and a written offer. `build.yml` copies `LICENSE` (as `LICENSE.txt`), the notice and `licenses/` next to `FamilySafeCutter.exe`.
- Brain: [[Current-State]], [[PROC-003-Make-A-Release]], [[FFmpeg-Discovery-and-Packaging]], [[Backlog]], [[00-Home]].

## Tests
- [x] `python -m unittest`: 94 tests, OK (3 expected failures).
- [x] Syntax check: OK.
- [x] Workflow files: no tabs, indentation correct, keys checked by eye. PyYAML is not installed, so no full YAML parse here. GitHub parses the files at the first run.
- [x] `build.yml` on GitHub: green on pull request #9 (run 47676847686) and on `main` after the merge (run 47676862965). GitHub parsed both workflow files.
- [x] Release `v2.0`: run 47677443313 green (Unit tests, Build Windows x64, Publish GitHub Release). The release has `FamilySafeCutter-Windows-x64.zip` (234,017,994 bytes), the text from `.github/RELEASE_NOTES.md` and the generated pull request list.
- [x] LFS cache: the pull request run and the `main` run downloaded the LFS files (cache scope is per branch). The release run used the cache. Checked by the step times only (the logs need a login).
- [ ] [[PROC-005-Manual-Export-Test]] with the v2.0 exe — not done.
- Earlier releases: `v1.0` and `v1.1` (2026-10-03), both workflow runs green, zip about 186 MB.

## Decisions
- [[ADR-008-Build-Workflow-For-Each-Change]]

## Problems
- The shell cannot push, and `gh` is not installed. The user publishes the branch, merges and pushes the tag with GitHub Desktop.

## Next
- Test the v2.0 exe: player, CANCEL, OPEN FOLDER ([[PROC-005-Manual-Export-Test]]).
