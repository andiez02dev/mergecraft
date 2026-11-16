# Review request — <task> — round <n>

Role: Reviewer (Claude, fresh session). Start only after the Lead has the user's consent for this round. Do not edit source; you may write the report and status in .flow. If dispatched by Orca, follow its preamble and report through orchestration.

Plan: <plan-path>
Base SHA: <base-commit>
Head SHA: <commit-to-review>
Round: <n>
Previous review: <report or none>
Previous reviewed SHA: <commit or none>
Previous review ref: <local ref preserving that SHA before amend/rebase, or none; if unavailable review from Base SHA>
Report: .flow/review.md

## Scope and acceptance
- <files/features, acceptance to check>
- <later rounds: findings to confirm, new diff, related impact>

## Verify
Builder evidence: <tested HEAD, Build log and raw log paths, commands, exit codes, environment and any deviations>

Additional Reviewer checks (risk-focused checks and any missing/invalid checks; explain each choice):
```sh
<exact commands and environment conditions>
```

Read the plan and repo rules; confirm base/head and that no checkout is changing; repo rules take precedence. Read the diff and related code, acceptance, scope and tests. After amend/rebase use `git diff <previous-reviewed-sha> <head-sha>` to compare trees, not a merge-base diff; if the old tree is unavailable, review from Base SHA. Use `scoped-verify` (diff since the previous reviewed SHA): validate Builder commands, raw logs, exit codes, coverage and relevant environment on this exact HEAD before reusing results. Full Verify/Postgres in the final round may be covered by valid Builder evidence; independently run the riskiest scoped checks. Rerun missing/invalid checks; require full Verify again only when affected scope is unclear or explicit repo/user rules require an independent full run. A final round alone does not require duplicate full Verify. Record deviations such as worker limits and confirm no required tests were omitted. Red or unrunnable checks must be stated, never reported as PASS. A `built` status is not evidence.

Report:
```text
Verdict: PASS or CHANGES
Reviewed SHA: <commit actually reviewed>
Blocking findings:
- file:line — problem — fix
Optional suggestions:
- <non-blocking>
Checks:
- Reused Builder evidence: <tested SHA, command, exit code, pass/fail, log>
- Run by Reviewer: <command> → <exit code, pass/fail, log>
Limitations:
- <what was not verified>
```

Functional, data, security, accessibility, acceptance/rules issues or missing evidence may block. Style preferences without concrete harm are optional. Set plan `Status: review-pass` on PASS or `Status: changes` on CHANGES; do not commit source, push or merge. Do not create another Reviewer.
