# CLAUDE.md — Family-Safe-Cutter

Claude Code reads this file at the start of every session. Keep it short.
The full project knowledge is in the Obsidian vault `brain/` (the "Project Brain").

## 1. What this project is

- A Windows desktop app that removes unwanted sections ("cuts") from a video.
- It keeps audio sync, retimes SubRip (SRT) subtitles, and keeps MKV attachments (fonts).
- Stack: **Python 3.12 + Tkinter/ttk**, standard library only. **No Node, no Electron.**
- All media work is done by **FFmpeg / FFprobe**, playback by **mpv**, all bundled in `assets/` (Git LFS).
- Single source file: `FamilySafeCutter.py` (~3,800 lines, one class `FamilySafeCutter`).
- Version: `APP_VERSION` at the top of `FamilySafeCutter.py` (the one place; `APP_TITLE` and the header label use it).

## 2. Commands

- Run from source (Windows): `python FamilySafeCutter.py`
- Unit tests (any OS, no window, no FFmpeg): `python -m unittest -v` (`tests/`, standard-library `unittest`).
- Syntax check (any OS): `python -c "import ast;ast.parse(open('FamilySafeCutter.py',encoding='utf-8').read())"`
- CI: every pull request and push to `main` runs `.github/workflows/build.yml` (unit tests only). The exe is built only for a major tag `vN.0` (`release.yml` → GitHub Release with `FamilySafeCutter-Setup-x64.exe` (Inno Setup, `installer/FamilySafeCutter.iss`, never change its `AppId`) and `FamilySafeCutter-Windows-x64.zip`) or a manual "Run workflow".
- Note: the app finds FFmpeg **only** in `assets/` (see `get_assets_dir`, `find_executable`).
  It only looks for `ffmpeg.exe` / `ffprobe.exe`, so the GUI is Windows-only in practice.

## 3. Critical rules (do not break)

1. **Do not rewrite the export engine** unless the user asks for that exact change.
   Protected code: `build_filter_complex`, `prepare_subtitles`, `extract_subtitle`,
   `retime_srt`, `srt_time_to_seconds`, `seconds_to_srt_time`, `export_video`.
   Reason: [[ADR-001-Keep-V3-Export-Pipeline]] (`brain/04-Decisions/`).
2. In the FFmpeg export command, **all `-i` inputs come first**, then filters, maps, codecs.
3. Make **small, incremental** changes. One change → `python -m unittest` + test → commit.
4. Worker threads must **not** touch Tkinter widgets. Send messages via `self.ui_queue`
   and handle them in `poll_ui_queue`.
5. All FFmpeg/FFprobe calls must pass `**self.subprocess_kwargs()` (hides console windows).
6. Never commit videos, `build/`, `dist/`, or temporary `.family_safe_*` folders.
7. The user prefers **complete files or clear, complete diffs** over loose snippets.
8. Keep the "hacker terminal" UI style (colors at top of file, Cascadia Mono font).
9. Versions ([[ADR-013-Local-Tags-For-Development-Versions]]): each finished development step raises
   `APP_VERSION` (2.1, 2.2 …) and gets a **local, lightweight** tag (`git tag v2.1`). Never push these tags.
   Only a major release (for example 2.6 → `3.0`) gets a pushed tag `vN.0`, which makes the GitHub Release.

## 4. Code map (short)

Section headers in `FamilySafeCutter.py` are `# ===== NAME =====` comments.
Full table with line numbers: `brain/02-Architecture/Code-Map.md`.

| Area | Key methods |
|---|---|
| FFmpeg lookup | `get_assets_dir`, `find_executable`, `find_ffmpeg`, `check_ffmpeg` |
| Media input | `choose_input`, `probe_media` |
| Timeline | `draw_timeline`, `timeline_mouse_*`, `keyboard_move` |
| Preview | `request_preview` (300 ms debounce), `generate_preview`, `show_preview` |
| Cuts | `normalize_cuts`, `add_current_cut`, `calculate_kept_segments` |
| Export | `start_export` (checks) → `export_video` (worker thread) |
| UI updates | `poll_ui_queue` (every 100 ms) |

## 5. Brain protocol (do this every session)

**At start:**
1. Read `brain/00-Home.md` and `brain/01-Context/Current-State.md`.
2. Read the architecture note for the area you will change.

**At end** (or run the `/update-brain` command):
1. Update `brain/01-Context/Current-State.md`.
2. Add a session note in `brain/06-Session-Log/` (use `brain/Templates/Session-Log.md`).
3. Add an ADR in `brain/04-Decisions/` for each design decision.
4. Update the architecture note and `Code-Map.md` if code structure changed.
5. Move finished items out of `brain/05-Backlog/Backlog.md`.

## 6. Documentation style

All docs in `brain/` follow ASD-STE100 Simplified Technical English.
Rules: `brain/07-Reference/STE-100-Style-Guide.md`. Terms: `brain/01-Context/Glossary.md`.
Use Obsidian `[[wikilinks]]` between notes. Each note starts with YAML front matter.
