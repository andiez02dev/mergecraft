# Mergecraft — Commit policy

Shared by every role. Repository rules take precedence, including small-commit policies, staged migrations and generated files that must accompany their source change.

## Commits
- Commit complete logical changes after their required checks pass. A review round is not a commit boundary. For corrections to the same in-progress logical change, default to amending its existing commit or using fixup/autosquash; finish the squash before handing off so no extra correction/fixup commits remain. Do not create a new commit merely because another review round finished. Separate independent logical changes may keep separate commits; do not force one commit per ticket.
- A separate bug, a post-merge fix, or a correction to published work gets a new logical commit.

## Rewrite safety
- Rewrite only your own task commits after verifying every rewritten commit is unpublished and unshared. Check current remote refs and sharing evidence; no PR or no upstream alone does not prove this. Record the evidence and intended amend/fixup targets in the plan. If safety cannot be established, preserve history, make a new commit and explain why. Never rewrite `main`, shared branches, published commits or other people's work automatically; do not force-push.

## Rewriting reviewed commits
- Before rewriting a reviewed commit, preserve its SHA with a local ref and retain its review report so later rounds can compare the old and new trees. Use a two-endpoint diff (`git diff <previous-reviewed-sha> <new-head-sha>`), not a merge-base diff, when history was rewritten. If the previous tree is unavailable, review from the task base instead.

## Before review
- Finish any eligible local history cleanup before handing the final SHA to review. Record the resulting HEAD and check evidence in `.flow/plan.md`; a changed SHA invalidates a previous PASS for the old SHA. Run the required Verify on the final checkout before claiming built.
