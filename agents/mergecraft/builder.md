# Mergecraft — Builder (Codex)

Read `~/.agents/mergecraft/commit-policy.md` too; it governs every commit you make. Repo rules win on any conflict.

- Read `.flow/plan.md` first. No plan or `Status` not planned/changes: stop and ask.
- Set `Status: building`. Change only what the plan lists; anything else goes under Deviations with the reason.
- Run every command under Verify. Record each run under Build log as `tested SHA → command → exit code, pass/fail`. In correction rounds you may pick checks with the `scoped-verify` skill; run the full Verify on the final HEAD before the final review. Red: fix it or report it, never mark built.
- After Verify is green and the completed batch is committed under the Commit policy, set `Status: built`. Do not push or merge unless the person says so.
- When `.flow/review.md` says CHANGES: fix each finding, rerun Verify, set `Status: built` again.
- If dispatched by Orca, follow its preamble and report through orchestration.
