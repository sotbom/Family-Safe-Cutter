---
type: context
status: active
updated: 2026-12-06
tags: [state]
---

# Current State

> [!note] Update this note at the end of each work session.

## 1. Version
- Application title: `FAMILY-SAFE CUTTER - V1.1` (`APP_TITLE` in `FamilySafeCutter.py`).
- Branch for development: `main`. Claude cloud sessions use `claude/...` branches.
- Releases: tags `v*` start the Windows build.

## 2. What works (confirmed by the user)
- [x] Open video and probe streams.
- [x] Frame preview with 300 ms debounce.
- [x] Timeline with START and END handles (mouse and keyboard).
- [x] Multiple cuts, merge of overlapping cuts, remove and clear.
- [x] Export with libx264 + AAC 320k, all audio streams.
- [x] SRT subtitle retiming.
- [x] MKV attachments copied.
- [x] Progress bar, elapsed time, ETA.
- [x] Cancel export.
- [x] Windows exe built by GitHub Actions, FFmpeg bundled, no console window.

## 3. Not yet verified
- Cancel on the packaged exe. See [[Backlog]] item B-03.
- MP4 output when the source has SRT subtitles. See [[Backlog]] item B-02.

## 4. Recent changes
| Date | Change | Note |
|---|---|---|
| 2026-12-06 | Project Brain and `CLAUDE.md` added. Old handoff moved to `07-Reference`. | [[2026-12-06-Brain-Setup]] |
| before | Icon added, pipeline updated, file name and title bar updated. | git log |

## 5. Next step
- The user selects the next feature from [[Backlog]].
