---
type: decision
id: ADR-004
status: accepted
updated: 2026-12-06
tags: [adr, docs]
---

# ADR-004 — Keep the Project Brain in the repository

## Context
The user wants a persistent knowledge base in Obsidian.
Claude Code sessions (local and cloud) must read and update it.

## Decision
The Obsidian vault is the `brain/` folder in the repository.
`CLAUDE.md` at the repository root points to it.
All notes use ASD-STE100 style ([[STE-100-Style-Guide]]).

## Consequences
- Git versions the vault together with the code.
- Cloud sessions can read the vault. A vault outside the repository is not visible to them.
- Obsidian per-user files (`workspace*.json`, cache) are in `.gitignore`.
