---
type: architecture
status: active
updated: 2026-12-07
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-07 (5,943 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 25–29 | `JUMP_BEFORE_CUT`, `PLAYER_POLL_INTERVAL` | Player: double-click jumps 3 s before a cut; position poll every 0.04 s (B-27). |
| 33–39 | `QUALITY_PRESETS`, `DEFAULT_QUALITY` | Quality preset → CRF: High 18, Balanced 23, Low 28. Default Balanced ([[ADR-011-Quality-Presets-And-Size-Estimate]]). |
| 49–62 | `SIZE_BITS_PER_PIXEL`, `SIZE_SOURCE_CAP`, `EXPORT_AUDIO_KBPS` | Values for the expected file size. |
| 69–90 | Color constants (with `PLAYHEAD`, `CUT_MARK`) | Theme colors. See [[UI-Theme]]. |
| 93 | `class FamilySafeCutter` | All application logic. |
| 5892 | `main()` | Makes the window, sets the close handler (also stops mpv with `stop_player`), starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 99 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 228 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 250 | `window_layout` | HELPERS | Window height and player height (480 or 400 px) for the screen height (B-27). |
| 277 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 301 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 319 | `explorer_select_command` | HELPERS | Command text `explorer /select,"<file>"` (B-11). |
| 340 | `open_output_folder` | HELPERS | OPEN FOLDER button: Explorer with the file selected, or the folder if the file is gone (B-11). |
| 386 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 443 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 471 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 485 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 491 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 538 | `build_style` | STYLE | ttk styles. |
| 749 | `build_ui` | GUI | Makes all panels and widgets and event bindings. The header has the logo, the title, the input path field and BROWSE. |
| 1648 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1665 | `choose_input` | INPUT | Open dialog, reset state, default output folder (source folder) and name `<name>-fs.mkv`, start probe thread. |
| 1751 | `choose_output_folder` | INPUT | Folder dialog for the FOLDER field. |
| 1766 | `default_output_name` | INPUT | `<input name>-fs.mkv` (pure). |
| 1777 | `build_output_path` | INPUT | Joins FOLDER and FILE NAME, checks the name, adds `.mkv` if necessary. Returns `(path, error)` (pure) ([[ADR-014-Separate-Output-Folder-And-Name]]). |
| 1818 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists and `video_info`, sends `media_loaded`. |
| 1944 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1968 | `format_duration_short` | TIME | Short duration text for ETA. |
| 2000–2025 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 2047 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 2202 | `draw_cut_mark` | TIMELINE | Yellow dashed line (`CUT_MARK`) where C was pressed, while the mark waits. |
| 2240 | `draw_playhead` | TIMELINE | Orange player position line on the timeline (B-27). |
| 2283 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 2305 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 2345–2388 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 2416 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 2452 | `update_handle_labels` | TIMELINE | START / END text. |
| 2482 | `request_preview` | PREVIEW | With mpv: seek the player. Without mpv: 300 ms debounce, then PNG frame. |
| 2524 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2630 | `show_preview_message` / `hide_preview_message` | PREVIEW | Show or hide the text label over the player. |
| 2650 | `show_preview` | PREVIEW | Shows the PNG. |
| 2676 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2712 | `add_current_cut` | CUTS | Keeps the old list in `cut_undo`, adds START→END as a cut, then moves START after it. |
| 2786 | `refresh_cut_list` | CUTS | Fills the list box, updates the red overlay and the expected size. |
| 2815 | `remove_selected_cut` | CUTS | Removes selected cuts. Clears `cut_undo`. |
| 2837 | `clear_cuts` | CUTS | Removes all cuts (asks first). Clears `cut_undo`. |
| 2876 | `find_mpv` | PLAYER | Bundled `mpv.exe` (`find_executable`). |
| 2883 | `player_pipe_name` | PLAYER | `\\.\pipe\familysafecutter-<pid>`. |
| 2891 | `build_player_command` | PLAYER | mpv command line: `--wid`, `--no-config`, no mpv keys, `--hr-seek`, `--sid=1`, IPC pipe. |
| 2935 | `build_ipc_command` | PLAYER | One JSON IPC line (list or named arguments). |
| 2954 | `coalesce_player_commands` | PLAYER | Keeps only the last seek of a group (mouse drag). |
| 2989 | `cut_key_action` | PLAYER | Logic of C / X / V: mark, cut, or ignore ([[ADR-010-Cut-Keys-C-Mark-X-V-And-Esc-Undo]]). |
| 3067 | `frame_step_target` | PLAYER | D/F target time on the frame grid `n / fps`. |
| 3099 | `cut_at` | PLAYER | Index of the cut under a position, or `None`. |
| 3116 | `player_environment` | PLAYER | mpv environment with `__COMPAT_LAYER=DPIUNAWARE` (display scaling). |
| 3132 | `start_player` | PLAYER | Starts mpv in the video frame and the IPC thread. |
| 3192 | `player_ipc_loop` | PLAYER | Worker: the only user of the pipe. Sends commands, polls position, pause, fps. Ends quietly after `quit`. |
| 3394 | `stop_player` | PLAYER | `quit`, then kill and wait if necessary. |
| 3436–3482 | `player_command`, `player_seek`, `player_offline_message`, `export_is_running`, `player_has_media` | PLAYER | Main-thread helpers. The player keys do nothing during an export. |
| 3507–3565 | `build_resume_command`, `unload_player_for_export`, `reload_player_after_export` | PLAYER | Close mpv when EXPORT starts (frees its memory); start it again after the export at the same frame. |
| 3593–3667 | `on_player_ready`, `on_player_state`, `on_player_error` | PLAYER | Queue message handlers. |
| 3690–3759 | `build_cut_overlay`, `clear_overlay_command`, `on_video_resize`, `update_cut_overlay` | PLAYER | Red cut overlay (mpv `osd-overlay`). |
| 3799 | `install_player_keys` | PLAYER | Bind tag `PlayerKeys` on each widget except text fields. |
| 3864–4036 | `toggle_play`, `step_frame`, `cycle_subtitles`, `cut_key_pressed`, `escape_pressed`, `undo_last_cut`, `jump_to_selected_cut` | PLAYER | Space, D/F, S, C / X / V, Esc (cancel the mark, else undo), double-click on a cut. |
| 4081 | `get_crf` | EXPORT CALC | Quality preset → CRF 18 / 23 / 28 (`QUALITY_PRESETS`). |
| 4091 | `video_stream_info` | EXPORT CALC | From ffprobe JSON: width, height, fps, video kbit/s (pure). |
| 4163 | `estimate_output_bytes` | EXPORT CALC | Expected output size in bytes (pure). |
| 4215 | `format_size` | EXPORT CALC | `~850 MB` or `~2.4 GB`. |
| 4226 | `update_size_estimate` | EXPORT CALC | UI thread: sets the EXPECTED SIZE label. |
| 4264 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 4282 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 4317 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 4328 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 4440 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 4542 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 4605 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 4769 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 4789 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 4843 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 5005 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 5516 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 5548 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 5586 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 5611 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 5652 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

## 3. Important state (`__init__`)
| Attribute | Meaning |
|---|---|
| `input_file`, `output_file` | Paths. `start_export` sets `output_file` from `output_folder_var` + `output_name_var`. |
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
| `pending_cut_mark`, `cut_undo` | First C press (the mark), until the second C; cut lists before each added cut (Esc = undo). |
| `video_info` | Width, height, fps, video kbit/s of the source (for the expected size). |
| `overlay_cut`, `overlay_dirty`, `preview_height` | Red overlay state; player height. |

## 4. Unit tests (`tests/`)
Run with `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].

| File | Tests |
|---|---|
| `tests/helpers.py` | `make_app(cuts, duration)`: object without `__init__` (no window). |
| `tests/test_srt_time.py` | `srt_time_to_seconds`, `seconds_to_srt_time`. |
| `tests/test_cuts.py` | `normalize_cuts`, `calculate_kept_segments`, `calculate_output_duration`. |
| `tests/test_retime_srt.py` | `retime_srt`. |
| `tests/test_open_folder.py` | `explorer_select_command` (B-11). |
| `tests/test_output_path.py` | `default_output_name`, `build_output_path`. |
| `tests/test_estimate.py` | Quality presets (`get_crf`), `video_stream_info`, `estimate_output_bytes`, `format_size`. |
| `tests/test_player.py` | Player helpers: IPC command, seek coalescing, C / X / V keys (`cut_key_action`), Esc cancel and undo, `cut_at`, D/F target, overlay, mpv command line, window layout (B-27). |
