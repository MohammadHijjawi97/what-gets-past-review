"""Prove each bug by running the fix's own tests on four versions of the project.
usage: verify.py pairs.json OUT.json [repo ...]
A bug is kept when the fix's tests pass on the fix, fail on its parent, fail the SAME way on the introducing commit, and do not fail that way on the commit before it."""
import sys, re, json, subprocess, pathlib, collections, os, shutil, tempfile, time, xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
LAB = pathlib.Path('/lab'); ENVB = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'SETUPTOOLS_SCM_PRETEND_VERSION': '', 'CI': '1', 'NO_COLOR': '1', 'UV_LINK_MODE': 'hardlink'}
ENVB.pop('SETUPTOOLS_SCM_PRETEND_VERSION')


def sh(cmd, cwd, t=600, env=None):
    try: p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, errors='replace', timeout=t, env=env or ENVB, stdin=subprocess.DEVNULL); return p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired: return 124, 'timeout'


def setup(name):
    src = LAB / 'src' / name; wt = LAB / 'wt' / name; ve = LAB / 've' / name
    if not wt.exists(): sh(['git', 'worktree', 'add', '-f', '--detach', str(wt), 'HEAD'], src)
    sh(['git', 'checkout', '-f', '--detach', sh(['git', 'rev-parse', 'HEAD'], src)[1].strip()], wt)
    env = {**ENVB, 'VIRTUAL_ENV': str(ve), 'PATH': f'{ve}/bin:' + ENVB['PATH']}
    if not (ve / 'ok').exists():
        sh(['uv', 'venv', '-q', '--python', '3.12', str(ve)], LAB)
        pkg = wt / 'libs/langgraph' if name.startswith('langchain-ai_langgraph') else wt
        c, o = sh(['uv', 'pip', 'install', '-q', '-e', str(pkg)], wt, 1200, env)
        log = [o[-500:]] if c else []
        sh(['uv', 'pip', 'install', '-q', 'pytest', 'pytest-asyncio', 'pytest-mock', 'pytest-timeout', 'pytest-xdist', 'anyio', 'trio', 'hypothesis', 'freezegun', 'responses', 'pytest-httpbin', 'pytest-cov', 'pytest-benchmark', 'syrupy', 'inline-snapshot', 'dirty-equals', 'pyyaml', 'requests', 'httpx', 'numpy', 'pandas'], wt, 1200, env)
        try:
            import tomllib; pp = tomllib.loads((pkg / 'pyproject.toml').read_text())
        except Exception: pp = {}
        ex = [e for e in (pp.get('project', {}).get('optional-dependencies') or {}) if re.search(r'test|dev|all|full', e, re.I)]
        for e in ex: sh(['uv', 'pip', 'install', '-q', '-e', f'{pkg}[{e}]'], wt, 1200, env)
        for g in (pp.get('dependency-groups') or {}):
            if re.search(r'test|dev', g, re.I): sh(['uv', 'pip', 'install', '-q', '--group', g], pkg, 1200, env)
        for r in list(pkg.glob('*requirements*test*.txt')) + list(pkg.glob('*test*requirements*.txt')) + list(pkg.glob('requirements/test*.txt')) + list(pkg.glob('requirements*dev*.txt')): sh(['uv', 'pip', 'install', '-q', '-r', str(r)], pkg, 1200, env)
        sh(['uv', 'pip', 'install', '-q', '--no-deps', '-e', str(pkg)], wt, 1200, env)
        (ve / 'ok').write_text('\n'.join(log))
    if not (ve / 'ok2').exists():       # extra pytest plugins that the project never mentions can break strict test settings
        txt = ' '.join(f.read_text(errors='ignore') for g in ('*.toml', '*.txt', '*.ini', '*.cfg', 'requirements*/*.txt', 'requirements*/*.in', 'libs/langgraph/*.toml') for f in wt.glob(g)).lower().replace('_', '-')
        drop = [x for x in ('pytest-asyncio', 'pytest-mock', 'pytest-httpbin', 'pytest-cov', 'pytest-benchmark', 'syrupy', 'inline-snapshot') if x not in txt]
        if drop: sh(['uv', 'pip', 'uninstall', '-q', *drop], wt, 300, env)
        (ve / 'ok2').write_text(' '.join(drop))
    return src, wt, env


