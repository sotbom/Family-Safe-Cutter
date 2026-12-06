---
description: Update the Project Brain (brain/ Obsidian vault) with the work done in this session
---

Update the Project Brain in `brain/` for the work done in this session. Follow `brain/07-Reference/STE-100-Style-Guide.md` for all text.

1. Run `git status` and `git diff` (and `git log` for commits made this session) to see what changed.
2. Update `brain/01-Context/Current-State.md`: the "What works", "Not yet verified", "Recent changes" and "Next step" sections. Set `updated:` in the front matter to today.
3. Create `brain/06-Session-Log/YYYY-MM-DD-<short-title>.md` from `brain/Templates/Session-Log.md`. Fill in goal, changes, tests (say what was and was not tested), decisions, problems, next. Link it from Current-State "Recent changes" and update the "Latest" link in `brain/00-Home.md`.
4. For each design decision, add `brain/04-Decisions/ADR-NNN-<title>.md` from `brain/Templates/ADR.md` and link it in `brain/00-Home.md`.
5. If code structure changed, update `brain/02-Architecture/Code-Map.md` (method names and line numbers; check with `grep -n "def " FamilySafeCutter.py`) and the matching architecture note.
6. In `brain/05-Backlog/Backlog.md`, move finished items to "Done", and add new defects or ideas found.
7. If a rule changed, update `CLAUDE.md` and `brain/01-Context/Rules-and-Constraints.md`.
8. Check that every `[[wikilink]]` you added points to an existing note.
9. Show a short summary of the vault changes. Do not commit unless the user asks.

$ARGUMENTS
