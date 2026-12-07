---
type: decision
id: ADR-012
status: accepted
updated: 2026-12-07
tags: [adr, ui]
---

# ADR-012 — New logo, input field in the header

## Context
The header row had a large empty area right of the title. The `[ 01 // INPUT MEDIA ]` panel below it used vertical space for one path field and one button. The old icon did not show what the app does.

## Decision
- The header holds the logo, the title, the input path field and BROWSE. The path field fills the free width. BROWSE is at the right.
- The INPUT MEDIA panel is removed. The other panels are now 01 PLAYER, 02 CUT TIMELINE, 03 CUTS, 04 OUTPUT.
- New logo: a green timeline bar with a red cut in the middle, on a dark tile. `tools/make_icon.py` makes `icon.ico` with the standard library only (no Pillow). The header draws the same mark with three canvas rectangles.

Decided by the user on 2026-12-07 (drawing on a screenshot, then a preview of the icon).

## Consequences
- More vertical space for the player and the timeline.
- To change the logo, edit and run `tools/make_icon.py`, then change the header rectangles in `build_ui`.
