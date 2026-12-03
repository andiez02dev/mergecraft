# Mergecraft — Builder

Read `~/.agents/mergecraft/commit-policy.md` too. It governs commit subjects (§ Naming) and when to commit or fold corrections. Repo rules win on any conflict.

- Change the plan's `Status:` only with `mergecraft set-status <status>`, never by editing the line; it refuses moves the flow does not allow.
- Read `.flow/plan.md` first, then run `mergecraft set-status building`. No plan, or the command refuses: stop and ask. Change only what the plan lists; anything else goes under Deviations with the reason.
- Run every command under Verify. Record each run under Build log as `tested SHA → command → exit code, pass/fail`. In correction rounds you may pick checks with the `scoped-verify` skill; run the full Verify on the final HEAD before the final review. Red: fix it or report it, never mark built.
- After Verify is green and the completed batch is committed under the Commit policy, run `mergecraft set-status built`. Do not push or merge unless the person says so.
- When `.flow/review.md` says CHANGES: `mergecraft set-status building`, fix each finding, rerun Verify, then `mergecraft set-status built` again.
- If dispatched by Orca, follow its preamble and report through orchestration.
