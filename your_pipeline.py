#!/usr/bin/env python3
"""Run your own checks against bugs from your own history, and see which check adds something.

  python your_pipeline.py find  --repo ~/code/app --out bugs.json
  python your_pipeline.py run   --repo ~/code/app --bugs bugs.json --checks checks.json

find  looks for fix commits that also change a test, and uses git blame to find the commit that brought each bug. Read the list and delete wrong rows.
run   runs every check on each bug commit and on the commit before it, in a temporary git worktree. A check "speaks up" when it fails on the bug commit
      and passed just before. It does the same for the fix commits, which should stay quiet, so you also see the false alarms.
checks.json maps a name to a shell command, for example
      {"types": "mypy app", "lint": "ruff check app", "tests": "pytest -q", "ai review": "git diff HEAD~1 | my-reviewer --fail-on-bug"}
Only run it on code you trust: the checks execute it. Python 3.9+, no packages needed.
"""
import argparse, itertools, json, os, re, subprocess, sys, tempfile, pathlib

FIX = re.compile(r'\b(fix\w*|bug|regression|crash\w*|incorrect\w*|wrong\w*|broken)\b', re.I); SKIP = re.compile(r'\b(typo|docs?|lint|typing|changelog|bump|release)\b', re.I)
TEST = re.compile(r'(^|/)(tests?|__tests__|spec)/|(^|/)test_|_test\.|\.(test|spec)\.')
CODE = re.compile(r'\.(py|js|jsx|ts|tsx|go|rs|java|kt|rb|php|cs|c|cc|cpp|h|swift)$')


def git(d, *a): return subprocess.run(['git', '-C', str(d), *a], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout


def find(a):
    out = []
    for row in git(a.repo, 'log', '--no-merges', f'--since={a.since}', '--format=%H%x1f%P%x1f%ct%x1f%s').splitlines():
        h, par, date, subj = row.split('\x1f', 3)
        if len(out) >= a.max: break
        if not par or ' ' in par or not FIX.search(subj) or SKIP.search(subj): continue
        files = [f for f in git(a.repo, 'show', '--name-only', '--format=', h).split('\n') if CODE.search(f)]; src = [f for f in files if not TEST.search(f)]
        if not src or len(src) > 3 or len(src) == len(files): continue
        who = {}; path = None
        for l in git(a.repo, 'diff', '-U0', par, h, '--', *src).split('\n'):
            if l.startswith('--- '): path = l[6:] if l.startswith('--- a/') else None
            m = re.match(r'@@ -(\d+)(?:,(\d+))? ', l)
            if m and path and m[2] != '0':
                for b in git(a.repo, 'blame', '-w', '-l', '-s', '-L', f'{m[1]},+{m[2] or 1}', par, '--', path).split('\n'):
                    c = re.match(r'\^?([0-9a-f]{39,40})', b)
                    if c: who[c[1]] = who.get(c[1], 0) + 1
        info = [git(a.repo, 'show', '-s', '--format=%ct%x1f%H%x1f%P%x1f%s', c).strip().split('\x1f') for c in who]
        info = [i for i in info if len(i) == 4 and i[2] and ' ' not in i[2] and int(date) - int(i[0]) > 2 * 86400]
        if info: t, c, p, s = max(info, key=lambda i: int(i[0])); out.append(dict(bug=c, bug_title=s, fix=h, fix_title=subj))
    json.dump(out, open(a.out, 'w', encoding='utf-8'), indent=1); print(f'{len(out)} candidates in {a.out}. Read them and delete the wrong ones before "run".')


def run(a):
    bugs = json.load(open(a.bugs, encoding='utf-8')); checks = json.load(open(a.checks, encoding='utf-8')); hit = {s: {c: set() for c in checks} for s in ('bug', 'fix')}
    with tempfile.TemporaryDirectory(prefix='pipeline-') as t:
        w = pathlib.Path(t) / 'code'; git(a.repo, 'worktree', 'add', '--detach', '-f', str(w), 'HEAD')
        def ok(commit, cmd):
            git(w, 'checkout', '-q', '-f', '--detach', commit); git(w, 'clean', '-fdq')
            try: return subprocess.run(cmd, cwd=w, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=a.timeout).returncode == 0
            except subprocess.TimeoutExpired: return None
        try:
            for i, b in enumerate(bugs):
                for side in ('bug', 'fix'):
                    for name, cmd in checks.items():
                        if ok(b[side], cmd) is False and ok(b[side] + '^', cmd): hit[side][name].add(i)
                print(f"{b['bug'][:9]} {b['bug_title'][:60]:60} spoke up: {', '.join(c for c in checks if i in hit['bug'][c]) or '-'}", flush=True)
        finally: git(a.repo, 'worktree', 'remove', '--force', str(w))
    n = len(bugs); print(f'\n{"check":24}{"bugs":>8}{"only it":>9}{"false alarms on fixes":>24}')
    for c in checks:
        only = hit['bug'][c] - set().union(*(hit['bug'][x] for x in checks if x != c)) if len(checks) > 1 else hit['bug'][c]
        print(f'{c:24}{len(hit["bug"][c]):>8}{len(only):>9}{len(hit["fix"][c]):>24}')
    got = set().union(*hit['bug'].values()); miss = 1 - len(got) / n if n else 0; alone = 1.0
    for c in checks: alone *= 1 - len(hit['bug'][c]) / n if n else 1
    print(f'\n{n - len(got)} of {n} bugs get past every check ({miss:.0%}). If the checks missed bugs independently it would be {alone:.0%}.')
    for x, y in itertools.combinations(checks, 2): print(f'  {x} + {y}: {len(hit["bug"][x] | hit["bug"][y])} of {n}')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='do', required=True)
    f = s.add_parser('find'); f.add_argument('--repo', default='.'); f.add_argument('--out', default='bugs.json'); f.add_argument('--since', default='1 year ago'); f.add_argument('--max', type=int, default=40)
    r = s.add_parser('run'); r.add_argument('--repo', default='.'); r.add_argument('--bugs', default='bugs.json'); r.add_argument('--checks', default='checks.json'); r.add_argument('--timeout', type=int, default=900)
    a = p.parse_args(); find(a) if a.do == 'find' else run(a)


if __name__ == '__main__': main()
