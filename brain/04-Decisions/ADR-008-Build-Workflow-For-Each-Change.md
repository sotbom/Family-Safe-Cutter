---
type: decision
id: ADR-008
status: changed
updated: 2026-12-06
tags: [adr, ci, packaging]
---

# ADR-008 — Build workflow for each change, release workflow reuses it

> [!note] Changed by [[ADR-009-Build-Exe-Only-For-Releases]]: the job `build` now runs only for a tag `v*` or a manual run.

## Context
Before, only `release.yml` built the exe, and only for a tag `v*`.
A defect in a pull request was found only at release time, or not at all.
The unit tests ran only on the PC of the user or of Claude.
The build needs about 570 MB of exe files from Git LFS. The free LFS download quota of GitHub is small.
The user is not a software engineer. The workflow files must be easy to read.

## Decision
- Add `.github/workflows/build.yml`. It runs on each push to `main`, on each pull request to `main`, and by hand.
  - Job `test`: syntax check and `python -m unittest -v`. Checkout without LFS files.
  - Job `build` (after `test`): PyInstaller onedir exe, the same checks as before, the license files, the zip.
    It keeps the zip as a workflow artifact for 14 days. It does not make a release.
  - The `build` job keeps the LFS files in the Actions cache (key: the list of LFS object IDs).
    It downloads from LFS only when an exe in `assets/` changes, or after the cache is not used for 7 days.
  - A step stops the build if an exe in `assets/` is smaller than 1 MB (an LFS pointer, not the real file).
- `release.yml` calls `build.yml` (`workflow_call`). Then a small job on Ubuntu downloads the zip
  and makes the GitHub Release. The text comes from `.github/RELEASE_NOTES.md`, then the generated list of pull requests.
- All build steps are in `build.yml` only.

## Consequences
- Each pull request shows a green or red check before the merge.
- A release also runs the unit tests first.
- Before each release, change `.github/RELEASE_NOTES.md`. If you forget, the release shows the old text.
- The first runs download the LFS files (once for the first pull request, once for `main`). Then the cache is used.
- Each run takes some minutes on a Windows runner. For a public repository, this is free.
- See [[ADR-002-PyInstaller-Onedir]], [[ADR-003-Bundle-FFmpeg-With-Git-LFS]], [[PROC-003-Make-A-Release]], [[FFmpeg-Discovery-and-Packaging]].
