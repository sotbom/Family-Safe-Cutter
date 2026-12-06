---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-06 (3,854 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 28–44 | Color constants | Theme colors. See [[UI-Theme]]. |
| 47 | `class FamilySafeCutter` | All application logic. |
| 3805 | `main()` | Makes the window, sets the close handler, starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 53 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 121 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 143 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 167 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 188 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 245 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 273 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 287 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 293 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 340 | `build_style` | STYLE | ttk styles. |
| 489 | `build_ui` | GUI | Makes all panels and widgets and event bindings. |
| 1208 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1225 | `choose_input` | INPUT | Open dialog, reset state, default output `<name> - Family.mkv`, start probe thread. |
| 1296 | `choose_output` | INPUT | Save dialog (MKV, MP4, MOV). |
| 1321 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists, sends `media_loaded`. |
| 1443 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1467 | `format_duration_short` | TIME | Short duration text for ETA. |
| 1499–1546 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 1546 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 1697 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 1719 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 1759–1790 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 1818 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 1854 | `update_handle_labels` | TIMELINE | START / END text. |
| 1884 | `request_preview` | PREVIEW | 300 ms debounce. |
| 1908 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2014 | `show_preview` | PREVIEW | Shows the PNG. |
| 2040 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2076 | `add_current_cut` | CUTS | Adds START→END as a cut, then moves START after it. |
| 2145 | `refresh_cut_list` | CUTS | Fills the list box. |
| 2167 | `remove_selected_cut` | CUTS | Removes selected cuts. |
| 2187 | `clear_cuts` | CUTS | Removes all cuts (asks first). |
| 2213 | `get_crf` | EXPORT CALC | Quality → CRF 16 / 18 / 20. |
| 2226 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 2244 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 2279 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 2290 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 2402 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 2504 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 2567 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 2731 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 2751 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 2805 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 2952 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 3463 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 3495 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 3533 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 3558 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 3599 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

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

## 4. Unit tests (`tests/`)
Run with `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].

| File | Tests |
|---|---|
| `tests/helpers.py` | `make_app(cuts, duration)`: object without `__init__` (no window). |
| `tests/test_srt_time.py` | `srt_time_to_seconds`, `seconds_to_srt_time`. |
| `tests/test_cuts.py` | `normalize_cuts`, `calculate_kept_segments`, `calculate_output_duration`. |
| `tests/test_retime_srt.py` | `retime_srt`. |
