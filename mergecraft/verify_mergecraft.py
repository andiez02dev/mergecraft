#!/usr/bin/env python3
"""Check the script → Orca boundary without opening UI or calling a model."""
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
STUB = '''#!/usr/bin/env python3
import json, os, pathlib, sys
log = pathlib.Path(os.environ['MERGECRAFT_CALL_LOG'])
prior = log.read_text().splitlines() if log.exists() else []
with log.open('a') as f: f.write(json.dumps(sys.argv[1:]) + chr(10))
mode = os.environ.get('MERGECRAFT_MODE') if len(prior) + 1 == int(os.environ.get('MERGECRAFT_FAIL_AT', '1')) else ''
if mode == 'exit': sys.exit(7)
if mode == 'bad-json': print('not JSON')
elif mode == 'no-handle': print(json.dumps({'ok': True, 'result': {}}))
elif mode == 'refused': print(json.dumps({'ok': False, 'result': {'handle': 'term_false'}}))
else: print(json.dumps({'ok': True, 'result': {'handle': 'term_' + str(len(prior) + 1)}}))
'''

with tempfile.TemporaryDirectory(prefix='mergecraft-check-') as tmp:
    sandbox = Path(tmp).resolve()
    fake = sandbox / 'orca'
    fake.write_text(STUB)
    fake.chmod(0o755)
    home = sandbox / "home ' $quote `tick`"
    flow = home / '.orca/mergecraft'
    flow.mkdir(parents=True)
    log = sandbox / 'calls.jsonl'
    command_log = sandbox / 'commands.jsonl'
    recorder = '''#!/usr/bin/env python3
import json, os, sys
with open(os.environ['MERGECRAFT_COMMAND_LOG'], 'a') as f: f.write(json.dumps(sys.argv[1:]) + chr(10))
'''
    for target in [sandbox / 'claude', flow / 'track.sh', sandbox / 'codex']:
        target.write_text(recorder)
        target.chmod(0o755)
    env = dict(os.environ, HOME=str(home), PATH=str(sandbox) + os.pathsep + os.environ['PATH'],
               MERGECRAFT_CALL_LOG=str(log), MERGECRAFT_COMMAND_LOG=str(command_log))

    def run(script, args=(), cwd=None, mode='', fail_at=1):
        log.unlink(missing_ok=True)
        command_log.unlink(missing_ok=True)
        result = subprocess.run(['zsh', str(ROOT / script), *args], cwd=cwd or ROOT,
                                env=dict(env, MERGECRAFT_MODE=mode, MERGECRAFT_FAIL_AT=str(fail_at)),
                                capture_output=True, text=True)
        calls = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return result, calls

    def value(call, flag):
        return call[call.index(flag) + 1]

    def execute_commands(calls):
        for call in calls:
            assert '--focus' not in call, call
            if '--command' in call:
                subprocess.run(['zsh', '-c', value(call, '--command')], cwd=worktree,
                               env=env, check=True, capture_output=True, text=True)
        return [json.loads(line) for line in command_log.read_text().splitlines()]

    worktree = sandbox / "project ' $UNSET `touch INJECTED`"
    worktree.mkdir()
    for args, cwd, title in [([str(worktree)], None, 'Mergecraft · ' + worktree.name),
                              ([], worktree, 'Mergecraft · ' + worktree.name),
                              ([str(worktree), 'My custom title'], None, 'My custom title')]:
        result, calls = run('layout.sh', args, cwd)
        assert result.returncode == 0, result.stderr
        assert value(calls[0], '--title') == title
        assert value(calls[0], '--worktree') == 'path:' + str(worktree)
        splits = [c for c in calls if c[:2] == ['terminal', 'split']]
        assert len(splits) == 2, splits
        assert value(splits[0], '--terminal') == 'term_1'
        assert value(splits[0], '--direction') == 'vertical'
        assert value(splits[0], '--command') == 'codex'
        assert value(splits[1], '--terminal') == 'term_1'
        assert value(splits[1], '--direction') == 'horizontal'
        commands = execute_commands(calls)
        assert commands[0] == ['--model', 'claude-opus-5-5', '--effort', 'high',
                               '--append-system-prompt-file', str(flow / 'coordinator.md')], commands
        assert commands[1:] == [[], [str(worktree)]], commands
        assert 'builder=term_2' in result.stdout, result.stdout
        assert not (worktree / 'INJECTED').exists()
    print('PASS: Lead left, Codex right, tracker below Lead; default/custom/cwd, model, guide, safe arguments')

    result, calls = run('manual-layout.sh', [str(worktree)])
    assert result.returncode == 0, result.stderr
    assert value(calls[0], '--title') == 'Mergecraft · ' + worktree.name
    assert sum(c[:2] == ['terminal', 'split'] for c in calls) == 3
    commands = execute_commands(calls)
    assert commands == [[], [], [], [str(worktree)]], commands
    assert sum(value(c, '--command') == 'codex' for c in calls if '--command' in c) == 2
    print('PASS: manual fallback keeps four panes and two codex builders')

    (worktree / '.flow/nested').mkdir(parents=True)
    numeric = worktree / '.flow/review-request-r1.md'
    numeric.write_text('Review this commit.')
    nested = worktree / ".flow/nested/request ' $UNSET `touch INJECTED`.md"
    nested.write_text('Review this commit.')
    for request, expected in [('1', numeric), (str(nested.relative_to(worktree)), nested), (str(nested), nested)]:
        result, calls = run('review.sh', [str(worktree), request])
        assert result.returncode == 0, result.stderr
        assert len(calls) == 1 and calls[0][:2] == ['terminal', 'create'], calls
        commands = execute_commands(calls)
        assert len(commands) == 1 and len(commands[0]) == 1, commands
        assert commands[0][0].startswith('Role: Reviewer.') and str(expected) in commands[0][0], commands
        assert not (worktree / 'INJECTED').exists()
    print('PASS: explicit numeric/nested/absolute review request, fresh Claude, safe quoting')

    for args in [[str(worktree)], [str(worktree), '99'], [str(worktree), '.flow/no.md']]:
        result, calls = run('review.sh', args)
        assert result.returncode != 0 and not calls, (args, result, calls)
    print('PASS: reviewer refuses missing arguments or request before launching')

    for script, args, stages in [('layout.sh', [str(worktree)], [1, 2, 3, 4, 5, 6]),
                                  ('manual-layout.sh', [str(worktree)], [1, 2, 3, 4, 5]),
                                  ('review.sh', [str(worktree), '1'], [1])]:
        for stage in stages:
            modes = ['exit', 'bad-json', 'no-handle', 'refused'] if stage < (4 if script == 'layout.sh' else 5) else ['exit']
            for mode in modes:
                result, calls = run(script, args, mode=mode, fail_at=stage)
                assert result.returncode != 0, (script, stage, mode, result)
                assert len(calls) == stage, (script, stage, mode, calls)
                assert not result.stdout.strip(), (script, stage, mode, result.stdout)
    print('PASS: Orca refusal/nonzero/malformed/missing handle stops without success or further commands')

    # bin/mergecraft: worktree name lookup and `new` wiring, against a stubbed Orca.
    repo = sandbox / 'repo'
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    wt_path = sandbox / 'wt-FNX-1'
    wt_path.mkdir()
    listing = {'ok': True, 'result': {'worktrees': [
        {'repoId': 'r1', 'displayName': 'main', 'path': str(repo)},
        {'repoId': 'r1', 'displayName': 'FNX-1', 'path': str(wt_path)},
        {'repoId': 'r2', 'displayName': 'dup', 'path': '/x/a/dup'},
        {'repoId': 'r3', 'displayName': 'dup', 'path': '/x/b/dup'}]}}
    fake.write_text('''#!/usr/bin/env python3
import json, os, sys
with open(os.environ['MERGECRAFT_CALL_LOG'], 'a') as f: f.write(json.dumps(sys.argv[1:]) + chr(10))
if sys.argv[1:3] == ['worktree', 'list']: print(os.environ['MERGECRAFT_LISTING'])
elif sys.argv[1:3] == ['worktree', 'create']: print(json.dumps({'ok': True, 'result': {'worktree': {'path': os.environ['MERGECRAFT_NEW_PATH']}}}))
else: sys.exit(9)
''')
    for name in ['layout.sh', 'manual-layout.sh']:
        (flow / name).write_text(recorder)
        (flow / name).chmod(0o755)
    fenv = dict(env, MERGECRAFT_LISTING=json.dumps(listing), MERGECRAFT_NEW_PATH=str(wt_path))

    def mergecraft_cmd(args, cwd):
        log.unlink(missing_ok=True)
        command_log.unlink(missing_ok=True)
        r = subprocess.run(['zsh', str(ROOT.parent / 'bin/mergecraft'), *args], cwd=cwd, env=fenv,
                           capture_output=True, text=True)
        calls = [json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
        ran = [json.loads(l) for l in command_log.read_text().splitlines()] if command_log.exists() else []
        return r, calls, ran

    r, calls, ran = mergecraft_cmd(['open', 'FNX-1'], sandbox)
    assert r.returncode == 0 and ran == [[str(wt_path)]], (r.stderr, ran)
    r, calls, ran = mergecraft_cmd(['open', 'dup'], sandbox)
    assert r.returncode != 0 and not ran and 'several' in r.stderr, (r.stderr, ran)
    r, calls, ran = mergecraft_cmd(['open', 'missing'], sandbox)
    assert r.returncode != 0 and not ran, (r.stderr, ran)
    r, calls, ran = mergecraft_cmd(['new', 'FNX-2', '-b', 'develop'], repo)
    assert r.returncode == 0 and ran == [[str(wt_path)]], (r.stderr, ran)
    c = calls[0]
    assert c[:2] == ['worktree', 'create'] and value(c, '--repo') == 'path:' + str(repo.resolve()), c
    assert value(c, '--name') == 'FNX-2' and value(c, '--base-branch') == 'develop' and '--no-parent' in c, c
    r, calls, ran = mergecraft_cmd(['new', 'FNX-3', '-r', 'other-repo'], sandbox)
    assert r.returncode == 0 and value(calls[0], '--repo') == 'name:other-repo', (r.stderr, calls)
    r, calls, ran = mergecraft_cmd(['new', 'FNX-4'], sandbox)
    assert r.returncode != 0 and not calls and not ran, (r.stderr, calls)
    print('PASS: mergecraft open/new resolve worktree names and repos, refuse ambiguous or missing targets')

    # set-status: header line only, transitions from the table, refusals leave the plan untouched.
    plan = wt_path / '.flow/plan.md'
    plan.parent.mkdir()
    header = '# FNX-1 — t\n\nStatus: {}\nRound: 1\n\n## Build log\n'
    log_lines = 'Status: built\nabc123 → make check → 0, pass\nStatus: planned\n'
    plan.write_text(header.format('built') + log_lines)
    r, calls, _ = mergecraft_cmd(['set-status', 'review-pass', str(wt_path)], sandbox)
    assert r.returncode == 0 and not calls, r.stderr
    assert plan.read_text() == header.format('review-pass') + log_lines, plan.read_text()
    for start, bad in [('planned', 'review-pass'), ('planned', 'built'), ('building', 'review-pass'),
                       ('review-pass', 'built'), ('built', 'nonsense')]:
        before = header.format(start) + log_lines
        plan.write_text(before)
        r, _, _ = mergecraft_cmd(['set-status', bad, str(wt_path)], sandbox)
        assert r.returncode != 0 and plan.read_text() == before, (start, bad, r.stderr)
    for start, good in [('planned', 'building'), ('changes', 'building'), ('building', 'built'),
                        ('built', 'changes'), ('built', 'building'),
                        ('review-pass', 'building')]:
        plan.write_text(header.format(start) + log_lines)
        r, _, _ = mergecraft_cmd(['set-status', good, str(wt_path)], sandbox)
        assert r.returncode == 0 and plan.read_text() == header.format(good) + log_lines, (start, good, r.stderr)
    plan.write_text('# no header status\n\n## Build log\nStatus: built\n')
    r, _, _ = mergecraft_cmd(['set-status', 'review-pass', str(wt_path)], sandbox)
    assert r.returncode != 0 and plan.read_text().endswith('Status: built\n'), r.stderr
    print('PASS: set-status edits only the header Status line and refuses transitions outside its table')

# Rule files: AGENTS.md only points to role files, every referenced file exists, each moved rule has one source.
REPO = ROOT.parent
agents = (REPO / 'agents/AGENTS.md').read_text()
for section in ['# Verification', '# Skills', '# Mergecraft']:
    assert section in agents, section
assert not re.search(r'^## (Lead|Builder|Reviewer|Commit policy)', agents, re.M), 'role rules back in AGENTS.md'
for ref in ['~/.orca/mergecraft/coordinator.md', '~/.agents/mergecraft/builder.md', '~/.agents/mergecraft/reviewer.md']:
    assert ref in agents, ref
docs = [REPO / 'README.md', *sorted((REPO / 'agents').rglob('*.md')), *sorted(ROOT.glob('*.md'))]
texts = {d.relative_to(REPO).as_posix(): d.read_text() for d in docs}
installed = {'~/.agents/mergecraft/': REPO / 'agents/mergecraft', '~/.orca/mergecraft/': ROOT}
for name, text in texts.items():
    for prefix, name_ref in re.findall(r'(~/\.agents/mergecraft/|~/\.orca/mergecraft/)([\w.-]+)', text):
        assert (installed[prefix] / name_ref).exists(), (name, prefix + name_ref)
template_lines = [l for l in texts['mergecraft/review-request.template.md'].splitlines() if l and not l.startswith('#')]
assert template_lines[0].startswith('Read `~/.agents/mergecraft/reviewer.md` before anything else.'), template_lines[0]
assert 'Its first line is "Read `~/.agents/mergecraft/builder.md` before anything else."' in texts['mergecraft/coordinator.md']
for phrase in ['duplicate full', 'unpublished', 'two-endpoint', 'merge-base']:
    found = [n for n, t in texts.items() if phrase in t.lower()]
    assert len(found) == 1, (phrase, found)
for field in ['Diff base:', 'Reviewed SHA:', 'Blocking findings:', 'Reused Builder evidence:', 'Run by reviewer:']:
    found = [n for n, t in texts.items() if field in t]
    assert found == ['agents/mergecraft/review.template.md'], ('review format outside its template', field, found)
assert '~/.agents/mergecraft/repo-profile.template.md' in texts['mergecraft/coordinator.md']
for heading in ['## Environment', '## Verify', '## Scoped checks', '## Pitfalls']:
    assert heading in texts['agents/mergecraft/repo-profile.template.md'], heading
for role in ['agents/mergecraft/reviewer.md', 'mergecraft/coordinator.md']:
    assert '~/.agents/mergecraft/review.template.md' in texts[role], role
for role in ['agents/mergecraft/builder.md', 'agents/mergecraft/reviewer.md', 'mergecraft/coordinator.md']:
    assert 'mergecraft set-status' in texts[role], role
hand_set = [n for n, t in texts.items() if re.search(r'Status: (building|built|review-pass|changes)', t)]
assert not hand_set, ('status set by hand instead of mergecraft set-status', hand_set)
print('PASS: AGENTS.md points to role files, hand-offs start with them, each moved rule lives in one file')
