---
type: decision
id: ADR-009
status: accepted
updated: 2026-12-06
tags: [adr, ci, packaging]
---

# ADR-009 — Build the exe only for a release or a manual run

## Context
[[ADR-008-Build-Workflow-For-Each-Change]] built the exe for each pull request and each push to `main`.
One merge gave 2 full builds (the pull request and `main`). Each new branch downloaded about 570 MB from Git LFS one time.
The user wants to work through versions 2.1, 2.2, 2.3 and publish only a major release (for example 3.0).
Between releases, the user does not need an exe for each change.

## Decision
- In `build.yml`, the job `build` runs only for:
  - a manual run (**Run workflow** on the Actions page, event `workflow_dispatch`), or
  - a tag `v*` (`release.yml` calls `build.yml`).
- The job `test` (syntax check and unit tests, no LFS files) still runs for each pull request and each push to `main`.
- A pull request or push that changes only `brain/**` or `*.md` files does not start `build.yml`.
- A GitHub Release still occurs only when the user pushes a tag `v*`. A change of `APP_VERSION` alone does not publish.

## Consequences
- A normal pull request takes about 15 seconds and uses no LFS download.
- The exe is not tested between releases. Use **Run workflow** for a test exe before a release.
- The LFS cache is now made only by a manual run on `main` or by a tag run. A cache from a tag run cannot be used by a later tag. So each release usually downloads about 570 MB one time. A manual run on `main` in the 7 days before the tag fills the cache for the release.
- A docs-only pull request shows no check. This is correct.
- This changes part of [[ADR-008-Build-Workflow-For-Each-Change]]. The rest of ADR-008 stays valid.
