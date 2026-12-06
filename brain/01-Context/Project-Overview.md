---
type: context
status: active
updated: 2026-12-06
tags: [overview]
---

# Project Overview

## 1. Purpose
Family-Safe-Cutter makes a family-safe copy of a video.
The user marks sections to remove. The app writes a new video without these sections.
The source video does not change.

## 2. Main functions
- Open a video (MKV, MP4, MOV, M4V, WebM, AVI, TS).
- Read the streams with FFprobe: duration, audio, subtitle, attachment.
- Show a frame preview at the handle position.
- Mark one or more cuts on a timeline.
- Export the kept segments as one new video.
- Keep all audio streams in sync.
- Retime SubRip (SRT) subtitles to the new timeline.
- Keep MKV attachments, for example subtitle fonts.
- Show progress, elapsed time and ETA. Let the user cancel.

## 3. Technology
| Item | Value |
|---|---|
| Language | Python 3 (CI uses 3.12) |
| GUI | Tkinter + ttk |
| Media engine | FFmpeg and FFprobe, bundled in `assets/` |
| Packaging | PyInstaller `--onedir --windowed` |
| CI/CD | GitHub Actions, `.github/workflows/release.yml` |
| Large files | Git LFS for `assets/*.exe` |
| Third-party Python packages | None |

## 4. Repository layout
```
Family-Safe-Cutter/
├── FamilySafeCutter.py        all application code
├── assets/ffmpeg.exe          Git LFS
├── assets/ffprobe.exe         Git LFS
├── icon.ico                   window and exe icon
├── requirements.txt           comments only (standard library)
├── README.md                  user documentation
├── CLAUDE.md                  context for Claude Code
├── .claude/commands/          custom Claude Code slash commands
├── .github/workflows/release.yml
└── brain/                     this Obsidian vault
```

## 5. Principles
- Reliability is more important than features.
- A simple UX is more important than more options.
- A working export pipeline is more important than clean code.
- Test each change.

Related: [[Current-State]], [[System-Overview]], [[Rules-and-Constraints]].
