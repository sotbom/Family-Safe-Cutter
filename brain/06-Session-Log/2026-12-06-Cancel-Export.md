---
type: session-log
date: 2026-12-06
status: done
tool: Claude Code (local, Desktop app)
branch: fix/cancel-export
tags: [session, export, cancel]
---

# 2026-12-06 — CANCEL stops FFmpeg (B-03)

## Goal
Verify backlog B-03 (CANCEL can fail) and fix it if it is real.

## Verification (before the fix)
A test script ran the real `export_video` (object without a window) on a 2-minute 1080p generated video. It set `cancel_requested` after 4 s, as the CANCEL button does.

| Run mode | App message | Result |
|---|---|---|
| `python.exe` (console, as "run from source") | "Export cancelled." | FFmpeg continued. The output file continued to grow (29 MB to 41 MB). |
| `pythonw.exe` (no console, as the windowed exe) | "Export cancelled." | FFmpeg stopped (fallback `kill()`). The partial output file stayed. |

Causes in `terminate_process`:
1. `CTRL_BREAK_EVENT` does not reach FFmpeg, because the app does not start it with `CREATE_NEW_PROCESS_GROUP`. With a console, the call has no effect and no error. Without a console, the call gives an error, and the code uses `kill()`.
2. The method did not wait for the exit. `export_video` tried to delete the output file while FFmpeg had it open. Windows refused, and the code ignored the error.

## Changes
- `FamilySafeCutter.py`: `terminate_process` now calls `kill()` and then `wait(timeout=5)`. It does nothing if there is no process or if the process has stopped. The unused `import signal` is removed (all lines move up by 1). `export_video` (protected) did not change.
- `tests/test_cancel.py`: new. 5 tests: no process, kill then wait, finished process, kill error, and a real child process.
- `brain/`: [[Export-Pipeline]] (section 5), [[Code-Map]] (all line numbers −1), [[PROC-005-Manual-Export-Test]] (step 20), [[Backlog]], [[Current-State]].

## Tests
- [x] Syntax check — result: OK.
- [x] `python -m unittest` — result: 60 tests, 57 pass, 3 expected failures (known).
- [x] The same cancel test with the fixed code, with and without a console — result: FFmpeg stops in less than 1 s. No output file and no `.family_safe_*` folder stay. No `ffmpeg.exe` process stays.
- [ ] CANCEL in the running app — the user does this before the merge.
- [ ] CANCEL in the packaged exe — after the next release.

## Decisions
- none. Use `kill()`, not a gentle stop. The app deletes the cancelled file, so a gentle stop gives no advantage. `CREATE_NEW_PROCESS_GROUP` would need a change in protected code.

## Problems
- The user wrote "Cancel export" as "confirmed" in [[Current-State]]. The message showed, but FFmpeg continued. Lesson: a message on the screen does not prove that the work stopped. Check Task Manager.

## Next
- The user tests CANCEL in the app (Task Manager: no `ffmpeg.exe`; no output file) and merges the pull request.
- Next: B-04 and B-05, or the first feature (B-11 or B-16).
