"""One table for all checks: what each one catches, what only it catches, and what it costs in false alarms.
usage: analyze.py DATA_DIR      DATA_DIR holds bugs.csv, reviews.jsonl, same_bug.csv, static.csv, agent_tests.csv, existing_tests.csv
A reviewer catches a bug when it asks for changes AND one of its findings names the bug that was fixed later (same_bug.csv).
A false alarm is any complaint about the good patch: the commit that fixed the bug, as merged by the project."""
import csv, json, sys, random, math, itertools, collections, pathlib
D = pathlib.Path(sys.argv[1]); rd = lambda n: list(csv.DictReader(open(D / n, encoding='utf-8')))
B = rd('bugs.csv'); ID = [b['id'] for b in B]; PR = {b['id']: b['project'] for b in B}; N = len(ID)
REV = [json.loads(l) for l in open(D / 'reviews.jsonl', encoding='utf-8')]; REV = [r for r in REV if r['id'] in PR]
SAME = {(r['id'], r['model'], int(r['finding'])) for r in rd('same_bug.csv') if r['same_bug'] == 'yes'}
HOST = [m for m in ('claude-opus-5.6', 'claude-sonnet-5.6', 'claude-haiku-5.5') if any(r['model'] == m for r in REV)]; M = sorted({r['model'] for r in REV} - set(HOST));  # M: the small models that run on the laptop
caught = collections.defaultdict(set); alarm = collections.defaultdict(set); asked = collections.defaultdict(set)
for r in REV:
    if r['verdict'] != 'request_changes': continue
    if r['side'] == 'good': alarm[r['model']].add(r['id']); continue
    asked[r['model']].add(r['id'])
    if any((r['id'], r['model'], n) in SAME for n in range(len(r['bugs']))): caught[r['model']].add(r['id'])
OTHER = []
for n in ('mypy', 'pyright', 'ruff'):
    OTHER.append(n)
    for r in rd('static.csv'):
        if r['tool'] != n or r['id'] not in PR: continue
        if r['patch'] == 'good': alarm[n].add(r['id'])
        else:
            asked[n].add(r['id'])
            if r['names_the_bug'] == 'yes': caught[n].add(r['id'])
for n, f in (('existing tests', 'existing_tests.csv'), ('agent-written tests', 'agent_tests.csv')):
    if not (D / f).exists(): continue
    OTHER.append(n)
    for r in rd(f):
        if r['id'] not in PR or r['alarm'] != 'yes': continue
        if r['patch'] == 'good': alarm[n].add(r['id'])
        else:
            asked[n].add(r['id'])
            if r['caught'] == 'yes': caught[n].add(r['id'])
ALL = M + HOST + OTHER
print(N, 'bugs,', len(set(PR.values())), 'projects,', len(REV), 'reviews,', sum(r['verdict'] is None for r in REV), 'without an answer\n')
print(f"{'check':22s} {'caught':>8s} {'only this check':>16s} {'complains, wrong reason':>24s} {'alarm on good patch':>20s}")
rows = []
for c in ALL:
    only = caught[c] - set().union(*(caught[d] for d in ALL if d != c)); wrong = asked[c] - caught[c]
    rows.append(dict(check=c, bugs=N, caught=len(caught[c]), only_this_check=len(only), complains_for_another_reason=len(wrong), alarm_on_good_patch=len(alarm[c])))
    print(f"{c:22s} {len(caught[c]):4d} {len(caught[c]) / N:4.0%} {len(only):16d} {len(wrong):24d} {len(alarm[c]):14d} {len(alarm[c]) / N:5.0%}")
csv.DictWriter(f := open(D / 'table.csv', 'w', newline='', encoding='utf-8'), rows[0].keys()).writeheader(); csv.DictWriter(f, rows[0].keys()).writerows(rows); f.close()


def five(ids):
    n = len(ids); miss = sum(all(i not in caught[m] for m in M) for i in ids) / n; ind = math.prod(sum(i not in caught[m] for i in ids) / n for m in M); return miss, ind


miss, ind = five(ID); random.seed(1); G = collections.defaultdict(list)
for i in ID: G[PR[i]].append(i)
P = list(G); S = []
for _ in range(10000):
    ids = [i for p in random.choices(P, k=len(P)) for i in G[p]]; a, b = five(ids); S.append((a, b, a / b if b else float('inf')))
