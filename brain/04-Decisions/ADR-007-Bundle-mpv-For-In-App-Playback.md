---
type: decision
id: ADR-007
status: accepted
updated: 2026-12-06
tags: [adr, player, packaging]
---

# ADR-007 — Bundle mpv for in-app playback

## Context
The user must see and hear the video in the app to place cuts. The frame preview has no sound. The B-15 clip in an external player was too slow for editing.
Tkinter and the Python standard library cannot play audio and video. The bundled FFmpeg has no `ffplay.exe`.
Two options were tested: (1) FFmpeg frames into Tk plus Windows sound through `ctypes` (53 fps at 960 × 540 in a test, but much new code and sync work), (2) a bundled mpv player in the app window.
The user selected option 2.

## Decision
- Bundle `assets/mpv.exe` (Windows build from `shinchiro/mpv-winbuild-cmake`, release 20261204, mpv v0.42.0-248) with Git LFS, like FFmpeg ([[ADR-003-Bundle-FFmpeg-With-Git-LFS]]).
- Show mpv in the player frame with `--wid`. Control it with JSON commands on a Windows named pipe (`--input-ipc-server`). The Python code stays standard-library only.
- One worker thread owns the pipe. The main thread sends commands through a queue.
- Start mpv with `--no-config`, so the user's own mpv settings do not change the player.
- Start mpv with `__COMPAT_LAYER=DPIUNAWARE`, so it uses the same display scaling as the Tk window.
- FFmpeg stays the only export engine. mpv only plays.
- Without `mpv.exe`, the app works as before with the PNG frame preview.

## Consequences
- Video, sound and subtitles (with MKV fonts) play in the app. Seek and frame steps are exact.
- The repository and the release are larger: `mpv.exe` is 123 MB (Git LFS). The release zip is about 35 MB larger.
- mpv has its own license (GPL/LGPL). Add it to the third-party notice (backlog B-10).
- `CLAUDE.md` and [[Rules-and-Constraints]] must say that mpv is bundled for playback.
- A new mpv build can change options or IPC behavior. Test the player after each mpv update.

See [[Player]] and [[2026-12-06-In-App-Player]].
