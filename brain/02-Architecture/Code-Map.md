---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-06 (5,387 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 25–29 | `JUMP_BEFORE_CUT`, `PLAYER_POLL_INTERVAL` | Player: double-click jumps 3 s before a cut; position poll every 0.04 s (B-27). |
| 36–54 | Color constants (with `PLAYHEAD`) | Theme colors. See [[UI-Theme]]. |
| 57 | `class FamilySafeCutter` | All application logic. |
| 5336 | `main()` | Makes the window, sets the close handler (also stops mpv with `stop_player`), starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 63 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 189 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 238 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 211 | `window_layout` | HELPERS | Window height and player height (480 or 400 px) for the screen height (B-27). |
| 262 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 280 | `explorer_select_command` | HELPERS | Command text `explorer /select,"<file>"` (B-11). |
| 301 | `open_output_folder` | HELPERS | OPEN FOLDER button: Explorer with the file selected, or the folder if the file is gone (B-11). |
| 347 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 404 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 432 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 446 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 452 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 499 | `build_style` | STYLE | ttk styles. |
| 648 | `build_ui` | GUI | Makes all panels and widgets and event bindings. |
| 1450 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1467 | `choose_input` | INPUT | Open dialog, reset state, default output `<name> - Family.mkv`, start probe thread. |
| 1550 | `choose_output` | INPUT | Save dialog (MKV, MP4, MOV). |
| 1575 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists, sends `media_loaded`. |
| 1697 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1721 | `format_duration_short` | TIME | Short duration text for ETA. |
| 1749–1774 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 1800 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 1953 | `draw_playhead` | TIMELINE | Orange player position line on the timeline (B-27). |
| 1996 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 2018 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 2054–2097 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 2129 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 2165 | `update_handle_labels` | TIMELINE | START / END text. |
| 2195 | `request_preview` | PREVIEW | With mpv: seek the player. Without mpv: 300 ms debounce, then PNG frame. |
| 2237 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2343 | `show_preview_message` / `hide_preview_message` | PREVIEW | Show or hide the text label over the player. |
| 2363 | `show_preview` | PREVIEW | Shows the PNG. |
| 2389 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2425 | `add_current_cut` | CUTS | Adds START→END as a cut, then moves START after it. |
| 2494 | `refresh_cut_list` | CUTS | Fills the list box. |
| 2520 | `remove_selected_cut` | CUTS | Removes selected cuts. |
| 2540 | `clear_cuts` | CUTS | Removes all cuts (asks first). |
| 2577 | `find_mpv` | PLAYER | Bundled `mpv.exe` (`find_executable`). |
| 2584 | `player_pipe_name` | PLAYER | `\\.\pipe\familysafecutter-<pid>`. |
| 2592 | `build_player_command` | PLAYER | mpv command line: `--wid`, `--no-config`, no mpv keys, `--hr-seek`, `--sid=1`, IPC pipe. |
| 2636 | `build_ipc_command` | PLAYER | One JSON IPC line (list or named arguments). |
| 2655 | `coalesce_player_commands` | PLAYER | Keeps only the last seek of a group (mouse drag). |
| 2690 | `next_cut_mark` | PLAYER | C key logic: start, cut, or ignore. |
| 2726 | `frame_step_target` | PLAYER | D/F target time on the frame grid `n / fps`. |
| 2758 | `cut_at` | PLAYER | Index of the cut under a position, or `None`. |
| 2775 | `player_environment` | PLAYER | mpv environment with `__COMPAT_LAYER=DPIUNAWARE` (display scaling). |
| 2791 | `start_player` | PLAYER | Starts mpv in the video frame and the IPC thread. |
| 2851 | `player_ipc_loop` | PLAYER | Worker: the only user of the pipe. Sends commands, polls position, pause, fps. Ends quietly after `quit`. |
| 3053 | `stop_player` | PLAYER | `quit`, then kill and wait if necessary. |
| 3095–3141 | `player_command`, `player_seek`, `player_offline_message`, `export_is_running`, `player_has_media` | PLAYER | Main-thread helpers. The player keys do nothing during an export. |
| 3166–3224 | `build_resume_command`, `unload_player_for_export`, `reload_player_after_export` | PLAYER | Close mpv when EXPORT starts (frees its memory); start it again after the export at the same frame. |
| 3252–3326 | `on_player_ready`, `on_player_state`, `on_player_error` | PLAYER | Queue message handlers. |
| 3349–3418 | `build_cut_overlay`, `clear_overlay_command`, `on_video_resize`, `update_cut_overlay` | PLAYER | Red cut overlay (mpv `osd-overlay`). |
| 3458 | `install_player_keys` | PLAYER | Bind tag `PlayerKeys` on each widget except text fields. |
| 3519–3659 | `toggle_play`, `step_frame`, `cycle_subtitles`, `mark_cut_at_playhead`, `cancel_cut_mark`, `jump_to_selected_cut` | PLAYER | Space, D/F, S, C, Esc, double-click on a cut. |
| 3704 | `get_crf` | EXPORT CALC | Quality → CRF 16 / 18 / 20. |
| 3717 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 3735 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 3770 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 3781 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 3893 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 3995 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 4058 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 4222 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 4242 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 4296 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 4451 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 4962 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 4994 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 5032 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 5057 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 5098 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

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
| `player_resume_position` | Frame time to load again after an export (mpv is closed during the export). |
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
