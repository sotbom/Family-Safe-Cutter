---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-06 (3,945 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 28–44 | Color constants | Theme colors. See [[UI-Theme]]. |
| 47 | `class FamilySafeCutter` | All application logic. |
| 3896 | `main()` | Makes the window, sets the close handler, starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 53 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 125 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 147 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 171 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 189 | `explorer_select_command` | HELPERS | Command text `explorer /select,"<file>"` (B-11). |
| 210 | `open_output_folder` | HELPERS | OPEN FOLDER button: Explorer with the file selected, or the folder if the file is gone (B-11). |
| 256 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 313 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 341 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 355 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 361 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 408 | `build_style` | STYLE | ttk styles. |
| 557 | `build_ui` | GUI | Makes all panels and widgets and event bindings. |
| 1289 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1306 | `choose_input` | INPUT | Open dialog, reset state, default output `<name> - Family.mkv`, start probe thread. |
| 1377 | `choose_output` | INPUT | Save dialog (MKV, MP4, MOV). |
| 1402 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists, sends `media_loaded`. |
| 1524 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1548 | `format_duration_short` | TIME | Short duration text for ETA. |
| 1580–1627 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 1627 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 1778 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 1800 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 1840–1871 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 1899 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 1935 | `update_handle_labels` | TIMELINE | START / END text. |
| 1965 | `request_preview` | PREVIEW | 300 ms debounce. |
| 1989 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2095 | `show_preview` | PREVIEW | Shows the PNG. |
| 2121 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2157 | `add_current_cut` | CUTS | Adds START→END as a cut, then moves START after it. |
| 2226 | `refresh_cut_list` | CUTS | Fills the list box. |
| 2248 | `remove_selected_cut` | CUTS | Removes selected cuts. |
| 2268 | `clear_cuts` | CUTS | Removes all cuts (asks first). |
| 2294 | `get_crf` | EXPORT CALC | Quality → CRF 16 / 18 / 20. |
| 2307 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 2325 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 2360 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 2371 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 2483 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 2585 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 2648 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 2812 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 2832 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 2886 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 3037 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 3548 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 3580 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 3618 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 3643 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 3684 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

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

## 4. Unit tests (`tests/`)
Run with `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].

| File | Tests |
|---|---|
| `tests/helpers.py` | `make_app(cuts, duration)`: object without `__init__` (no window). |
| `tests/test_srt_time.py` | `srt_time_to_seconds`, `seconds_to_srt_time`. |
| `tests/test_cuts.py` | `normalize_cuts`, `calculate_kept_segments`, `calculate_output_duration`. |
| `tests/test_retime_srt.py` | `retime_srt`. |
| `tests/test_open_folder.py` | `explorer_select_command` (B-11). |
