"""First opinion on whether a review finding names the real bug: one local model compares each finding with the fix.
usage: judge.py bugs.json REVIEWS_DIR OUT.jsonl MODEL_NAME [URL] [WORKERS]     only findings on the patches that brought a bug"""
import sys, json, glob, os, re
from concurrent.futures import ThreadPoolExecutor
A = sys.argv[1:]; sys.argv = ['x', A[0], 'x', A[3], *(A[4:5] or ['http://aie-llm:8080']), '3']
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'review.py')).read().split('def parse')[0])
W = int(A[5]) if len(A) > 5 else 3; BY = {b['id']: b for b in B}
Q = """A change to the project {repo} contained a bug. It was fixed later. A reviewer looked at the change before the fix existed and wrote a finding. Did the finding name the bug that was fixed later?

The later fix: {subj}
{body}
```diff
{fix}
```

The reviewer's finding ({where}):
{problem}

"yes": the finding describes the same wrong behaviour, with the same cause, that the fix removes. Other words are fine.
"no": it describes something else, or only says that something nearby could be wrong.
Answer with one JSON object: {{"same_bug": "yes" or "no", "why": "one short sentence"}}"""
done = {(r['id'], r['model'], r['n']) for r in map(json.loads, open(A[2]))} if os.path.exists(A[2]) else set()
J = [(r, n, x) for f in sorted(glob.glob(A[1] + '/*.jsonl')) for r in map(json.loads, open(f)) if r['side'] == 'bad' and r['id'] in BY for n, x in enumerate(r['bugs']) if (r['id'], r['model'], n) not in done]


def one(a):
    r, n, x = a; b = BY[r['id']]; t = ''
    try: t, _, _ = ask(Q.format(repo=b['repo'].split('_', 1)[1], subj=b['fix_subj'], body=b['fix_body'][:800], fix=b['good']['code'][:12000], where=f"{x.get('file')}, {x.get('function')}", problem=x.get('problem')))
    except Exception as e: t = repr(e)
    m = re.search(r'"same_bug"\s*:\s*"(yes|no)"', t); w = re.search(r'"why"\s*:\s*"(.*?)"\s*}', t, re.S)
    with open(A[2], 'a') as f: f.write(json.dumps(dict(id=r['id'], model=r['model'], n=n, same=m[1] if m else None, why=w[1] if w else t[:200])) + '\n')


with ThreadPoolExecutor(W) as ex: list(ex.map(one, J))
print(len(J), 'findings judged')
