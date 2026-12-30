"""The checks that are not AI reviewers: two type checkers, a linter, and the tests the project already had.
usage: checks.py bugs.json OUT.json      (run inside the container, after verify.py has built the project environments)
For each patch, only what is NEW compared with the commit before it counts."""
import sys, json, re, collections, subprocess, time, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import LAB, sh, setup, run
T = LAB / 'tools'


def tools():
    if not (T / 'ok').exists():
        sh(['uv', 'venv', '-q', '--python', '3.12', str(T)], LAB); print(sh(['uv', 'pip', 'install', '-q', '--python', str(T / 'bin/python'), 'mypy', 'pyright', 'ruff'], LAB, 900)); (T / 'ok').write_text('')
    (LAB / 'empty').mkdir(exist_ok=True); (LAB / 'empty/x.py').write_text('x = 1\n')
    return {n: sh([str(T / 'bin' / n), '--version'], LAB / 'empty')[1].strip().split('\n')[-1] for n in ('mypy', 'pyright', 'ruff')}


def norm(m): return re.sub(r'\s+', ' ', re.sub(r'"[^"]*"\s+line \d+|line \d+|:\d+', '', m)).strip()


def static(wt, py, files):
    files = [f for f in files if (wt / f).exists()]; R = {'mypy': [], 'pyright': [], 'ruff': []}
    if not files: return R
    c, o = sh([str(T / 'bin/mypy'), '--config-file=', '--python-executable', py, '--ignore-missing-imports', '--follow-imports=silent', '--check-untyped-defs', '--no-incremental', '--explicit-package-bases', '--no-error-summary', '--hide-error-context', *files], wt, 600)
    for m in re.finditer(r'^(\S+?\.py):(\d+): error: (.*)$', o, re.M):
        if m[1] in files: R['mypy'].append((m[1], int(m[2]), m[3]))
    (LAB / 'empty/pyrightconfig.json').write_text('{}')
    c, o = sh([str(T / 'bin/pyright'), '--outputjson', '--pythonpath', py, *files], wt, 600)
    try:
        for g in json.loads(o[o.index('{'):])['generalDiagnostics']:
            if g['severity'] == 'error': R['pyright'].append((g['file'].split(str(wt) + '/')[-1], g['range']['start']['line'] + 1, g['message'].split('\n')[0] + f" [{g.get('rule', '')}]"))
    except Exception: R['pyright'] = None
    c, o = sh([str(T / 'bin/ruff'), 'check', '--isolated', '--no-cache', '--select', 'E9,F,B,PLE,PLW,RUF', '--ignore', 'RUF001,RUF002,RUF003,RUF100,PLW2901', '--output-format', 'json', *files], wt, 120)
    try: R['ruff'] = [(g['filename'].split(str(wt) + '/')[-1], g['location']['row'], f"{g['code']} {g['message']}") for g in json.loads(o[o.index('['):])]
    except Exception: R['ruff'] = None
    return R


def new(a, b):
    """diagnostics of b that a did not have (line numbers ignored)"""
    if a is None or b is None: return None
    left = collections.Counter((f, norm(m)) for f, _, m in a); out = []
    for f, l, m in b:
        k = (f, norm(m))
        if left[k]: left[k] -= 1
        else: out.append((f, l, m))
    return out


def project(a):
    name, L = a; out = []; src, wt, env = setup(name); py = str(LAB / 've' / name / 'bin/python')
    def at(c): sh(['git', 'checkout', '-f', '-q', '--detach', c], wt); sh(['git', 'clean', '-fdq'], wt)
    for b in L:
        for side, c, files in (('bad', b['intro'], b['intro_src']), ('good', b['fix'], b['fix_src'])):
            t = time.time(); r = dict(id=b['id'], side=side); at(c + '^'); S0 = static(wt, py, files); have = [x for x in b['tests'] if (wt / x).exists()]; T0 = run(wt, env, have)[0] if have else {}
            at(c); S1 = static(wt, py, files); have1 = [x for x in b['tests'] if (wt / x).exists()]; T1 = run(wt, env, have1)[0] if have1 else {}
            for k in S0: r[k] = new(S0[k], S1[k])
            r['tests_run'] = sum(v in ('ok',) or v != 'skip' for v in T1.values()); r['tests_new_fail'] = {k: v for k, v in T1.items() if v not in ('ok', 'skip') and T0.get(k, 'ok') in ('ok', 'skip')}
            r['secs'] = round(time.time() - t); out.append(r)
    print(time.strftime('%H:%M:%S'), name, [(r['id'], r['side'], *(len(r[k]) if r[k] is not None else 'x' for k in ('mypy', 'pyright', 'ruff')), len(r['tests_new_fail']), r['tests_run']) for r in out], flush=True)
    return out


if __name__ == '__main__':
    V = tools(); print(V); B = json.load(open(sys.argv[1])); by = collections.defaultdict(list)
    for b in B: by[b['repo']].append(b)
    with ThreadPoolExecutor(6) as ex: O = [x for o in ex.map(project, by.items()) for x in o]
    json.dump(dict(versions=V, results=sorted(O, key=lambda r: (r['id'], r['side']))), open(sys.argv[2], 'w'), indent=1); print(len(O), 'done')