NORM = [(re.compile(r'0x[0-9a-f]+'), 'HEX'), (re.compile(r'/[\w./-]+'), 'PATH'), (re.compile(r'\d+'), 'N')]
def sig(e):
    m = (e.get('message') or (e.text or '')).strip().split('\n')[0]
    for a, b in NORM: m = a.sub(b, m)
    return m[:140]


def run(wt, env, files, only=None):
    x = tempfile.mktemp(suffix='.xml'); r = {}
    for extra in ([], ['-o', 'addopts=']):
        c, o = sh(['python', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', '--timeout=60', f'--junitxml={x}', '--tb=short', *extra, *files], wt, 420, env)
        try: root = ET.parse(x).getroot()
        except Exception: continue
        for t in root.iter('testcase'):
            k = f"{t.get('classname')}::{t.get('name')}"; f = next((q for q in t if q.tag in ('failure', 'error')), None)
            r[k] = 'skip' if any(q.tag == 'skipped' for q in t) else 'ok' if f is None else sig(f)
        os.remove(x)
        if r: break
    return r, o[-400:]


def state(wt, commit, fix, tests):
    sh(['git', 'checkout', '-f', '-q', '--detach', commit], wt); sh(['git', 'clean', '-fdq'], wt)
    if commit != fix: sh(['git', 'checkout', '-q', fix, '--', *tests], wt)


def repo(a):
    name, L = a; out = []
    try: src, wt, env = setup(name)
    except Exception as e: return [dict(repo=name, status='setup ' + repr(e)[:200])]
    memo = {}
    for p in L:
        t0 = time.time(); q = dict(p); tests = p['tests']
        try:
            if p['fix'] not in memo:
                state(wt, p['fix'], p['fix'], tests); F, lf = run(wt, env, tests); state(wt, p['fix'] + '^', p['fix'], tests); P, lp = run(wt, env, tests)
                memo[p['fix']] = (F, P, lf, lp)
            F, P, lf, lp = memo[p['fix']]
            rev = {k: P[k] for k in F if F[k] == 'ok' and P.get(k) not in (None, 'ok', 'skip')}
            if not F or not any(v == 'ok' for v in F.values()): q['status'] = 'tests do not run'; q['log'] = lf
            elif not rev: q['status'] = 'no test fails before the fix'
            else:
                q['reveal'] = rev; state(wt, p['intro'], p['fix'], tests); I, _ = run(wt, env, tests); same = {k for k in rev if I.get(k) == rev[k]}
                q['at_intro'] = {k: I.get(k) for k in rev}
                if not same: q['status'] = 'not shown at the introducing commit'
                else:
                    state(wt, p['intro'] + '^', p['fix'], tests); B, _ = run(wt, env, tests); q['before_intro'] = {k: B.get(k) for k in rev}
                    good = {k for k in same if B.get(k) != rev[k]}
                    q['status'] = 'regression' if any(B.get(k) == 'ok' for k in good) else 'born with it' if good else 'already there before'
        except Exception as e: q['status'] = 'error ' + repr(e)[:150]
        q['secs'] = round(time.time() - t0); out.append(q)
    return out


if __name__ == '__main__':
    R = json.load(open(sys.argv[1])); by = collections.defaultdict(list)
    for p in R:
        if not sys.argv[3:] or p['repo'] in sys.argv[3:]: by[p['repo']].append(p)
    for d in ('wt', 've', 'res'): (LAB / d).mkdir(exist_ok=True)
    def go(a):
        f = LAB / 'res' / f'{a[0]}.json'
        if f.exists(): return json.load(open(f))
        o = repo(a); json.dump(o, open(f, 'w'), indent=1); print(time.strftime('%H:%M:%S'), a[0], dict(collections.Counter(x['status'] for x in o)), flush=True); return o
    with ThreadPoolExecutor(7) as ex: O = [x for o in ex.map(go, sorted(by.items(), key=lambda x: len(x[1]))) for x in o]
    json.dump(O, open(sys.argv[2], 'w'), indent=1); print(collections.Counter(x['status'] for x in O))
