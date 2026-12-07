---
type: decision
id: ADR-020
status: accepted
updated: 2026-12-07
tags: [adr, packaging, signing, security]
---

# ADR-020 — No code signing now, SignPath Foundation planned

## Context
Windows SmartScreen shows "Windows protected your PC / Unknown publisher" for the exe and the setup, and Defender can flag them. The cause: the files have no digital signature and no reputation. A setup alone does not change this. Options checked on 2026-12-07:
- Azure Artifact Signing (Trusted Signing): about $9.99 per month. Individuals only in the USA or Canada. Identity check and a paid Azure account.
- SignPath Foundation: free for open-source projects. Approval is necessary. The publisher name is "SignPath Foundation".
- An OV certificate from a certificate authority: about $200–500 per year, the key on a hardware token or in a cloud service. The warning stops only after the files get reputation.

## Decision
Decided by the user on 2026-12-07:
1. Ship the files **unsigned** for now. The README and the release notes tell users to select **More info → Run anyway**.
2. Report false alarms: the user sends the exe and the setup to Microsoft (https://www.microsoft.com/en-us/wdsi/filesubmission, "Software developer").
3. The user applies to the **SignPath Foundation** (https://signpath.org/). `CODE_SIGNING_POLICY.md` is the policy page for the application.
4. Claude does not handle keys or tokens. When SignPath approves, the user adds the GitHub Actions secrets, and a new task adds the signing step to `build.yml` (Backlog B-46).

Update 2026-12-07: the user sent the files to the Microsoft portal (step 2 done). The user decided to ignore SignPath for now (step 3 on hold, Backlog B-46 `on-hold`).

## Consequences
- No cost.
- Users still see the warning until the files are signed and get reputation.
- With SignPath, the publisher shown is "SignPath Foundation", not the user's name.
- Other ways to get fewer false alarms: `--noupx` (done, [[ADR-019-Inno-Setup-Installer]]) and a PyInstaller bootloader built from source (Backlog B-45).
