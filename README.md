# Mergecraft

Lead / Builder / Reviewer coding workflow for [Orca](https://github.com/stablyai/orca): Claude plans and coordinates, Codex builds, a fresh Claude session reviews. Hand-offs go through files in `.flow/` in each worktree.

- **Lead** (Claude, `layout.sh`): writes `.flow/plan.md`, starts the Builder automatically, **asks you before every Reviewer**, writes `.flow/pr.md` after PASS and asks before push/PR.
- **Builder** (Codex): builds, runs Verify, commits logical changes; folds review corrections into existing commits when verified unpublished and unshared, rather than adding a commit per round.
- **Reviewer** (fresh Claude): reviews the diff, validates and reuses Builder evidence on the exact HEAD, then runs risk-focused checks with `scoped-verify`. Final full Verify coverage does not require a duplicate full run; missing/invalid evidence or explicit repo/user rules may require reruns.

Small, low-risk changes (copy, docs, styling, simple display conditions with suitable checks) may be reviewed by the Lead, recorded explicitly as a Lead review on the current SHA. Business/data logic, API/DB/security changes, uncertain impact or repo/user requirements need an independent Reviewer; the Lead still asks before every Reviewer launch. Assess the whole unreviewed diff, not the number of files or the latest commit alone.

The Lead reads `~/.agents/mergecraft-lessons.md` (private, outside every repo, at most 30 lines) before planning, and adds one line after a CHANGES verdict or a corrected plan only when the cause is likely to recur. Blocking questions are asked one at a time with a recommended answer. `.flow/pr.md` includes a `How to review` section that orders files for reading: core change, consequences, tests, then config/glue.

## Layout
| Path | Installs to |
|---|---|
| `mergecraft/` | `~/.orca/mergecraft/` (layouts, coordinator guide, review template, tracker) |
| `agents/AGENTS.md` | `~/.agents/AGENTS.md`, linked as `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` |
| `agents/mergecraft/plan.template.md` | `~/.agents/mergecraft/` |
| `skills/` | `~/.agents/skills/` and `~/.claude/skills/` |
| `bin/mergecraft` | `~/.local/bin/mergecraft` (short commands, see below) |

## Install
```zsh
./install.sh                      # links targets to this repo; backs up anything it replaces
./install.sh --status             # show where each target points
./install.sh --copy               # copy instead of linking
```

## Commands
`mergecraft` works in any repo registered in Orca. The repo comes from `-r <name|path>` or the current directory.
```zsh
mergecraft new FNX-60-some-task [-b base] [-r repo]   # create a worktree; Lead left, Builder right, tracker below Lead
mergecraft open [worktree]                            # open Mergecraft; worktree = name from `mergecraft ls` or path, default cwd
mergecraft manual [worktree]                          # 4-pane manual layout
mergecraft track [worktree]                           # tracker in this terminal
mergecraft review <worktree> <round|request.md>       # Reviewer, only after you approved the round
mergecraft ls [-r repo]                               # worktrees of the current repo (all repos outside one)
mergecraft status                                     # install links
```
The default opens one terminal tab: Lead on the left, an idle Codex Builder on the right, and tracker below Lead. When a task is ready, the Lead adopts that same Builder pane through orchestration; it does not open a separate Builder tab. Opening the layout starts both CLIs but dispatches no task. The Reviewer still opens a fresh session after your consent.

Bundled skills: `scoped-verify`, `verification-before-completion`, `tdd`, `diagnosing-bugs`. `orchestration`/`orca-cli` come with Orca. Codex/Claude accounts are chosen by you in Orca; the flow never picks accounts. Repo rules always win over this flow.

## Test
`python3 mergecraft/verify_mergecraft.py` (stubs the Orca boundary; does not run real AI sessions).

MIT licensed. `tdd` and `diagnosing-bugs` are from [mattpocock/skills](https://github.com/mattpocock/skills), `verification-before-completion` from [obra/superpowers](https://github.com/obra/superpowers), both MIT; see `THIRD_PARTY_NOTICES.md`.
