---
type: architecture
status: active
updated: 2026-12-07
tags: [architecture, player, preview]
---

# Player (B-27)

The bundled mpv player shows the source video, with sound and subtitles, in `[ 01 // PLAYER ]`. Decision: [[ADR-007-Bundle-mpv-For-In-App-Playback]].

## 1. Start and stop
1. `__init__` calls `start_player` 300 ms after the window shows (mpv needs the window id).
2. `start_player` starts `assets/mpv.exe` with `build_player_command` and `**self.subprocess_kwargs()`. The environment has `__COMPAT_LAYER=DPIUNAWARE` (see section 5).
3. The thread `player_ipc_loop` connects to the pipe `\\.\pipe\familysafecutter-<pid>`. Then it sends `player_ready`.
4. `choose_input` sends `loadfile <path> replace` and `pause`.
5. When the app closes, `stop_player` sends `quit`. If mpv does not stop in 1 s, it kills mpv.

Important mpv options: `--wid`, `--no-config`, `--load-scripts=no`, `--idle`, `--keep-open=always`, `--pause`, `--input-default-bindings=no`, `--input-vo-keyboard=no`, `--input-cursor=no`, `--osc=no`, `--hr-seek=yes`, `--sid=1`.
- `--sid=1` shows the first subtitle track. With `--sid=auto`, this mpv version shows only tracks with the "default" flag.

## 2. IPC thread
Only `player_ipc_loop` reads and writes the pipe. See [[Threading-and-UI-Queue]].
- Each loop: send the waiting commands (`coalesce_player_commands` keeps only the last seek), then get `time-pos`, `pause`, `container-fps`.
- If the state changes, it sends `player_state` to the UI queue.
- mpv also sends events. The thread reads lines until the reply with its `request_id`.

## 3. Keys
`install_player_keys` puts the bind tag `PlayerKeys` first on each widget, except text fields (Entry, Combobox, Text, Spinbox). So Space does not press a focused button. Each handler returns `"break"`.

| Key | Method | Action |
|---|---|---|
| Space | `toggle_play` | `cycle pause` |
| F / D | `step_frame` | Pause, then exact seek to the next / previous frame time (`frame_step_target`, grid `n / fps`). Quick presses add up from the last target. |
| C | `cut_key_pressed("c")` | 1st press: mark at the playhead (`pending_cut_mark`). The timeline shows a yellow dashed line (`draw_cut_mark`, color `CUT_MARK`). 2nd press anywhere: adds the cut between the mark and the playhead, in any order (`add_current_cut`). |
| X | `cut_key_pressed("x")` | Adds a cut left of the playhead: from the mark, when the mark is left of the playhead, else from 0. |
| V | `cut_key_pressed("v")` | Adds a cut right of the playhead: to the mark, when the mark is right of the playhead, else to the video end. |
| Esc | `escape_pressed` | Cancels a waiting mark. Else `undo_last_cut`: puts back the cut list from before the last added cut (`cut_undo`). |
| S | `cycle_subtitles` | Next subtitle track, or off. |
| Click on a cut (list) | `on_cut_selected` | Highlight the cut on the timeline. Pause, seek to the cut start. |
| Double-click on a cut | `jump_to_selected_cut` | Pause, seek to 3 s (`JUMP_BEFORE_CUT`) before the cut. |
| Left / Right (timeline) | `keyboard_move` | Move the active handle (as before). The player seeks to it. |

C key rules ([[ADR-010-Cut-Keys-C-Mark-X-V-And-Esc-Undo]]):
- `cut_key_action` (pure, unit-tested) gives the result: mark, cut or ignore. A range shorter than 0.01 s gives no cut, and the status bar shows a message.
- A cut that uses the mark ends it. An X or V cut that does not use the mark keeps it. Esc, new media and the export clear the mark.
- `cut_undo` holds the cut list before each add. New media, REMOVE SELECTED and CLEAR ALL clear it.

Why not mpv `frame-back-step`: it is slow, and mpv drops quick key presses (test: 5 quick D presses gave 3 frames).

## 4. Timeline and red overlay
- `request_preview(t)` seeks the player: `absolute+keyframes` while the mouse drags, `absolute+exact` at mouse up and for keys.
- `draw_playhead` draws the orange playhead line (`PLAYHEAD`) on the timeline.
- `update_cut_overlay`: when the playhead is inside a cut (`cut_at`), mpv shows a transparent red box, a red border and `CUT NN // start → end` (`osd-overlay`, `ass-events`). It updates when the cut changes, the cuts change, or the player size changes. See [[UI-Theme]].

## 5. Display scaling
The Tk window is "DPI unaware": Windows scales it. mpv is DPI aware. At 125 % scaling, mpv's picture was too big and moved inside the frame. With `__COMPAT_LAYER=DPIUNAWARE`, mpv uses the same scaling, and the picture fits the frame exactly (tested at 125 %).

## 6. Fallback
Without `assets/mpv.exe`, or after a player error, the status bar shows `MPV ● MISSING` or `MPV ● ERROR`. Then the PNG frame preview works as before ([[Preview-System]]). The player keys show "PLAYER OFFLINE".

## 7. During an export
The export can need more than 1 GB of memory (libx264, preset medium, 1080p: about 1.3 GB). mpv uses about 250–370 MB.
1. `start_export` calls `unload_player_for_export`: it keeps the frame time in `player_resume_position` and closes mpv (`stop_player`). The status shows `MPV ● OFF (EXPORT)`. The player area shows `EXPORTING // PLAYER IS OFF TO SAVE MEMORY`.
2. The player keys show `EXPORT RUNNING` (`export_is_running`). A handle move does not start a PNG preview.
3. The `finished` message (always sent: done, failed or cancelled) calls `reload_player_after_export`. It starts mpv again. `on_player_ready` loads the video paused at the same frame (`build_resume_command`: `loadfile` with `start=…,pause=yes`).

Only `stop` (unload the file, keep mpv open) freed only about 10 % (256 → 233 MB), so mpv closes completely.
