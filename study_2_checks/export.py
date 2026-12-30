"""Writes the public data tables from the working files.
usage: export.py LAB_DIR OUT_DIR      needs LAB_DIR/bugs.json, checks*.json, out/*.jsonl, and when they exist hosted/*.jsonl and agent_tests.jsonl"""
import csv, json, glob, os, sys
from notes import NOTES, NOT_CLEAR
from labels import YES, READ, UNSURE
from labels_hosted import H_YES, H_UNSURE
L, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); B = json.load(open(f'{L}/bugs.json')); ID = {b['id'] for b in B}
# read one by one: which complaints on the first commit name the bug that was fixed later
NAMES = {('mypy', 'scrapy-1'), ('pyright', 'scrapy-1'), ('ruff', 'scrapy-1'), ('pyright', 'beets-1'), ('existing tests', 'scrapy-1')}
# failures that come from the container and not from the code
SETUP = ('Name or service not known', 'docker.errors.DockerException')


def table(name, rows):
    with open(f'{O}/{name}', 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    print(name, len(rows))


repo = lambda b: b['repo'].replace('_', '/', 1); one = lambda s, n=300: ' '.join(str(s).split())[:n]
table('bugs.csv', [dict(id=b['id'], project=repo(b), first_commit=f"https://github.com/{repo(b)}/commit/{b['intro']}", first_date=b['intro_date'], first_title=one(b['bad']['title']), fix_commit=f"https://github.com/{repo(b)}/commit/{b['fix']}", fix_date=b['fix_date'], fix_title=one(b['fix_subj']), days_alive=b['days'], what_went_wrong=NOTES[b['id']], clear_bug='no' if b['id'] in NOT_CLEAR else 'yes', kind='worked before' if b['status'] == 'regression' else 'came with new code', proving_tests=len(b['reveal']), proving_test=one(next(iter(b['reveal'])), 200), failure_on_first_commit=one(next(iter(b['reveal'].values())), 200)) for b in B])
R = [r for f in sorted(glob.glob(f'{L}/checks*.json')) for r in json.load(open(f))['results'] if r['id'] in ID]
assert len(R) == len({(r['id'], r['side']) for r in R}) == 2 * len(B), len(R)
table('static.csv', [dict(tool=t, id=r['id'], patch=r['side'], file=x[0], line=x[1], message=one(x[-1]), names_the_bug='yes' if r['side'] == 'bad' and (t, r['id']) in NAMES else 'no') for r in R for t in ('mypy', 'pyright', 'ruff') for x in r[t] or []])
T = []
for r in R:
    f = r['tests_new_fail'] or {}; real = {k: v for k, v in f.items() if not any(s in str(v) for s in SETUP)}
    T.append(dict(id=r['id'], patch=r['side'], tests_run=r['tests_run'], new_failures=len(real), failures_from_the_container=len(f) - len(real), alarm='yes' if real else 'no', caught='yes' if r['side'] == 'bad' and ('existing tests', r['id']) in NAMES else 'no', example=one(next(iter(real.items()), ''), 200)))
table('existing_tests.csv', T)
V = [r for f in sorted(glob.glob(f'{L}/out/*.jsonl') + glob.glob(f'{L}/hosted/*.jsonl')) for r in map(json.loads, open(f)) if r['id'] in ID]
with open(f'{O}/reviews.jsonl', 'w', encoding='utf-8', newline='\n') as f:
    for r in sorted(V, key=lambda r: (r['model'], r['id'], r['side'])): f.write(json.dumps(r, ensure_ascii=False) + '\n')
F = [r for r in V if r['side'] == 'bad' and r['verdict'] == 'request_changes']; unread = [(r['model'], r['id']) for r in F if not r['model'].startswith('claude') and r['id'] not in READ.get(r['model'], ())]; print('reviews not read yet', len(unread), unread[:5])
table('same_bug.csv', [dict(id=r['id'], model=r['model'], finding=n, same_bug='yes' if (r['model'], r['id'], n) in YES | H_YES else 'no', doubtful='yes' if (r['model'], r['id'], n) in UNSURE | H_UNSURE else 'no', file=x.get('file'), problem=one(x.get('problem'), 400)) for r in F for n, x in enumerate(r['bugs'])])
print('reviews', len(V), {m: sum(r['model'] == m for r in V) for m in sorted({r['model'] for r in V})})
if os.path.exists(f'{L}/agent_tests.jsonl'):
    A = [r for r in map(json.loads, open(f'{L}/agent_tests.jsonl')) if r['id'] in ID]
    table('agent_tests.csv', [dict(id=r['id'], patch=r['side'], model=r['model'], tests=r['tests'], alarm='yes' if r['alarm'] else 'no', caught='yes' if r['caught'] else 'no', failing_tests=len(r['alarm']), fixed_by_the_fix=len(r['caught']), rounds=r['rounds'], seconds=r['secs'], example=one(next(iter(r['alarm'].items()), ''), 200)) for r in A])
