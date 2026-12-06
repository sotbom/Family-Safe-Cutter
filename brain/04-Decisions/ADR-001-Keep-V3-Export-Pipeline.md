---
type: decision
id: ADR-001
status: accepted
updated: 2026-12-06
tags: [adr, export]
---

# ADR-001 — Keep the V3 export pipeline

## Context
A V4 rewrite of the export put subtitle `-i` inputs after output options.
FFmpeg failed with "Option map ... cannot be applied to input url".

## Decision
The V3 export preparation and subtitle workflow was restored.
It is the stable baseline. Do not rewrite it for style.

## Consequences
- Changes to the protected methods need an explicit user request and a full test ([[PROC-005-Manual-Export-Test]]).
- New features (for example ETA) go around the pipeline, not inside it.
- See [[Export-Pipeline]] and [[Subtitle-Retiming]].
