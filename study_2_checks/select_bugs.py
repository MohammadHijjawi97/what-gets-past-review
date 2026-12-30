"""Pick the bugs for the experiment and export what the checks will see.
usage: select_bugs.py RES_DIR SRC_DIR OUT.json [N] [PER_PROJECT]
Kept: "regression" (the test passed before the commit) and "born with it" (the bug came with new code). One bug per fix, one per introducing commit.
The bug must have lived in the project for at least two days, so that fixes made while the same change was still being written do not count.
Order inside a project: newest introducing commit first, at most PER_PROJECT each. Projects take turns until N bugs are chosen."""
import sys, json, glob, subprocess, collections, re
from datetime import datetime
RES, SRC, OUT = sys.argv[1:4]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 60; PER = int(sys.argv[5]) if len(sys.argv) > 5 else 3
git = lambda d, *a: subprocess.run(['git', '-C', d, *a], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
by = collections.defaultdict(list)
for f in sorted(glob.glob(f'{RES}/*.json')):
    for r in json.load(open(f)):
        days = (datetime.fromisoformat(r['fix_date']) - datetime.fromisoformat(r['intro_date'])).days if 'fix_date' in r else 0
        if r['status'] in ('regression', 'born with it') and days >= 2: by[r['repo']].append(dict(r, days=days))


def patch(d, c, cap=26000):
    """The commit as a reviewer would see it: title and Python diff with context, tests last."""
    names = [p for p in git(d, 'show', '--name-only', '--format=', c).split('\n') if p.endswith('.py')]
    test = lambda p: bool(re.search(r'(^|/)(tests?|testing)/|(^|/)test_', p))
    s = git(d, 'show', '-U12', '--format=', c, '--', *[p for p in names if not test(p)]); t = git(d, 'show', '-U4', '--format=', c, '--', *[p for p in names if test(p)]) if any(map(test, names)) else ''
    full = len(s) <= cap
    return dict(title=git(d, 'show', '-s', '--format=%s', c).strip(), code=s, tests=t[:max(0, cap - len(s))], fits=full)


out = []; used = set(); q = {k: sorted(v, key=lambda r: r['intro_date'], reverse=True) for k, v in by.items()}; took = collections.Counter()
while len(out) < N and any(q.values()):
    for k in sorted(q):
        while q[k] and took[k] < PER:
            r = q[k].pop(0)
            if r['fix'] in used or r['intro'] in used: continue
            d = f'{SRC}/{k}'; bad, good = patch(d, r['intro']), patch(d, r['fix'])
            if not bad['fits'] or not good['fits'] or not bad['code'] or not good['code']: continue
            used |= {r['fix'], r['intro']}; took[k] += 1
            out.append(dict(id=f"{k.split('_', 1)[1]}-{took[k]}", repo=k, status=r['status'], intro=r['intro'], intro_date=r['intro_date'][:10], fix=r['fix'], fix_date=r['fix_date'][:10], days=r['days'], fix_subj=r['fix_subj'], fix_body=git(d, 'show', '-s', '--format=%b', r['fix'])[:1500],
                            tests=r['tests'], reveal=r['reveal'], fix_src=r['fix_src'], intro_src=r['intro_src'], intro_size=r['intro_size'], bad=bad, good=good)); break
        else: q[k] = []
        if len(out) >= N: break
json.dump(out, open(OUT, 'w'), indent=1)
print(len(out), 'bugs,', len({x['repo'] for x in out}), 'projects', collections.Counter(x['status'] for x in out)); print('introduced', min(x['intro_date'] for x in out), 'to', max(x['intro_date'] for x in out), '| fixed', min(x['fix_date'] for x in out), 'to', max(x['fix_date'] for x in out))
