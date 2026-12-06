---
type: architecture
status: active
updated: 2026-12-06
tags: [architecture, timeline, cuts]
---

# Timeline and Cuts

## 1. Handles
The timeline has two handles: START (green) and END (red).
`self.active_handle` tells which handle the arrow keys move.
A mouse click selects the nearest handle and moves it (`nearest_handle`, `set_handle_from_x`).

## 2. Keyboard
| Key | Movement of the active handle |
|---|---|
| `←` / `→` | 0.1 second |
| `Shift` + `←` / `→` | 1 second |

The timeline canvas must have keyboard focus.
START always stays at least 0.01 s before END (`keyboard_move`).
Each movement calls `request_preview`. See [[Preview-System]].

## 3. Cuts
- `add_current_cut` adds `(start_time, end_time)` to `self.cuts`.
- Then `normalize_cuts` sorts the cuts and merges overlapping cuts.
- After the add, START moves to END + 0.01 s and END moves to the video end.
- The list box shows `[NN]  start  →  end`.
- The list box index is the same as the index in `self.cuts`.

## 4. Kept segments
`calculate_kept_segments` gives the time ranges between the cuts.

Example: duration 100 s, cut (20, 40) → kept segments (0, 20) and (40, 100).
Output duration = 80 s.

```mermaid
gantt
    dateFormat s
    axisFormat %S
    section Source
    kept 0-20   :a, 0, 20s
    cut 20-40   :crit, b, 20, 20s
    kept 40-100 :c, 40, 60s
```

The export, the subtitle retime and the progress percent all use these segments.
See [[Export-Pipeline]] and [[Subtitle-Retiming]].

## 5. Tests
`tests/test_cuts.py` tests `normalize_cuts` and `calculate_kept_segments`. Run `python -m unittest -v`. See [[ADR-006-Standard-Library-Unittest]].
Possible defect: a cut that starts after the video end gives a kept segment past the end. See [[Backlog]] item B-22.
