---
type: decision
id: ADR-010
status: accepted
updated: 2026-12-07
tags: [adr, player, keys]
---

# ADR-010 — Cut keys: C mark, X / V cut to the mark or the ends, Esc = cancel or undo

## Context
Before, C set the cut start and a second C set the cut end. The end had to be after the start. Esc cancelled the start. The user wanted keys that cut everything before or after the playhead. A first version used "hold X or V, then press C", and C alone added the START..END selection. In the GUI test the user found that C alone did the same as V + C: after a cut, the selection is "after the cut → video end". The user then asked for C twice. In the second test the user asked for a visible mark, and for X / V that stop at the mark, as in CapCut.

## Decision
- C, first press: the app sets a mark at the playhead. The timeline shows a yellow dashed line at the mark.
- C, second press anywhere: the app adds the cut between the mark and the playhead. The order is not important.
- X: the app adds a cut left of the playhead. It starts at the mark when the mark is left of the playhead, else at 0.
- V: the app adds a cut right of the playhead. It ends at the mark when the mark is right of the playhead, else at the video end.
- A cut that uses the mark removes the mark. Other cuts keep it.
- Esc: when a mark is waiting, Esc cancels it. Else Esc undoes the last added cut (`cut_undo`).
- `cut_undo` keeps the cut list from before each add. New media, REMOVE SELECTED and CLEAR ALL clear it.
- The pure method `cut_key_action` holds the logic. Unit tests check it.

Decided by the user on 2026-12-07, after two GUI tests.

## Consequences
- Each key does one clear thing. There are no key combinations.
- X and V make a cut at once. Esc can undo a cut that was made by mistake.
- Esc after REMOVE or CLEAR does nothing ("NOTHING TO UNDO"), because an undo of an old add could surprise the user.
