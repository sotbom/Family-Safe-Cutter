---
type: decision
id: ADR-013
status: accepted
updated: 2026-12-07
tags: [adr, release, git]
---

# ADR-013 — Local tags for development versions, release only at N.0

## Context
The user wants a version number for each development step. The user also wants a GitHub Release only for a major version. Before, a push of any tag `v*` started `release.yml`, and `release.yml` made a GitHub Release. GitHub Desktop pushes annotated tags together with the branch (`--follow-tags`).

## Decision
1. Each finished development step raises `APP_VERSION` by 0.1: 2.1, 2.2, 2.3 …
2. Each development version gets a **local, lightweight** tag: `git tag v2.1` on the last commit of that step. Lightweight tags do not go to GitHub with `--follow-tags`. Do not push them.
3. Do not make development tags with **Create Tag...** in GitHub Desktop. GitHub Desktop pushes the tags that it makes.
4. For a major release, the last development version (for example 2.6) becomes `3.0`. The tag `v3.0` is pushed ([[PROC-003-Make-A-Release]]).
5. `release.yml` starts only for tags that match `v[0-9]+.0` (v3.0, v4.0 …). A development tag that is pushed by mistake does not make a release.
6. `.github/RELEASE_NOTES.md` collects the changes of each development version for the next major release.

Decided by the user on 2026-12-07.

## Consequences
- The local history shows each step (`git tag -l`), and the window title shows the development version.
- GitHub shows only major releases.
- The local tags are only on this PC. A new clone does not have them.
- A tag like `v3.1` cannot make a release. To release a fix, a new major version is necessary, or a change to the filter in `release.yml`.