rng = lambda k: (sorted(s[k] for s in S)[250], sorted(s[k] for s in S)[9749])
print(f"\nmissed by all {len(M)} reviewers: {round(miss * N)} of {N} = {miss:.0%} (95% {rng(0)[0]:.0%} to {rng(0)[1]:.0%}); if their misses were independent: {ind:.1%} (95% {rng(1)[0]:.1%} to {rng(1)[1]:.1%}); ratio {miss / ind if ind else float('inf'):.1f} (95% {rng(2)[0]:.1f} to {rng(2)[1]:.1f}), resampling projects")
any_alarm = [i for i in ID if any(i in alarm[m] for m in M)]; print(f"at least one of the {len(M)} reviewers complains about the good patch: {len(any_alarm)} of {N} = {len(any_alarm) / N:.0%}")
print('\nreviewers added one by one (average over all orders)')
for k in range(1, len(M) + 1):
    C = list(itertools.combinations(M, k)); print(f"  {k}: catches {sum(len(set().union(*(caught[m] for m in c))) for c in C) / len(C) / N:.0%}, alarm on {sum(len(set().union(*(alarm[m] for m in c))) for c in C) / len(C) / N:.0%} of the good patches")
left = [i for i in ID if all(i not in caught[m] for m in M)]; print(f"\nof the {len(left)} bugs that all reviewers miss:")
for c in OTHER: print(f"  {c:20s} catches {len(set(left) & caught[c])}: {sorted(set(left) & caught[c])}")
none = [i for i in ID if not any(i in caught[c] for c in ALL)]; print(f"nothing catches {len(none)} of {N}")
hits = collections.Counter(sum(i in caught[m] for m in M) for i in ID); print('\nbugs by number of reviewers that catch them', dict(sorted(hits.items())))
for b in B: b.update({c: 'caught' if b['id'] in caught[c] else 'other complaint' if b['id'] in asked[c] else '' for c in ALL}); b.update({'alarm on fix: ' + c: 'yes' if b['id'] in alarm[c] else '' for c in ALL})
w = csv.DictWriter(f := open(D / 'bug_by_check.csv', 'w', newline='', encoding='utf-8'), B[0].keys()); w.writeheader(); w.writerows(B); f.close()
if HOST:
    U = lambda c: set().union(*(caught[m] for m in c)); A = lambda c: set().union(*(alarm[m] for m in c))
    print(f"\nthe {len(M)} small reviewers together: {len(U(M))} of {N}, complaints about {len(A(M))} fixes")
    for k in range(1, len(HOST) + 1):
        for c in itertools.combinations(HOST, k): print(f"  {' + '.join(c):58s} {len(U(c)):3d} of {N} = {len(U(c)) / N:.0%}, complaints about {len(A(c))} fixes; with the small ones {len(U(c) | U(M))} and {len(A(c) | A(M))}")
    print('  only the small ones see:', sorted(U(M) - U(HOST))); print('  no reviewer sees', N - len(U(M) | U(HOST)), 'of', N)
    for m in HOST:
        S = []
        for _ in range(10000): ids = [i for p in random.choices(P, k=len(P)) for i in G[p]]; S.append(sum(i in caught[m] for i in ids) / len(ids))
        S.sort(); print(f"  {m}: {len(caught[m])} of {N} = {len(caught[m]) / N:.0%} (95% {S[250]:.0%} to {S[9749]:.0%})")
    for cut in ('2026-11-01',):
        for name, ids in (('before', [b['id'] for b in B if b['fix_date'] < cut]), ('from', [b['id'] for b in B if b['fix_date'] >= cut])): print(f"  fixed {name} {cut}: {len(ids)} bugs;", ', '.join(f"{m} {sum(i in caught[m] for i in ids)} ({sum(i in caught[m] for i in ids) / len(ids):.0%})" for m in HOST))
    print('\nthe doubtful labels all counted as no, as they are, all counted as yes')
    L = rd('same_bug.csv'); ways = [collections.defaultdict(set) for _ in range(3)]
    for r in L:
        for w, ok in zip(ways, (r['same_bug'] == 'yes' and r['doubtful'] == 'no', r['same_bug'] == 'yes', r['same_bug'] == 'yes' or r['doubtful'] == 'yes')):
            if ok: w[r['model']].add(r['id'])
    for n, c in [(m, [m]) for m in M + HOST] + [('all small ones', M), ('all hosted ones', HOST), ('all', M + HOST)]: print(f"  {n:20s}", *(len(set().union(*(w[m] for m in c))) for w in ways))
    D2 = lambda a, b: (len(a - b), len(b - a)); sign = lambda x, y: min(1, 2 * sum(math.comb(x + y, k) for k in range(min(x, y) + 1)) / 2 ** (x + y)) if x + y else 1
    for m in HOST: x, y = D2(caught[m], U(M)); print(f"  {m} against the small ones together: {x} bugs only here, {y} only there, sign test p = {sign(x, y):.3f}")
