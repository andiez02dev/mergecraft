# Verification

- Never claim work is done, fixed, or passing until you have run the relevant check (tests, typecheck, build, or exercising the real feature) in this session and seen it succeed.
- Report the command you ran and its result. If a check fails or could not be run, say so plainly instead of claiming success.

# Skills

- Bug, crash, failing test, or slowdown: use the `diagnosing-bugs` skill before proposing a fix.
- New feature or behavior change with a test setup available: use the `tdd` skill.
- In Codex, when using the shared engineering skills imported from Claude/Cursor, read `~/.agents/docs/harness/codex.md` once per session if it exists (optional, not part of this repo) for tool and model mappings.

# Mergecraft

Applies only when the prompt names a Mergecraft role (Lead, Builder, Reviewer) or the worktree has `.flow/plan.md`; otherwise ignore it. Then read your role file before anything else: Lead `~/.orca/mergecraft/coordinator.md` (already your system prompt when opened by `layout.sh`), Builder `~/.agents/mergecraft/builder.md`, Reviewer `~/.agents/mergecraft/reviewer.md`. One task = one worktree = one branch; hand-offs go through files in `.flow/` at the worktree root (ignored by git), never through chat paste. The repo's own AGENTS.md wins on any conflict (branch lifetime, checks, push rules). If your role is unclear, ask.
