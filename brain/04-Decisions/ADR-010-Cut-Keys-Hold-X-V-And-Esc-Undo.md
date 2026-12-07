---
type: decision
id: ADR-010
status: accepted
updated: 2026-12-07
tags: [adr, player, keys]
---

# ADR-010 — Cut keys: C, hold X / V + C, Esc = undo

## Context
Before, the user pressed C two times in the player: the first press set the cut start, the second press set the cut end. Esc cancelled a cut start. The user wants faster keys. C must add the START..END selection. Two key combinations must cut everything before or after the playhead. Tk has no chord bindings, so the app must track the held keys.

## Decision
- C adds the START..END selection as a cut (the same as ADD CUT).
- Hold X, then press C: the app adds a cut from 0 to the playhead.
- Hold V, then press C: the app adds a cut from the playhead to the video end.
- X or V alone do nothing. KeyPress and KeyRelease of X and V fill the set `held_keys`. `<FocusOut>` clears it.
- X and V held together: no cut.
- Esc undoes the last added cut. `cut_undo` keeps the cut list from before each add. New media, REMOVE SELECTED and CLEAR ALL clear `cut_undo`.
- The pure method `cut_key_range` holds the logic. Unit tests check it.
- The pending cut start (`pending_cut_start`, `next_cut_mark`) is removed.

Decided by the user on 2026-12-07.

## Consequences
- One key press makes a cut. "Cut all before / after" needs no handle moves.
- The order is important: hold X or V first. C first, then X or V, adds the selection cut.
- Esc after REMOVE or CLEAR does nothing ("NOTHING TO UNDO"), because an undo of an old add could surprise the user.
