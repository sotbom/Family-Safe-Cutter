---
type: index
status: active
updated: 2026-12-07
tags: [home, moc]
---

# Family-Safe-Cutter — Project Brain

This vault holds all the knowledge about Family-Safe-Cutter.
Humans and Claude Code sessions use it.
Start here. Follow the links.

> [!info] How to open this vault
> In Obsidian, select **Open folder as vault**. Select the `brain` folder in your local clone.
> GitHub Desktop syncs the vault together with the code.

## 1. Context — read first
- [[Project-Overview]] — what the app is and why it exists.
- [[Current-State]] — what works now, the version, and the last changes.
- [[Rules-and-Constraints]] — the rules that you must not break.
- [[Glossary]] — the approved terms.

## 2. Architecture — how the code works
- [[System-Overview]] — the data flow, with a diagram.
- [[Code-Map]] — each method, its function, and its line.
- [[Timeline-and-Cuts]]
- [[Preview-System]]
- [[Player]]
- [[Export-Pipeline]]
- [[Subtitle-Retiming]]
- [[Subtitle-Tracks-And-Add-Subtitle]] — track names, the stored cut list, ADD SUBTITLE, why subtitle text can change.
- [[Threading-and-UI-Queue]]
- [[FFmpeg-Discovery-and-Packaging]]
- [[UI-Theme]]

## 3. Procedures — how to do tasks
- [[PROC-001-Set-Up-Dev-Environment]]
- [[PROC-002-Run-From-Source]]
- [[PROC-003-Make-A-Release]]
- [[PROC-004-Work-With-Claude-Code]]
- [[PROC-005-Manual-Export-Test]]

## 4. Decisions (ADR)
- [[ADR-001-Keep-V3-Export-Pipeline]]
- [[ADR-002-PyInstaller-Onedir]]
- [[ADR-003-Bundle-FFmpeg-With-Git-LFS]]
- [[ADR-004-Brain-In-Repo]]
- [[ADR-005-Branch-And-PR-Per-Task]]
- [[ADR-006-Standard-Library-Unittest]]
- [[ADR-007-Bundle-mpv-For-In-App-Playback]]
- [[ADR-008-Build-Workflow-For-Each-Change]]
- [[ADR-009-Build-Exe-Only-For-Releases]]
- [[ADR-010-Cut-Keys-C-Mark-X-V-And-Esc-Undo]]
- [[ADR-011-Quality-Presets-And-Size-Estimate]]
- [[ADR-012-Logo-And-Input-In-Header]]
- [[ADR-013-Local-Tags-For-Development-Versions]]
- [[ADR-014-Separate-Output-Folder-And-Name]]
- [[ADR-015-Keep-Subtitle-Track-Names]]
- [[ADR-016-Store-Cut-List-In-Export]]
- [[ADR-017-Add-Subtitle-To-Cut-Video]]
- [[ADR-018-Skip-Empty-Subtitle-Tracks]]
- [[ADR-019-Inno-Setup-Installer]]
- [[ADR-020-No-Signing-Now-SignPath-Planned]]
- [[ADR-021-Export-Cancel-Button-And-Done-Window]]
- [[ADR-022-Optional-Cut-List-File-And-Temp-Preview]]

## 5. Planning
- [[Backlog]] — ideas and possible defects.
- [[Known-Limitations]]

## 6. History and reference
- Session logs: folder `06-Session-Log/`. Latest: [[2026-12-07-Export-Button-Done-Window-Cut-Click]].
- [[STE-100-Style-Guide]] — the writing rules for this vault.
- [[Legacy-ChatGPT-Handoff]] — the old handoff document (historical).

## 7. Templates
- [[Session-Log]], [[ADR]], [[Procedure]], [[Feature-Spec]]
