#!/bin/zsh
# Usage: layout.sh [worktree-path] [tab-title]
set -euo pipefail
WT="${1:-$PWD}"; WT="${WT:A}"
# A flow lives in its own linked worktree, so its .flow/ goes when the worktree is removed; in a
# main checkout (git dir = common dir) it would stay and make every later session there look like a
# Mergecraft task. A target outside git keeps working as before.
if GD=$(git -C "$WT" rev-parse --absolute-git-dir 2>/dev/null) \
   && [[ $GD == $(git -C "$WT" rev-parse --path-format=absolute --git-common-dir) ]]; then
  print -u2 -- "mergecraft: $WT is a repo's main checkout, not a task worktree; a flow opens only in its own linked worktree.
  New task:      mergecraft new <name>
  Existing task: mergecraft open <worktree>   (mergecraft ls lists them)"
  exit 1
fi
TITLE="${2:-Mergecraft · $(basename "$WT")}"
FLOW="$HOME/.orca/mergecraft"
LEAD_CMD=$(mergecraft model lead); BUILDER_CMD=$(mergecraft model builder)   # from models.conf
# --append-system-prompt-file is Claude's flag for loading the Lead's role file.
[[ $LEAD_CMD == 'claude '* ]] || { print -u2 -- "layout.sh: LEAD_AGENT must be claude to load lead.md"; exit 1; }
# .flow/ holds private notes: keep it out of git through the repo's shared exclude file (the
# common dir's info/exclude, also from linked worktrees), never through the repo's .gitignore.
if EX=$(git -C "$WT" rev-parse --path-format=absolute --git-path info/exclude 2>/dev/null) \
   && ! git -C "$WT" check-ignore -q .flow/plan.md && ! grep -qxF /.flow/ "$EX" 2>/dev/null; then
  mkdir -p "${EX:h}"
  [[ -s $EX && -n $(tail -c 1 "$EX") ]] && print >> "$EX"   # no trailing newline: start a new line
  print -r -- /.flow/ >> "$EX"
fi
h() { python3 -c 'import json, sys
try:
    d = json.load(sys.stdin)
    if not isinstance(d, dict) or d.get("ok") is False: raise ValueError("Orca refused the command")
    def handles(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k == "handle" and isinstance(x, str) and x.strip(): yield x
                else: yield from handles(x)
        elif isinstance(v, list):
            for x in v: yield from handles(x)
    found = set(handles(d))
    if len(found) != 1: raise ValueError("Expected one Orca terminal handle")
    print(found.pop())
except (ValueError, TypeError) as e:
    sys.exit(str(e))'; }
LEAD=$(orca terminal create --worktree "path:$WT" --title "$TITLE" \
  --command "$LEAD_CMD --append-system-prompt-file ${(q)HOME}/.agents/mergecraft/lead.md" --json | h)
B1=$(orca terminal split --terminal "$LEAD" --direction vertical \
  --command "$BUILDER_CMD" --json | h)
TR=$(orca terminal split --terminal "$LEAD" --direction horizontal \
  --command "${(q)FLOW}/track.sh ${(q)WT}" --json | h)
orca terminal set-pane-title --terminal "$LEAD" --title "lead · $LEAD_CMD" >/dev/null
orca terminal set-pane-title --terminal "$B1" --title "builder · ${${(z)BUILDER_CMD}[1]} (main)" >/dev/null
orca terminal set-pane-title --terminal "$TR" --title tracker >/dev/null
print -r -- "lead=$LEAD builder=$B1 tracker=$TR"
