---
type: procedure
id: PROC-003
status: active
updated: 2026-12-06
tags: [procedure, release]
---

# PROC-003 — Make a release

## Applicability
Use this procedure to publish a new Windows exe on GitHub.

## Procedure
> [!warning] Do the full test in [[PROC-005-Manual-Export-Test]] before a release.

1. Merge all changes to `main`.
2. Change `APP_VERSION` in `FamilySafeCutter.py` to the new version (for example `"1.2"`). The window title and the header label use this value.
3. Commit and push this change.
4. In GitHub Desktop, open the **History** tab.
5. Right-click the last commit. Select **Create Tag**.
6. Type the tag name, for example `v1.2.0`.
7. Push the tag. (Select **Push origin**.)
8. On GitHub, open **Actions**. Wait for "FamilySafeCutter Windows Release" to finish.
9. Open **Releases**. Download `FamilySafeCutter-Windows-x64.zip`.
10. Extract the zip. Start `FamilySafeCutter.exe`.
11. Do [[PROC-005-Manual-Export-Test]] with the exe.
12. Update [[Current-State]].

## Alternative (terminal)
1. Type `git tag v1.2.0`.
2. Type `git push origin v1.2.0`.

## Manual build without a release
On GitHub, open **Actions** → the workflow → **Run workflow**. The zip is a build artifact only.
