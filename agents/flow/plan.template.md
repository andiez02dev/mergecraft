# <TICKET> — <title>

Status: planned
Base branch: main
Base SHA: <commit the branch was cut from>
Dispatch: <builder dispatch id>
Round: 0
Last reviewed SHA: none
Review path: <Lead for eligible low-risk changes, otherwise independent Reviewer; reason>
Commit strategy: <new logical changes; corrections amend/fixup into existing commits when verified unpublished/unshared>
Rewrite safety: <remote/sharing evidence, target commits, preserved previous-review refs; or reason to preserve history>

## Goal
<one or two sentences: what changes for the user>

## Context
<what the code does today, the files involved, the pitfalls/docs that apply>

## Changes
- [ ] `path/to/file` — <what changes>

## Acceptance
- [ ] <observable result>

## Verify
```
<exact full-check commands, e.g. make check>
```
Builder runs full Verify on the final HEAD. Reviewer validates and reuses that evidence, then runs risk-focused checks per `scoped-verify`; full coverage does not require a second full run unless repo/user rules explicitly require it or evidence is insufficient.

## Scoped checks
| Changed paths | Run |
|---|---|
| <e.g. `web/**`> | <lint/typecheck/tests limited to the change> |
| <e.g. migrations, deps, config> | full Verify |

## Questions
<blocking open questions; empty = none>

## Deviations
<builder: anything done outside Changes, and why>

## Build log
<builder: SHA → command → exit code, pass/fail>
