"""A small project with one bug that the types see, one that nothing sees, and a clean fix for each."""
import json, os, pathlib, subprocess, sys
TOOL = pathlib.Path(__file__).with_name('your_pipeline.py')


def commit(d, day, msg, **files):
    for n, t in files.items(): (d / (n + '.py')).write_text(t)
    e = {**os.environ, **{f'GIT_{w}_{k}': v for w in ('AUTHOR', 'COMMITTER') for k, v in (('NAME', 'a'), ('EMAIL', 'a@example.com'), ('DATE', f'2026-11-{day:02d}T10:00:00Z'))}}
    subprocess.run(['git', 'add', '-A'], cwd=d, check=True, capture_output=True); subprocess.run(['git', 'commit', '-qm', msg], cwd=d, check=True, env=e, capture_output=True)


def test_find_and_run(tmp_path):
    d = tmp_path / 'p'; d.mkdir(); subprocess.run(['git', 'init', '-q'], cwd=d, check=True)
    commit(d, 1, 'start', a='X = 1\n', test_a='from a import X\nassert X\n')
    commit(d, 3, 'add half', a='X = 1\ndef half(n):\n    return n // 2 + undefined\n')
    commit(d, 5, 'add double', a='X = 1\ndef half(n):\n    return n // 2 + undefined\ndef double(n):\n    return n * 3\n')
    commit(d, 9, 'Fix crash in half', a='X = 1\ndef half(n):\n    return n / 2\ndef double(n):\n    return n * 3\n', test_a='from a import half\nassert half(1) == .5\n')
    commit(d, 12, 'Fix wrong result of double', a='X = 1\ndef half(n):\n    return n / 2\ndef double(n):\n    return n * 2\n', test_a='from a import half, double\nassert double(2) == 4\n')
    go = lambda *a: subprocess.run([sys.executable, str(TOOL), *a], cwd=tmp_path, capture_output=True, text=True)
    r = go('find', '--repo', str(d), '--since', '2026-01-01'); assert '2 candidates' in r.stdout, r.stdout + r.stderr
    B = json.load(open(tmp_path / 'bugs.json')); assert [(b['bug_title'], b['fix_title']) for b in B] == [('add double', 'Fix wrong result of double'), ('add half', 'Fix crash in half')]
    py = f'"{sys.executable}"'; (tmp_path / 'checks.json').write_text(json.dumps({'names': f'{py} -c "import sys; sys.exit(\'undefined\' in open(\'a.py\').read())"', 'tests': f'{py} test_a.py'}))
    o = go('run', '--repo', str(d)); assert '1 of 2 bugs get past every check (50%)' in o.stdout, o.stdout + o.stderr
    row = next(l for l in o.stdout.splitlines() if l.startswith('names ')); assert row.split()[1:] == ['1', '1', '0']
    assert len(subprocess.run(['git', 'worktree', 'list'], cwd=d, capture_output=True, text=True).stdout.splitlines()) == 1
