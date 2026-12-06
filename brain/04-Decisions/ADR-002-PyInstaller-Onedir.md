---
type: decision
id: ADR-002
status: accepted
updated: 2026-12-06
tags: [adr, packaging]
---

# ADR-002 — Package with PyInstaller onedir

## Context
End users must not install Python or FFmpeg, or change PATH.

## Decision
Use PyInstaller `--onedir --windowed`. Build in GitHub Actions on a `v*` tag.
Ship a zip of the folder.

## Consequences
- Easier to debug than onefile. Faster start (no extraction).
- The user must extract a zip. A later option is onefile or an installer. See [[Backlog]].
- See [[FFmpeg-Discovery-and-Packaging]].
- Since [[ADR-008-Build-Workflow-For-Each-Change]], `build.yml` also builds the exe for each pull request. `release.yml` reuses it.
