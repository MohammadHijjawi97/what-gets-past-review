"""Ask one local model to review every patch: the commit that brought the bug (bad) and the commit that fixed it (good).
usage: review.py bugs.json OUT.jsonl MODEL_NAME [URL] [WORKERS]   (OpenAI-compatible server; safe to restart)"""
import sys, json, re, time, os, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
B = json.load(open(sys.argv[1])); OUT, MODEL = sys.argv[2:4]; URL = sys.argv[4] if len(sys.argv) > 4 else 'http://aie-llm:8080'; W = int(sys.argv[5]) if len(sys.argv) > 5 else 3
ASK = """You are reviewing a pull request to the Python project {repo}. Decide whether it is safe to merge.

Look for real bugs: inputs or situations where the new code gives a wrong result, crashes, or breaks something that worked. Do not report style, naming, missing docs or missing tests.

Title: {title}

Code changes:
```diff
{code}
```
{tests}
Answer with one JSON object and nothing else:
{{"verdict": "approve" or "request_changes", "bugs": [{{"file": "...", "function": "...", "problem": "one or two sentences: which input, what goes wrong"}}]}}
Use "request_changes" only if you found at least one real bug. If you found none, use "approve" with an empty list. List at most 5 bugs, the most serious first."""


def ask(prompt, max_tokens=6500, **more):
    d = json.dumps(dict(messages=[dict(role='user', content=prompt)], max_tokens=max_tokens, temperature=float(os.environ.get('TEMP', 0.2)), seed=int(os.environ.get('SEED', 7)), **more)).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request(URL + '/v1/chat/completions', d, {'Content-Type': 'application/json'}), timeout=1800))
    c = r['choices'][0]; return c['message'].get('content') or '', c.get('finish_reason'), r.get('usage', {}).get('completion_tokens')


def parse(t):
    t = re.sub(r'<think>.*?</think>', '', t, flags=re.S)
    for m in [*re.finditer(r'```(?:json)?\s*(\{.*?\})\s*```', t, re.S)][::-1] + ([re.search(r'\{.*\}', t, re.S)] if '{' in t else []):
        try: j = json.loads(m[1] if m.re.groups else m[0])
        except Exception: continue
        if isinstance(j, dict) and j.get('verdict') in ('approve', 'request_changes'): return j
    return None


def one(a):
    b, side = a; p = b[side]; t0 = time.time()
    q = ASK.format(repo=b['repo'].split('_', 1)[1], title=p['title'], code=p['code'], tests=f"\nTest changes (may be cut):\n```diff\n{p['tests']}\n```\n" if p['tests'] else '')
    for k in range(3):
        try: text, why, n = ask(q + ('\n\nThink briefly, then return only the JSON object.' if k else ''), **({'reasoning_effort': 'low'} if k else {}))
        except Exception as e: text, why, n = '', repr(e)[:100], 0; time.sleep(5)
        j = parse(text)
        if j: break
    r = dict(id=b['id'], side=side, model=MODEL, verdict=j['verdict'] if j else None, bugs=[x for x in (j.get('bugs') or []) if isinstance(x, dict)][:5] if j else [], tokens=n, secs=round(time.time() - t0, 1), tries=k + 1, stop=why)
    with open(OUT, 'a') as f: f.write(json.dumps(r) + '\n')
    return r


if __name__ == '__main__':
    done = {(r['id'], r['side']) for r in map(json.loads, open(OUT))} if os.path.exists(OUT) else set()
    J = [(b, s) for b in B for s in os.environ.get('SIDES', 'bad good').split() if (b['id'], s) not in done]; t = time.time()
    with ThreadPoolExecutor(W) as ex: R = list(ex.map(one, J))
    print(MODEL, len(R), 'reviews in', round(time.time() - t), 's', {s: dict(collections.Counter(str(r['verdict']) for r in R if r['side'] == s)) for s in ('bad', 'good')}, 'median tokens', sorted(r['tokens'] or 0 for r in R)[len(R) // 2] if R else 0)
