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
| Main | `main()` | Tk event loop, `poll_ui_queue` every 100 ms. |
| Probe | `choose_input` | `probe_media` (ffprobe). |
| Preview wait | `generate_preview` | Waits for the preview FFmpeg process. |
| Export | `start_export` | `export_video`. |
| Stderr reader | `export_video` | `read_stderr`. |
| Cut clip | `play_selected_cut` | `render_cut_clip` (FFmpeg clip for PLAY AROUND CUT, B-15). |

All worker threads are daemon threads.

## 3. Messages (`self.ui_queue.put((type, value))`)
| Type | Value | Main-thread action |
|---|---|---|
| `media_loaded` | dict: duration, audio, subtitles, attachments | Set duration, handles, stream info. |
| `preview` | PNG path | `show_preview`. |
| `progress` | dict: percentage, elapsed, remaining | Progress bar, ETA text. |
| `status` | text | Status bar text. |
| `success` | output path | Set `last_output_file`, enable OPEN FOLDER, "EXPORT COMPLETE" dialog. |
| `error` | text | Error dialog. |
| `clip_ready` | clip path | Enable PLAY AROUND CUT, open the clip with `os.startfile`. |
| `clip_error` | text | Enable PLAY AROUND CUT, error dialog. |
| `finished` | None | Enable EXPORT, disable CANCEL. |

## 4. How to add a message
1. In the worker, call `self.ui_queue.put(("my_type", value))`.
2. In `poll_ui_queue`, add an `elif message_type == "my_type":` branch.
3. Do not call widget methods in the worker.
