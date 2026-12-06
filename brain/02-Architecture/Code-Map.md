---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-06 (5,247 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 25–29 | `JUMP_BEFORE_CUT`, `PLAYER_POLL_INTERVAL` | Player: double-click jumps 3 s before a cut; position poll every 0.04 s (B-27). |
| 36–54 | Color constants (with `PLAYHEAD`) | Theme colors. See [[UI-Theme]]. |
| 57 | `class FamilySafeCutter` | All application logic. |
| 5196 | `main()` | Makes the window, sets the close handler (also stops mpv with `stop_player`), starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 63 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 185 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 234 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 207 | `window_layout` | HELPERS | Window height and player height (480 or 400 px) for the screen height (B-27). |
| 258 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 276 | `explorer_select_command` | HELPERS | Command text `explorer /select,"<file>"` (B-11). |
| 297 | `open_output_folder` | HELPERS | OPEN FOLDER button: Explorer with the file selected, or the folder if the file is gone (B-11). |
| 343 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 400 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 428 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 442 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 448 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 495 | `build_style` | STYLE | ttk styles. |
| 644 | `build_ui` | GUI | Makes all panels and widgets and event bindings. |
| 1446 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1463 | `choose_input` | INPUT | Open dialog, reset state, default output `<name> - Family.mkv`, start probe thread. |
| 1546 | `choose_output` | INPUT | Save dialog (MKV, MP4, MOV). |
| 1571 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists, sends `media_loaded`. |
| 1693 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1717 | `format_duration_short` | TIME | Short duration text for ETA. |
| 1749–1774 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 1796 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 1949 | `draw_playhead` | TIMELINE | Orange player position line on the timeline (B-27). |
| 1992 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 2014 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 2054–2097 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 2125 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 2161 | `update_handle_labels` | TIMELINE | START / END text. |
| 2191 | `request_preview` | PREVIEW | With mpv: seek the player. Without mpv: 300 ms debounce, then PNG frame. |
| 2228 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2334 | `show_preview_message` / `hide_preview_message` | PREVIEW | Show or hide the text label over the player. |
| 2354 | `show_preview` | PREVIEW | Shows the PNG. |
| 2380 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2416 | `add_current_cut` | CUTS | Adds START→END as a cut, then moves START after it. |
| 2485 | `refresh_cut_list` | CUTS | Fills the list box. |
| 2511 | `remove_selected_cut` | CUTS | Removes selected cuts. |
| 2531 | `clear_cuts` | CUTS | Removes all cuts (asks first). |
| 2568 | `find_mpv` | PLAYER | Bundled `mpv.exe` (`find_executable`). |
| 2575 | `player_pipe_name` | PLAYER | `\\.\pipe\familysafecutter-<pid>`. |
| 2583 | `build_player_command` | PLAYER | mpv command line: `--wid`, `--no-config`, no mpv keys, `--hr-seek`, `--sid=1`, IPC pipe. |
| 2627 | `build_ipc_command` | PLAYER | One JSON IPC line (list or named arguments). |
| 2646 | `coalesce_player_commands` | PLAYER | Keeps only the last seek of a group (mouse drag). |
| 2681 | `next_cut_mark` | PLAYER | C key logic: start, cut, or ignore. |
| 2717 | `frame_step_target` | PLAYER | D/F target time on the frame grid `n / fps`. |
| 2749 | `cut_at` | PLAYER | Index of the cut under a position, or `None`. |
| 2766 | `player_environment` | PLAYER | mpv environment with `__COMPAT_LAYER=DPIUNAWARE` (display scaling). |
| 2782 | `start_player` | PLAYER | Starts mpv in the video frame and the IPC thread. |
| 2842 | `player_ipc_loop` | PLAYER | Worker: the only user of the pipe. Sends commands, polls position, pause, fps. |
| 3030 | `stop_player` | PLAYER | `quit`, then kill and wait if necessary. |
| 3072–3111 | `player_command`, `player_seek`, `player_offline_message`, `player_has_media` | PLAYER | Main-thread helpers. |
| 3127–3187 | `on_player_ready`, `on_player_state`, `on_player_error` | PLAYER | Queue message handlers. |
| 3210–3279 | `build_cut_overlay`, `clear_overlay_command`, `on_video_resize`, `update_cut_overlay` | PLAYER | Red cut overlay (mpv `osd-overlay`). |
| 3319 | `install_player_keys` | PLAYER | Bind tag `PlayerKeys` on each widget except text fields. |
| 3380–3520 | `toggle_play`, `step_frame`, `cycle_subtitles`, `mark_cut_at_playhead`, `cancel_cut_mark`, `jump_to_selected_cut` | PLAYER | Space, D/F, S, C, Esc, double-click on a cut. |
| 3565 | `get_crf` | EXPORT CALC | Quality → CRF 16 / 18 / 20. |
| 3578 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 3596 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 3631 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 3642 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 3754 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 3856 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 3919 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 4083 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 4103 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 4157 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 4313 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 4824 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 4856 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 4894 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 4919 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 4960 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

## 3. Important state (`__init__`)
| Attribute | Meaning |
|---|---|
| `input_file`, `output_file` | Paths. |
| `duration` | Source duration in seconds. |
| `cuts` | List of `(start, end)` tuples, normalized. |
| `audio_streams`, `subtitle_streams`, `attachment_streams` | ffprobe stream dicts. |
| `start_time`, `end_time`, `active_handle` | Handle state. |
| `process`, `worker`, `cancel_requested` | Export state. |
| `preview_job`, `preview_process`, `preview_image` | Preview state. |
| `ui_queue` | Worker → GUI messages. |
| `export_started_at`, `export_output_duration`, `export_temp_dir`, `last_ffmpeg_error` | Export progress and errors. |
| `last_output_file` | The last file that was exported without error. The OPEN FOLDER button uses it (B-11). |
| `player_process`, `player_thread`, `player_commands`, `player_stop`, `player_ready` | Player process, IPC thread, command queue (B-27). |
| `player_position`, `player_paused`, `player_fps`, `step_target`, `step_time` | Player state from mpv; last D/F target. |
| `pending_cut_start`, `overlay_cut`, `overlay_dirty`, `preview_height` | C key start; red overlay state; player height. |

## 4. Unit tests (`tests/`)
Run with `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].

| File | Tests |
|---|---|
| `tests/helpers.py` | `make_app(cuts, duration)`: object without `__init__` (no window). |
| `tests/test_srt_time.py` | `srt_time_to_seconds`, `seconds_to_srt_time`. |
| `tests/test_cuts.py` | `normalize_cuts`, `calculate_kept_segments`, `calculate_output_duration`. |
| `tests/test_retime_srt.py` | `retime_srt`. |
| `tests/test_open_folder.py` | `explorer_select_command` (B-11). |
| `tests/test_player.py` | Player helpers: IPC command, seek coalescing, C key, `cut_at`, D/F target, overlay, mpv command line, window layout (B-27). |
