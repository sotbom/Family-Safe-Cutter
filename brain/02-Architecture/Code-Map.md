---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, code-map]
---

# Code Map — `FamilySafeCutter.py`

> [!note] Line numbers are correct on 2026-12-06 (4,366 lines). Update them when the code changes.
> To find a method fast, search for `def name`.

## 1. Module level
| Line | Item | Function |
|---|---|---|
| 14–17 | `APP_VERSION`, `APP_TITLE` | The version number (one place). The window title and the header label use it. |
| 19 | `SUPPORTED_VIDEO_TYPES` | File types for the open dialog. |
| 25–29 | `CUT_CLIP_PADDING`, `CUT_CLIP_FOLDER` | PLAY AROUND CUT: 3 s before and after the cut; temp folder name (B-15). |
| 36–52 | Color constants | Theme colors. See [[UI-Theme]]. |
| 55 | `class FamilySafeCutter` | All application logic. |
| 4304 | `main()` | Makes the window, sets the close handler (also stops the clip FFmpeg and deletes old clips), starts `mainloop`. |

## 2. Methods
| Line | Method | Section | Function |
|---|---|---|---|
| 61 | `__init__` | INIT | Sets the state, builds the UI, checks FFmpeg, starts the queue poll. |
| 140 | `get_icon_path` | HELPERS | Path to `icon.ico` (source or PyInstaller). |
| 162 | `hidden_startupinfo` | HELPERS | Windows STARTUPINFO that hides console windows. |
| 186 | `subprocess_kwargs` | HELPERS | kwargs for each subprocess (hidden window). |
| 204 | `explorer_select_command` | HELPERS | Command text `explorer /select,"<file>"` (B-11). |
| 225 | `open_output_folder` | HELPERS | OPEN FOLDER button: Explorer with the file selected, or the folder if the file is gone (B-11). |
| 271 | `get_assets_dir` | FFMPEG | Path to `assets/` (source, onedir, onefile). |
| 328 | `find_executable` | FFMPEG | Finds `<name>.exe` in `assets/` only. |
| 356 | `find_ffmpeg` | FFMPEG | `ffmpeg_override` (not set by UI) or bundled ffmpeg. |
| 370 | `find_ffprobe` | FFMPEG | Bundled ffprobe. |
| 376 | `check_ffmpeg` | FFMPEG | Sets ONLINE / MISSING status text. |
| 423 | `build_style` | STYLE | ttk styles. |
| 572 | `build_ui` | GUI | Makes all panels and widgets and event bindings. |
| 1321 | `mousewheel` | GUI | Scrolls the main canvas. |
| 1338 | `choose_input` | INPUT | Open dialog, reset state, default output `<name> - Family.mkv`, start probe thread. |
| 1409 | `choose_output` | INPUT | Save dialog (MKV, MP4, MOV). |
| 1434 | `probe_media` | PROBE | Worker: runs ffprobe, fills stream lists, sends `media_loaded`. |
| 1556 | `format_time` | TIME | `HH:MM:SS.mmm`. |
| 1580 | `format_duration_short` | TIME | Short duration text for ETA. |
| 1612–1659 | `on_timeline_resize`, `timeline_x_from_time`, `timeline_time_from_x` | TIMELINE | Coordinate conversion. |
| 1659 | `draw_timeline` | TIMELINE | Draws ruler, cuts, handles. |
| 1810 | `nearest_handle` | TIMELINE | Selects START or END near the click. |
| 1832 | `set_handle_from_x` | TIMELINE | Moves the active handle to a click position. |
| 1872–1903 | `timeline_mouse_down/drag/up/move` | TIMELINE | Mouse events. |
| 1931 | `keyboard_move` | TIMELINE | Arrow keys move the active handle. |
| 1967 | `update_handle_labels` | TIMELINE | START / END text. |
| 1997 | `request_preview` | PREVIEW | 300 ms debounce. |
| 2021 | `generate_preview` | PREVIEW | ffmpeg makes one PNG frame. |
| 2127 | `show_preview` | PREVIEW | Shows the PNG. |
| 2153 | `normalize_cuts` | CUTS | Sorts and merges overlapping cuts. |
| 2189 | `add_current_cut` | CUTS | Adds START→END as a cut, then moves START after it. |
| 2258 | `refresh_cut_list` | CUTS | Fills the list box. |
| 2280 | `remove_selected_cut` | CUTS | Removes selected cuts. |
| 2300 | `clear_cuts` | CUTS | Removes all cuts (asks first). |
| 2326 | `cut_clip_range` | CUT CLIP | Clip start and end: cut ± `CUT_CLIP_PADDING`, inside 0 and the duration (B-15). |
| 2361 | `build_cut_clip_command` | CUT CLIP | FFmpeg command for the clip: original video, first audio stream, fast H.264 + AAC MP4. |
| 2438 | `get_clip_dir` | CUT CLIP | `%TEMP%\FamilySafeCutter-clips`. |
| 2445 | `cleanup_cut_clips` | CUT CLIP | Deletes old clips. Skips a clip that a player has open. |
| 2487 | `play_selected_cut` | CUT CLIP | PLAY AROUND CUT button and double-click: checks, then starts the clip worker. |
| 2589 | `render_cut_clip` | CUT CLIP | Worker: runs FFmpeg, sends `clip_ready` or `clip_error`. |
| 2661 | `get_crf` | EXPORT CALC | Quality → CRF 16 / 18 / 20. |
| 2674 | `is_mp4_family_output` | EXPORT CALC | True for `.mp4` / `.mov` / `.m4v` output: use `mov_text`, skip attachments (B-02). |
| 2692 | `calculate_kept_segments` | EXPORT CALC | Inverse of the cuts. |
| 2727 | `calculate_output_duration` | EXPORT CALC | Sum of kept segments. |
| 2738 | `build_filter_complex` | FILTER | **Protected.** trim/atrim + concat graph. |
| 2850 | `prepare_subtitles` | SUBTITLES | **Protected.** Extract + retime each SubRip stream. |
| 2952 | `extract_subtitle` | SUBTITLES | **Protected.** ffmpeg `-map 0:N -c:s srt`. |
| 3015 | `retime_srt` | SUBTITLES | **Protected.** Moves SRT blocks to the output timeline. |
| 3179 | `srt_time_to_seconds` | SRT TIME | Parse `HH:MM:SS,mmm`. |
| 3199 | `seconds_to_srt_time` | SRT TIME | Format `HH:MM:SS,mmm`. |
| 3253 | `start_export` | EXPORT | Checks (input, cuts, output, overwrite), starts worker. |
| 3404 | `export_video` | EXPORT | **Protected.** Builds and runs the FFmpeg command, reads progress. |
| 3915 | `estimate_remaining` | ESTIMATE | ETA from percent and elapsed time. |
| 3947 | `read_stderr` | STDERR | Keeps the last 12 FFmpeg error lines. |
| 3985 | `cancel_export` | CANCEL | Asks, then sets `cancel_requested`. |
| 4010 | `terminate_process` | CANCEL | `kill()`, then wait up to 5 s for the exit (B-03). |
| 4051 | `poll_ui_queue` | QUEUE | Main-thread handler for queue messages. |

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
| `clip_process`, `clip_worker` | PLAY AROUND CUT state: the clip FFmpeg process and its thread (B-15). |

## 4. Unit tests (`tests/`)
Run with `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].

| File | Tests |
|---|---|
| `tests/helpers.py` | `make_app(cuts, duration)`: object without `__init__` (no window). |
| `tests/test_srt_time.py` | `srt_time_to_seconds`, `seconds_to_srt_time`. |
| `tests/test_cuts.py` | `normalize_cuts`, `calculate_kept_segments`, `calculate_output_duration`. |
| `tests/test_retime_srt.py` | `retime_srt`. |
| `tests/test_open_folder.py` | `explorer_select_command` (B-11). |
| `tests/test_cut_clip.py` | `cut_clip_range`, `build_cut_clip_command` (B-15). |
