---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, threads]
---

# Threading and UI Queue

## 1. Rule
Tkinter is not thread-safe. Only the main thread changes widgets.

## 2. Threads
| Thread | Started by | Work |
|---|---|---|
| Main | `main()` | Tk event loop, `poll_ui_queue` every 30 ms. |
| Probe | `choose_input` | `probe_media` (ffprobe). |
| Preview wait | `generate_preview` | Waits for the preview FFmpeg process. |
| Export | `start_export` | `export_video`. |
| Stderr reader | `export_video` | `read_stderr`. |
| Player IPC | `start_player` | `player_ipc_loop`: the only thread that reads and writes the mpv pipe (B-27). |

All worker threads are daemon threads.

## 3. Messages (`self.ui_queue.put((type, value))`)
| Type | Value | Main-thread action |
|---|---|---|
| `media_loaded` | dict: duration, audio, subtitles, attachments | Set duration, handles, stream info. The EXPORT button becomes green (`ready`). |
| `preview` | PNG path | `show_preview`. |
| `progress` | dict: percentage, elapsed, remaining | Progress bar, ETA text. |
| `status` | text | Status bar text. |
| `success` | output path | Set `last_output_file`, write the sidecar, start `export_report_worker` (ffprobe of the new file). |
| `export_report` | dict: path, rows | `show_done_window`: the EXPORT COMPLETE window with OPEN IN FOLDER. |
| `error` | text | Error dialog. |
| `player_ready` | None | `on_player_ready`: MPV ONLINE, load the open video. |
| `player_state` | dict: position, paused, fps | `on_player_state`: playhead text and line, red overlay. |
| `player_error` | text | `on_player_error`: MPV ERROR, PNG preview fallback. |
| `finished` | None | The button is a green EXPORT button again (`ready`; `no_media` if no video). |

## 4. How to add a message
1. In the worker, call `self.ui_queue.put(("my_type", value))`.
2. In `poll_ui_queue`, add an `elif message_type == "my_type":` branch.
3. Do not call widget methods in the worker.

## 5. Main thread → player thread
The main thread does not write to the mpv pipe. It calls `player_command(args)`, which puts the command into `self.player_commands` (a `queue.Queue`).
The player thread sends the commands in order (only the last seek of a group) and then reads the position.
Reason: on Windows, one pipe handle cannot read in one thread and write in another thread at the same time.
