---
type: procedure
id: PROC-001
status: active
updated: 2026-12-06
tags: [procedure, setup]
---

# PROC-001 — Set up the development environment

## Applicability
Use this procedure on a Windows PC, one time.

## Required tools
Git with Git LFS, GitHub Desktop, Python 3.12, VS Code, Obsidian, Node.js (for Claude Code CLI).

## Procedure
> [!caution] Git LFS must be installed before you clone. If not, `assets/*.exe` are small pointer files and FFmpeg does not start.

1. Install Git for Windows. Git LFS is included.
2. Open a terminal.
3. Type `git lfs install`.
4. Install Python 3.12 from python.org.
5. Select **Add python.exe to PATH** during the installation.
6. Type `python --version`. Make sure that the result is 3.10 or higher.
7. Clone the repository with GitHub Desktop.
8. Open the repository folder in VS Code.
9. Make sure that `assets/ffmpeg.exe` is larger than 50 MB.
10. If the file is small, type `git lfs pull`.
11. In Obsidian, select **Open folder as vault**.
12. Select the `brain` folder in the repository.
13. Do [[PROC-004-Work-With-Claude-Code]] step 1 to install Claude Code.

## Result
You can run the app from source. See [[PROC-002-Run-From-Source]].
