---
type: decision
id: ADR-003
status: accepted
updated: 2026-12-06
tags: [adr, ffmpeg]
---

# ADR-003 — Bundle FFmpeg with Git LFS

## Context
The app must find FFmpeg without user setup. The FFmpeg binaries are large.

## Decision
Keep `assets/ffmpeg.exe` and `assets/ffprobe.exe` in the repository through Git LFS.
The app looks for FFmpeg only in `assets/`.

## Consequences
- Developers must install Git LFS before they clone.
- CI checks out with `lfs: true`.
- FFmpeg has its own license. Add a third-party notice to releases. See [[Backlog]] B-10.
