---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: docs/readme-refresh
tags: [session]
---

# 2026-12-06 — README refresh and workflow plan

## Goal
Fix the stale README (backlog B-01) and agree on a work method for future sessions.

## Changes
- `README.md`: the run command is now `python FamilySafeCutter.py`. The Requirements, Installation, Project Structure and "FFmpeg Not Found" sections now say that FFmpeg is bundled in `assets/` (Git LFS) and that the app does not use `PATH`. Added the release download steps and the `git lfs pull` step.
- `FamilySafeCutter.py`: the `get_assets_dir` doc string had the old file name `FamilySafeCutterV4.py`. Changed only the comment text. No code change.
- `brain/.obsidian/`: Obsidian settings added to Git. `workspace.json` stays ignored.
- `brain/`: new [[ADR-005-Branch-And-PR-Per-Task]]. [[PROC-004-Work-With-Claude-Code]] has a new procedure for the Desktop app.

## Tests
- [x] Syntax check (`ast.parse`) of `FamilySafeCutter.py` — result: OK.
- [ ] [[PROC-005-Manual-Export-Test]] — not done. Not necessary: only text and one comment changed.
- [ ] README preview on GitHub — the user reads it in the pull request.

## Decisions
- [[ADR-005-Branch-And-PR-Per-Task]]

## Problems
- Four brain notes showed as "modified" in Git. The cause is line endings (LF and CRLF) only. The text did not change.
- Found: the GUI shows the label ` // V4.0`, but `APP_TITLE` is V1.1. Added to [[Backlog]] as B-21.

## Next
- The user merges the pull request for branch `docs/readme-refresh`.
- Next task: B-08 unit tests, then the to-verify defects B-03, B-02, B-04, B-05.
