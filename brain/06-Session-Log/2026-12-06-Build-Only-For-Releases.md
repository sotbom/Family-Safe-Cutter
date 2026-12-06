---
type: session-log
date: 2026-12-06
status: done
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
- [x] On GitHub: pull request #11 (run 47681455644) and the push to `main` after the merge (run 47681534286): `Unit tests` green, `Build Windows x64` skipped. The user checked it too.
- [x] The `CLAUDE.md`-only commit `e32b3dc` started no workflow (`paths-ignore` works).
- [ ] The build for a tag after this change — not tested until the next release, or a manual run.

## Decisions
- [[ADR-009-Build-Exe-Only-For-Releases]]

## Problems
- The first `CLAUDE.md` change of the user was not saved. The user added the lines again in commit `e32b3dc` (mpv line, CI line).

## Next
- Optional: click **Run workflow** on **FamilySafeCutter Build** to check that a manual build still works.
