"""Find recent bug fixes that come with a regression test, and the commit that introduced each bug.
usage: collect.py SRC_DIR OUT.json  (needs full clones)
A candidate is a fix commit since SINCE that changes a small amount of package code and adds or changes a test.
The introducing commit is the newest commit that git blame names for the lines the fix removed or changed
(for a fix that only adds lines: the lines right around the insertion)."""
import sys, re, json, subprocess, pathlib, collections, datetime
from concurrent.futures import ThreadPoolExecutor

SINCE = '2026-06-01'
INTRO_AFTER = '2023-06-01'
FIX = re.compile(r'\b(fix\w*|bug|regression|crash\w*|incorrect\w*|wrong\w*|broken)\b', re.I)
SKIP = re.compile(r'\b(typo|docs?|lint|ruff|mypy|pyright|typing|ci|changelog|bump|deps?|release|flaky|test only)\b', re.I)
TEST = re.compile(r'(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$')
NOTSRC = re.compile(r'(^|/)(docs?|docs_src|examples?|benchmarks?|scripts?|tools?|ci|\.github)/|(^|/)(setup|conftest|noxfile|tasks)\.py$')


def git(d, *a):
    return subprocess.run(['git', '-C', str(d), *a], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout


def hunks(diff):
    """{path: [(old_start, old_len, removed_old_lines)]}"""
    out = collections.defaultdict(list); path = None; ln = 0; rem = None
    for x in diff.split('\n'):
        if x.startswith('--- '): path = x[6:] if x.startswith('--- a/') else None
        elif x.startswith('@@'):
            m = re.match(r'@@ -(\d+)(?:,(\d+))? \+', x); ln = int(m[1]); rem = []
            if path: out[path].append((ln, int(m[2] or 1), rem))
        elif path and x.startswith('-') and not x.startswith('---'):
            if x[1:].strip() and not x[1:].strip().startswith('#'): rem.append(ln)
            ln += 1
    return out


def one(d):
    res = []
    log = git(d, 'log', 'HEAD', f'--since={SINCE}', '--no-merges', '--format=%H%x1f%P%x1f%cI%x1f%s')
    for row in log.strip().split('\n'):
        if row.count('\x1f') != 3: continue
        h, par, date, subj = row.split('\x1f')
        if not FIX.search(subj) or SKIP.search(subj) or not par or ' ' in par: continue
        num = [l.split('\t') for l in git(d, 'show', '--numstat', '--format=', h).strip().split('\n') if l.count('\t') == 2]
        py = [(int(a), int(b), p) for a, b, p in num if p.endswith('.py') and a != '-' and '=>' not in p]
        tests = [p for a, b, p in py if TEST.search(p) and a > 0 and re.search(r'(^|/)test[^/]*\.py$|_test\.py$', p)]
        src = [(a, b, p) for a, b, p in py if not TEST.search(p) and not NOTSRC.search(p)]
        size = sum(a + b for a, b, _ in src)
        if not tests or not src or size > 60 or len(src) > 3: continue
        blamed = collections.Counter(); mode = 'removed'
        H = hunks(git(d, 'diff', '-U0', f'{h}^', h, '--', *[p for *_, p in src]))
        rng = [(p, n, n) for p, L in H.items() for s, k, rem in L for n in rem]
        if not rng:
            mode = 'around'; rng = [(p, max(1, s - 1), s + 2) for p, L in H.items() for s, k, rem in L]
        for p, a, b in rng[:60]:
            for l in git(d, 'blame', '-w', '-l', '-s', '-L', f'{a},{b}', f'{h}^', '--', p).split('\n'):
                m = re.match(r'\^?([0-9a-f]{39,40})', l)
                if m: blamed[m[1]] += 1
        if not blamed: continue
        info = []
        for c in blamed:
            q = git(d, 'show', '-s', '--format=%H%x1f%P%x1f%cI%x1f%s', c).strip().split('\x1f')
            if len(q) == 4: info.append(q)
        if not info: continue
        for q in sorted(info, key=lambda q: q[2], reverse=True)[:2]:
            c, cp, cdate, csubj = q
            if cdate < INTRO_AFTER or not cp or ' ' in cp: continue
            nm = [l.split('\t') for l in git(d, 'show', '--numstat', '--format=', c).strip().split('\n') if l.count('\t') == 2]
            cs = [(int(a), int(b), p) for a, b, p in nm if p.endswith('.py') and a != '-' and '=>' not in p and not TEST.search(p) and not NOTSRC.search(p)]
            sz = sum(a + b for a, b, _ in cs)
            if not 3 <= sz <= 400 or len(cs) > 10: continue
            res.append(dict(repo=d.name, fix=h, fix_date=date, fix_subj=subj, fix_src=[p for *_, p in src], tests=tests, fix_size=size,
                            intro=c, intro_date=cdate, intro_subj=csubj, intro_src=[p for *_, p in cs], intro_size=sz, mode=mode, share=round(blamed[c] / sum(blamed.values()), 2)))
    return res


if __name__ == '__main__':
    D = sorted(p for p in pathlib.Path(sys.argv[1]).iterdir() if (p / '.git').exists())
    with ThreadPoolExecutor(24) as ex: R = [x for r in ex.map(one, D) for x in r]
    json.dump(R, open(sys.argv[2], 'w'), indent=1)
    print(len(R), 'pairs from', len({x['fix'] for x in R}), 'fixes in', len({x['repo'] for x in R}), 'projects')
    print(collections.Counter(x['repo'] for x in R if True).most_common(80))
