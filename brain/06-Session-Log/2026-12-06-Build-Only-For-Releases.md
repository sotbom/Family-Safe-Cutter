---
type: session-log
date: 2026-12-06
status: in-progress
tool: Claude Code (local)
branch: ci/build-on-release-only
tags: [session, ci]
---

# 2026-12-06 — Build the exe only for releases

## Goal
Stop the full exe build on each pull request. Build and publish only for a release tag.

## Changes
- `.github/workflows/build.yml`: the job `build` has `if: github.event_name == 'workflow_dispatch' || startsWith(github.ref, 'refs/tags/v')`. Pull requests and pushes to `main` run only the job `test`.
- `.github/workflows/build.yml`: `paths-ignore` for `brain/**` and `**/*.md` on `push` and `pull_request`.
- Brain: [[ADR-009-Build-Exe-Only-For-Releases]], [[Current-State]], [[PROC-003-Make-A-Release]], [[FFmpeg-Discovery-and-Packaging]], [[ADR-008-Build-Workflow-For-Each-Change]], [[00-Home]].

## Tests
- [x] `python -m unittest`: 94 tests, OK (3 expected failures).
- [x] Syntax check: OK.
- [x] Workflow file: no tabs, indentation correct, checked by eye.
- [ ] On GitHub: the pull request for this branch must show only `Unit tests` (green) and `Build Windows x64` as skipped. Not seen yet.
- [ ] The build for a tag after this change — not tested until the next release, or a manual run.

## Decisions
- [[ADR-009-Build-Exe-Only-For-Releases]]

## Problems
- The user said that `CLAUDE.md` was changed, but the change is not in `main` in this folder. The user must add the lines again.

## Next
- The user publishes `ci/build-on-release-only`, makes the pull request, checks that the build job is skipped, and merges.
- Optional: click **Run workflow** on **FamilySafeCutter Build** to check that a manual build still works.
