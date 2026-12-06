---
type: decision
id: ADR-005
status: accepted
updated: 2026-12-06
tags: [adr, workflow, git]
---

# ADR-005 — One branch and one pull request for each task, no worktrees

## Context
The user is not a software engineer. The user uses the Claude Code Desktop app and GitHub Desktop.
The user must test each change in the GUI before it goes into `main`.
The Claude Code Desktop app can put each session in a separate Git worktree.
A worktree is a second working folder. GitHub Desktop and the normal folder do not show its changes until a merge.
The app is one source file, and `assets/` uses Git LFS.

## Decision
- For each task, Claude makes a new branch from `main` (for example `docs/...`, `fix/...`, `feature/...`).
- Claude makes small commits on that branch and pushes it.
- The user tests the app, makes the pull request, and merges it on GitHub.
- Do not use worktrees for now. Work in the normal repository folder.
- Do one task at a time. Use a new Claude Code session for each new task.

## Consequences
- The user can test each change with `python FamilySafeCutter.py` in the normal folder.
- Each change is easy to read and easy to revert on GitHub.
- Two tasks cannot run in parallel. If the user wants parallel sessions later, enable worktrees and write a new ADR.
- A new worktree can need `git lfs pull` before the app can find FFmpeg.

See [[PROC-004-Work-With-Claude-Code]].
