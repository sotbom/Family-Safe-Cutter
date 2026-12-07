---
type: context
status: active
updated: 2026-12-06
tags: [rules]
---

# Rules and Constraints

> [!warning] These rules protect the working export. Obey them in each change.

## 1. Protected code
Do not rewrite these methods unless the user asks for that exact change:
- `build_filter_complex`
- `prepare_subtitles`, `extract_subtitle`
- `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`
- `export_video` (the FFmpeg command)

Reason: an earlier rewrite broke the subtitle inputs. See [[ADR-001-Keep-V3-Export-Pipeline]].

## 2. FFmpeg command order
1. Put all inputs (`-i`) first: the video, then each retimed SRT file.
2. Then put `-filter_complex` and the `-map` options.
3. Then put the codec options and the metadata options.
4. Put the output path last.

Subtitle input N has the map `N:0`. The source video is input `0`.

## 3. Threads
- Only the main thread changes Tkinter widgets.
- A worker thread sends a message to `self.ui_queue`.
- `poll_ui_queue` reads the queue every 30 ms. See [[Threading-and-UI-Queue]].
- Only the player thread uses the mpv pipe. Other code calls `player_command`. See [[Player]].

## 4. Subprocesses
- Each FFmpeg, FFprobe or mpv call uses `**self.subprocess_kwargs()`.
- FFmpeg does all export work. mpv only plays the video in the app ([[ADR-007-Bundle-mpv-For-In-App-Playback]]).
- This prevents console windows on Windows.

## 5. Change process
1. Make one small change.
2. Run the unit tests: `python -m unittest -v`. See [[PROC-002-Run-From-Source]].
3. Run the app and do the test in [[PROC-005-Manual-Export-Test]].
4. Commit.
5. Do the next change.

## 6. User preferences
- The user wants complete files or complete, clear diffs. Do not give loose snippets.
- The user uses GitHub Desktop, VS Code and Obsidian on Windows.
- Keep the "hacker terminal" UI style. See [[UI-Theme]].

## 7. Versions and tags
See [[ADR-013-Local-Tags-For-Development-Versions]].
1. Each finished development step raises `APP_VERSION` by 0.1 (2.1, 2.2 …).
2. Each development version gets a local, lightweight tag: `git tag v2.1`. Do not push it.
3. Only a major release gets a pushed tag: the last development version (for example 2.6) becomes `3.0`, with the tag `v3.0`.
4. `release.yml` starts only for tags `vN.0`.

## 8. Repository hygiene
- Do not commit videos, `build/`, `dist/`, or `.family_safe_*` folders.
- FFmpeg and mpv binaries stay in Git LFS. See [[ADR-003-Bundle-FFmpeg-With-Git-LFS]] and [[ADR-007-Bundle-mpv-For-In-App-Playback]].
