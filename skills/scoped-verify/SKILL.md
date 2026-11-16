---
name: scoped-verify
description: Use when reviewing or re-verifying a commit range (review rounds, re-review after fixes) to pick only the checks the diff can affect instead of the full suite. Uses only tools already in the repo; never installs packages.
---

# Scoped Verify

Pick checks from the diff since the **previous reviewed SHA** (or base SHA on round 1). Never add dependencies to the project to do this.

## 1. Get the scope
```bash
git diff --name-only <prev_reviewed_sha> <head_sha>
```

## 2. Choose checks

If the plan has a `## Scoped checks` table, use it. Otherwise use this default (layout: `fe/` frontend + Python backend):

The table defines required coverage, not duplicate runs. Apply step 4 before running checks, including DB changes and the final round.

| Changed paths | Run |
|---|---|
| Only `fe/**` | in `fe/`: `npm run lint`, `npm run typecheck`, `npx vitest run --changed <prev_reviewed_sha>` |
| Backend `src/**` or `tests/**` | `pytest` on the matching test files (step 3), SQLite (default env) |
| Migrations, `models`, `db/`, SQL/query code, `conftest.py`, deps or config (`pyproject.toml`, lockfiles, `Makefile`, CI) | full suite incl. Postgres (repo's full Verify) |
| Docs / `.flow/` only | no tests; say so |
| **Final round before merge** | full Verify from the plan, once |

Mixed diffs: union of the rows. When unsure which row applies, go one level wider.

## 3. Map backend changes to tests (no plugins)
- Changed test file → run it.
- Changed `src/<pkg>/<path>/<mod>.py` → `tests/test_<mod>*.py` plus `grep -rl "<mod>" tests/`.
- No match found → run the whole `tests/` on SQLite (not Postgres).

## 4. Reuse evidence
Validate the Build log against raw logs: exact `<head_sha>`, actual commands/flags, exit codes, required test coverage and relevant environment. Confirm the checkout has no untested changes. A `built` status or summary alone is not evidence; a different SHA is not reusable evidence for this HEAD.

Reuse valid results, including full Verify/Postgres for DB changes and the final round, and independently run the riskiest scoped checks. A final round alone does not require duplicate full Verify. Rerun missing/invalid checks or those affected by code/environment changes; widen to full Verify if affected scope is unclear or explicit repo/user rules require an independent full run. Record worker-limit deviations and check coverage/timeouts before accepting them; different concurrency alone does not invalidate a complete run.

## 5. Report
List: scope (files), which row(s) chose the checks, each command + exit code + pass/fail counts, and anything skipped with the reason. Separate reused Builder evidence (SHA and log paths) from checks run by the Reviewer; never describe a reused result as a fresh run. Freshly run scoped checks count as the verification evidence required by `verification-before-completion` for this scope; claims must stay limited to that scope. Repo rules and explicit independent-run requirements override this skill.
