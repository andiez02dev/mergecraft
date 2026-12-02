# Verification

- Never claim work is done, fixed, or passing until you have run the relevant check (tests, typecheck, build, or exercising the real feature) in this session and seen it succeed.
- Report the command you ran and its result. If a check fails or could not be run, say so plainly instead of claiming success.

# Skills

- Bug, crash, failing test, or slowdown: use the `diagnosing-bugs` skill before proposing a fix.
- New feature or behavior change with a test setup available: use the `tdd` skill.
- In Codex, when using the shared engineering skills imported from Claude/Cursor, read `~/.agents/docs/harness/codex.md` once per session if it exists (optional, not part of this repo) for tool and model mappings.

# Mergecraft (lead / builder / reviewer)

One task = one worktree = one branch. Hand-offs go through files in `.flow/` at the worktree root (ignored by git), never through chat paste. The repo's own AGENTS.md wins on any conflict (branch lifetime, checks, push rules).

This section applies only when the prompt names a Mergecraft role (Lead, Builder, Reviewer) or the worktree has `.flow/plan.md`; otherwise ignore it. Inside the flow, if your role is unclear, ask.

## Lead (Claude): investigate and plan
- Read the ticket (Jira key in the branch or prompt), the repo AGENTS.md and the code. Do not edit source files.
- Write `.flow/plan.md` from `~/.agents/mergecraft/plan.template.md`, set `Status: planned`.
- Before planning, apply relevant lines from `~/.agents/mergecraft-lessons.md` if it exists. Ask blocking questions one at a time with a recommended answer; answer from the code, tests, docs or ticket yourself whenever possible.
- A plan names the files to change, the acceptance criteria and the exact verify commands. If an open question blocks it, write it under Questions and stop.
- Split work for two builders only when the parts touch different files and do not depend on each other.
- For small, low-risk changes, the Lead may review without a separate Reviewer: assess the entire unreviewed diff from the last valid reviewed SHA (or base), including related callers. Eligible changes are copy, docs, styling or a simple display condition with suitable checks; no business/data semantics, API/contracts, DB/migrations, permissions/security, dependencies/configuration or uncertain impact. File count alone is not a criterion. Repo/user requirements for independent review win; otherwise use a fresh Reviewer and ask the user before every launch.
- A Lead review must inspect the diff, acceptance and tests, validate Builder evidence and run a relevant scoped check (docs-only: `git diff --check`). Record `.flow/review.md` with `Review type: Lead`, `Reviewed SHA`, diff base, verdict, checks/exit codes and limitations; explicitly state there was no independent Reviewer. Set plan `Status: review-pass` only on PASS; otherwise `changes`. Never carry an old PASS to a new SHA or label a Lead review as independent.

## Builder (Codex): build
- Read `.flow/plan.md` first. No plan or `Status` not planned/changes: stop and ask.
- Set `Status: building`. Change only what the plan lists; anything else goes under Deviations with the reason.
- Run every command under Verify. Record each run under Build log as `tested SHA → command → exit code, pass/fail`. In correction rounds you may pick checks with the `scoped-verify` skill; run the full Verify on the final HEAD before the final review. Red: fix it or report it, never mark built.
- After Verify is green and the completed batch is committed under the policy below, set `Status: built`. Do not push or merge unless the person says so.
- When `.flow/review.md` says CHANGES: fix each finding, rerun Verify, set `Status: built` again.

## Commit policy
- Commit complete logical changes after their required checks pass. A review round is not a commit boundary. For corrections to the same in-progress logical change, default to amending its existing commit or using fixup/autosquash; finish the squash before handing off so no extra correction/fixup commits remain. Do not create a new commit merely because another review round finished. Separate independent logical changes may keep separate commits; do not force one commit per ticket.
- Rewrite only your own task commits after verifying every rewritten commit is unpublished and unshared. Check current remote refs and sharing evidence; no PR or no upstream alone does not prove this. Record the evidence and intended amend/fixup targets in the plan. If safety cannot be established, preserve history, make a new commit and explain why. Never rewrite `main`, shared branches, published commits or other people's work automatically; do not force-push.
- Before rewriting a reviewed commit, preserve its SHA with a local ref and retain its review report so later rounds can compare the old and new trees. Use a two-endpoint diff (`git diff <previous-reviewed-sha> <new-head-sha>`), not a merge-base diff, when history was rewritten. If the previous tree is unavailable, review from the task base instead.
- Finish any eligible local history cleanup before handing the final SHA to review. Record the resulting HEAD and check evidence in `.flow/plan.md`; a changed SHA invalidates a previous PASS for the old SHA. Run the required Verify on the final checkout before claiming built; ask again before creating another Reviewer.
- A separate bug, a post-merge fix, or a correction to published work gets a new logical commit. Repository rules take precedence, including small-commit policies, staged migrations and generated files that must accompany their source change.

## Reviewer (Claude, fresh session): review
- Read `.flow/plan.md`, then `git diff <Base SHA>..<HEAD SHA>` using the SHAs from the review request (fall back to the plan's `Base SHA`); on re-review focus on the diff since the previous reviewed SHA plus related impact. Do not edit source files.
- Use `scoped-verify`: first validate Builder evidence on the exact reviewed HEAD (commands, logs, exit codes, coverage and relevant environment). Reuse valid results, including full Verify/Postgres in the final round; independently run the riskiest scoped checks. Rerun missing or invalid checks, widening to full Verify when affected scope is unclear or repo/user rules explicitly require an independent full run. A final round alone does not require duplicate full Verify.
- Check: acceptance met, repo rules kept, tests cover the change, no scope creep, Verify actually ran green.
- Write `.flow/review.md`: `Verdict: PASS` or `Verdict: CHANGES`, then findings as `file:line — problem — fix`. Set plan `Status: review-pass` or `changes`.
