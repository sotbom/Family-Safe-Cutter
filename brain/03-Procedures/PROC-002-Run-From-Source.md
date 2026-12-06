---
type: procedure
id: PROC-002
status: active
updated: 2026-12-06
tags: [procedure, run]
---

# PROC-002 — Run the app from source

## Applicability
Use this procedure to test a change before you commit it.

## Procedure
1. Open a terminal in the repository folder.
2. Type `python FamilySafeCutter.py`.
3. Make sure that the status bar shows `FFMPEG ● ONLINE`.
4. Make sure that the status bar shows `FFPROBE ● ONLINE`.
5. If the status shows `MISSING`, do [[PROC-001-Set-Up-Dev-Environment]] steps 9 and 10.
6. Do the test in [[PROC-005-Manual-Export-Test]].

## Unit tests (any OS, also in a cloud session)
1. Open a terminal in the repository folder.
2. Type `python -m unittest -v`.
3. Make sure that the last line shows `OK`.
4. If a test fails, do not commit. Find the cause first.

Note: "expected failure" is not an error. These tests show possible defects in [[Backlog]]. See [[ADR-006-Standard-Library-Unittest]].

## Quick syntax check (any OS, also in a cloud session)
1. Type `python -c "import ast;ast.parse(open('FamilySafeCutter.py',encoding='utf-8').read())"`.
2. Make sure that there is no error output.
