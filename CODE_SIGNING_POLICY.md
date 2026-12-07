# Code signing policy

> **Status: planned.** The Windows files of Family-Safe-Cutter are **not digitally signed yet**.
> The project plans to apply for free code signing from the
> [SignPath Foundation](https://signpath.org/). This page changes when signing starts.

## Why Windows shows a warning today

Windows SmartScreen and Microsoft Defender trust a program more when it has a digital signature
and a good reputation. Family-Safe-Cutter is new and not signed. So Windows can show
**"Windows protected your PC"** or **"Unknown publisher"** for `FamilySafeCutter-Setup-x64.exe`
or `FamilySafeCutter.exe`.

To start the program: select **More info**, then **Run anyway**.

You can check that a file is the real release file: download it only from the
[Releases page](https://github.com/sotbom/Family-Safe-Cutter/releases) of this repository.
GitHub Actions builds every release file from the source code in this repository
(`.github/workflows/build.yml` and `release.yml`). No file is built on a private computer.

## When signing starts (SignPath Foundation)

Free code signing provided by [SignPath.io](https://about.signpath.io/), certificate by [SignPath Foundation](https://signpath.org/).

- Only files built by GitHub Actions from this repository are signed.
- Only `FamilySafeCutter.exe` and `FamilySafeCutter-Setup-x64.exe` are signed.
  The bundled third-party programs (FFmpeg, ffprobe, mpv in `_internal\assets`) are not changed
  and are not signed by this project (see `THIRD-PARTY-NOTICES.txt`).
- Each signing request is approved by hand by the approver below.

### Team roles

| Role | Member |
|---|---|
| Committers and reviewers | [sotbom](https://github.com/sotbom) |
| Approvers | [sotbom](https://github.com/sotbom) |

## Privacy policy

This program does not send any information to other networked systems.
It works only with the video and subtitle files that you open, and it writes its output
files (the new video, `<video>.fscuts.json` if you select it, and temporary `.family_safe_*` folders
that are deleted after the export) next to your videos. It does not write to the Windows registry.
Only when the built-in player does not work, it keeps a preview picture in the Windows temp folder
(`AppData\Local\Temp\FamilySafeCutter`), which it deletes when it closes.
The Windows setup writes only the program folder, the shortcuts and the uninstall entry.
