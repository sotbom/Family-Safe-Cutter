---
type: decision
id: ADR-006
status: accepted
updated: 2026-12-06
tags: [adr, tests]
---

# ADR-006 — Use the standard-library `unittest` for unit tests

## Context
The project uses only the Python standard library. The user is not a software engineer and wants no extra installs.
The logic for cuts and subtitle timing is in methods of the class `FamilySafeCutter`. The class makes a Tk window in `__init__`.
Tests must run without a window, without FFmpeg, and in a cloud session.
Possible defects in the protected code must stay visible, but the tests must not change that code.

## Decision
- Use `unittest` from the standard library. Do not use pytest.
- Put the tests in `tests/`. Run them with `python -m unittest -v` from the repository folder.
- Make the test object with `FamilySafeCutter.__new__(FamilySafeCutter)` (helper `make_app` in `tests/helpers.py`). Set only `cuts` and `duration`.
- Use `tempfile.TemporaryDirectory` for SRT files.
- When a test finds a possible defect, mark it `@unittest.expectedFailure`, add a comment with the backlog ID, and add the item to [[Backlog]]. Do not fix the code in the same task.

## Consequences
- No install is necessary. The tests run on any OS, also in a cloud session.
- The `__new__` method skips `__init__`. If a tested method starts to use other attributes, the test must set them too.
- `unittest` output is less detailed than pytest output. pytest can run these tests later without a change.
- An expected failure that starts to pass shows as "unexpected success". Then remove the marker.

See [[PROC-002-Run-From-Source]] and [[2026-12-06-Unit-Tests]].
