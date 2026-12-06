---
type: procedure
id: PROC-004
status: active
updated: 2026-12-06
tags: [procedure, claude-code, workflow]
---

# PROC-004 — Work with Claude Code

## Applicability
Use this procedure for each feature or defect.

## Two ways to use Claude Code
| Mode | Use it for | Limit |
|---|---|---|
| Local (CLI or VS Code extension on your PC) | GUI changes, tests with real videos | Uses your PC |
| Cloud (claude.ai/code) | Docs, refactors, unit tests, code review | Cannot show the Windows GUI |

Both modes read `CLAUDE.md` automatically. Both can read and update this vault.

## Procedure A — Install (one time)
1. Open a terminal.
2. Type `npm install -g @anthropic-ai/claude-code`.
3. Type `claude --version`. Make sure that you see a version number.
4. Optional: in VS Code, install the extension **Claude Code**.

## Procedure B — Do one feature (local)
1. In GitHub Desktop, select **Current branch → New branch**. Type a name, for example `feature/recent-files`.
2. Open a terminal in the repository folder.
3. Type `claude`.
4. Describe the feature in one or two sentences. Name the area, for example "the cut list".
5. Ask Claude for a plan first. (Press `Shift+Tab` to select plan mode.)
6. Read the plan. Approve it or correct it.
7. Let Claude make the change.
8. Do [[PROC-002-Run-From-Source]] and [[PROC-005-Manual-Export-Test]].
9. Tell Claude about each problem. Repeat steps 7 and 8.
10. Type `/update-brain`. Claude updates this vault.
11. In GitHub Desktop, read the changes. Commit. Push.
12. On GitHub, make a pull request to `main`. Merge it.
13. For a release, do [[PROC-003-Make-A-Release]].

## Procedure C — Do one task (cloud)
1. Open claude.ai/code. Select the repository.
2. Describe the task.
3. Claude pushes the work to a branch `claude/...`.
4. In GitHub Desktop, select **Fetch origin**. Select the branch.
5. Do [[PROC-002-Run-From-Source]] on your PC.
6. Merge the branch when the test is satisfactory.

## Procedure D — Do one task (Claude Code Desktop app)
Rule: [[ADR-005-Branch-And-PR-Per-Task]]. Keep worktrees off.
1. Start a new session in the Code tab. Select the repository folder.
2. Select plan mode. Describe the task.
3. Read the plan. Approve it or correct it.
4. Claude makes a branch from `main`, makes the change, and does the checks.
5. Do [[PROC-002-Run-From-Source]]. For export changes, also do [[PROC-005-Manual-Export-Test]].
6. Claude updates this vault (`/update-brain`), commits, and pushes the branch.
7. In GitHub Desktop, select the branch. Select **Create Pull Request**. The browser opens GitHub.
8. On GitHub, read **Files changed**. Select **Merge pull request**, then **Confirm merge**, then **Delete branch**.
9. In GitHub Desktop, select `main`. Select **Fetch origin**, then **Pull origin**.

## Good prompts
- "Read brain/02-Architecture/Export-Pipeline.md. Then add …"
- "Do not change the protected export code. Only change the UI for …"
- "Give me the complete changed method."

## Useful commands in a Claude Code session
| Command | Function |
|---|---|
| `/update-brain` | Update this vault (project command in `.claude/commands/`). |
| `/init` | Make a new `CLAUDE.md` (not necessary, the file exists). |
| `/code-review` | Review the current changes. |
| `Shift+Tab` | Change the permission mode (plan mode). |
| `Esc` | Stop Claude. |
