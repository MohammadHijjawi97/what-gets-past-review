"""The large reviewer complained about some of the FIXES. Is it right? Runs a small script on the commit before the fix, on the fix, and on the newest version.
usage: try_complaints.py bugs.json [id ...]      (inside the container, in separate checkouts)"""
import json, os, pathlib, subprocess, sys
LAB = pathlib.Path('/lab'); B = {b['id']: b for b in json.load(open(sys.argv[1]))}
T = {
'narwhals-1': '''
import narwhals as nw, pyarrow as pa
print(nw.__file__); s = nw.from_native(pa.chunked_array([[1, 2, 3]]), series_only=True); i = nw.from_native(pa.chunked_array([pa.array([], pa.int64())]), series_only=True)
print(s.scatter(i, i).to_list())
none = s.filter(s > 5)          # positions from a filter that matched nothing
for x, y in ((none, none), ([], [])):
    try: print(s.scatter(x, y).to_list())
    except Exception as e: print('CRASH', type(e).__name__, str(e)[:120])''',
'networkx-1': '''
import networkx as nx
G = nx.path_graph(5, create_using=nx.DiGraph); print(nx.group_betweenness_centrality(G, [1, 3, 3], normalized=False), 'want', nx.group_betweenness_centrality(G, [1, 3], normalized=False))
G = nx.path_graph(5); print(nx.group_betweenness_centrality(G, [1, 3, 3], normalized=False), 'want', nx.group_betweenness_centrality(G, [1, 3], normalized=False))''',
'sqlglot-1': '''
import sqlglot
for q in ("SELECT GET_JSON_STRING(x, '$.1.2')", "SELECT GET_JSON_STRING(x, '$.k:1.2')"): print(sqlglot.transpile(q, read='doris', write='doris'))''',
'sympy-1': '''
from sympy import *
from sympy.calculus.singularities import singularities
x = Symbol('x'); r = Symbol('r', real=True)
for f, v in ((2**x, x), (2**(r + I), r)):
    try: print(f, singularities(f, v))
    except Exception as e: print(f, 'CRASH', type(e).__name__, str(e)[:90])''',
'instructor-3': '''
from pydantic import BaseModel
from instructor.v2.providers.bedrock.handlers import _prepare_bedrock_strict_schema as f
class M(BaseModel):
    minItems: int
    name: str
class N(BaseModel):
    properties: list[str]
for m in (M, N):
    try: print(m.__name__, str(f(m))[:260])
    except Exception as e: print(m.__name__, 'CRASH', type(e).__name__, str(e)[:120])''',
'isort-2': '''
import isort, ast
src = 'import aaaaaaaaaaaaaaaaaaaaaaaa.bbbbbbbbbbbbbbbbbbbbbbb\\nimport cccccccccccccccccccccc.dddddddddddddddddddddd\\nimport eeeeeeeeeeee.fffffffffff\\n'
o = isort.code(src, combine_straight_imports=True, profile='black'); print(o)
try: ast.parse(o); print('valid')
except SyntaxError as e: print('SYNTAX ERROR')
# second complaint: an aliased import that fits without its comment
for src in ('from some_module.with_a_name import some_function_name as other_function_name  # type: ignore\\n', 'from some_module.with_a_name import some_function_name as a_name  # type: ignore[attr-defined]\\n'):
    print(isort.code(src, force_single_line=True)); print(isort.code(src, force_single_line=True, profile='black'))''',
'llm-2': '''
import asyncio, httpx2 as httpx, llm.utils as u
B = 'data: \\u0645\\u0631\\u062d\\u0628\\u0627'.encode()
class S(httpx.AsyncByteStream):
    async def __aiter__(self): yield B[:7]; yield B[7:]
    async def aclose(self): pass
class T(httpx.AsyncBaseTransport):
    async def handle_async_request(self, request): return httpx.Response(200, stream=S())
async def go():
    if not hasattr(u, '_AsyncLogTransport'): print('no async logging yet'); return
    async with httpx.AsyncClient(transport=u._AsyncLogTransport(T())) as c:
        async with c.stream('GET', 'http://x') as r:
            async for x in r.aiter_bytes(): pass
    print('fine')
try: asyncio.run(go())
except Exception as e: print('CRASH', type(e).__name__, str(e)[:120])''',
'sqlite-utils-1': '''
import pathlib, tempfile, subprocess, sys, os
d = pathlib.Path(tempfile.mkdtemp()); (d / 'migrations.py').write_text("""
from sqlite_utils import Migrations
class Legacy:                      # the older class of sqlite-migrate: stop_before is one string
    def __init__(self, name): self.name = name; self.m = [('z', lambda db: db['legacy'].insert({'a': 1}))]
    def ensure_migrations_table(self, db): db['_sqlite_migrations'].create({'migration_set': str, 'name': str, 'applied_at': str}, pk='name', if_not_exists=True)
    def pending(self, db): return [type('M', (), {'name': n, 'applied_at': None})() for n, _ in self.m]
    def applied(self, db): return []
    def apply(self, db, stop_before=None):
        for n, f in self.m:
            if n == stop_before: return
            f(db)
m1 = Migrations('one')
@m1()
def x(db): db['t1'].insert({'a': 1})
@m1()
def a(db): db['t1a'].insert({'a': 1})
m2 = Migrations('two')
@m2()
def b(db): db['t2'].insert({'a': 1})
old = Legacy('old')
""")
p = subprocess.run([sys.executable, '-m', 'sqlite_utils', 'migrate', str(d / 'x.db'), str(d / 'migrations.py'), '--stop-before', 'a', '--stop-before', 'b'], capture_output=True, text=True, env=os.environ)
print(p.returncode, (p.stdout + p.stderr)[-400:])
import sqlite3; print([r[0] for r in sqlite3.connect(d / 'x.db').execute('select name from sqlite_master where type="table"')])''',
'sqlglot-3': '''
import sqlglot
for q in ('SELECT * FROM SEMANTIC_VIEW(tbl DIMENSIONS a.b FACTS a.d METRICS a.c)', 'SELECT * FROM SEMANTIC_VIEW(tbl DIMENSIONS a.b FACTS a.d)', 'SELECT * FROM SEMANTIC_VIEW(tbl METRICS a.c DIMENSIONS a.b)'):
    try: o = sqlglot.transpile(q, read='snowflake', write='snowflake')[0]; print(o == q, o)
    except Exception as e: print('CRASH', str(e)[:100])''',
'griffe-1': '''
import griffe
with griffe.temporary_visited_package('p', {'__init__.py': '', 'm.py': '__all__ = ["x"]\\ndef x(): ...\\ndef helper(): ...\\n', 'a.py': 'class Base:\\n    from p.m import helper\\nclass Sub(Base): ...\\n'}, resolve_aliases=True) as p:
    p['m.helper'].public = False
    for n in ('a.Base', 'a.Sub'):
        o = p[n].all_members['helper']; print(n, o.kind, 'public =', o.public, 'is_public =', o.is_public)''',
'sqlfluff-3': '''
from sqlfluff.core import FluffConfig
from sqlfluff.core.templaters import PythonTemplater
c = FluffConfig(overrides={'dialect': 'ansi', 'ignore': 'templating'})
for q in ('SELECT {foo.bar:>10} x', 'SELECT {foo:>10} x', 'SELECT {foo.bar!s} x'):
    try: print(repr(str(PythonTemplater().process(in_str=q, fname='t', config=c)[0])))
    except Exception as e: print('CRASH', type(e).__name__, str(e)[:120])''',
'black-1': '''
import os, subprocess, sys, tempfile, pathlib
d = tempfile.mkdtemp(); open(os.path.join(os.fsencode(d), b'caf\\xe9.py'), 'w').write('x = 1\\n'); (pathlib.Path(d) / 'pyproject.toml').write_text('')
for loc in ('C', 'POSIX', 'C.UTF-8'):
    p = subprocess.run([sys.executable, '-m', 'black', '--show-files', d], capture_output=True, env={**os.environ, 'LC_ALL': loc})
    print(loc, p.returncode, p.stdout[-80:], p.stderr[-160:])''',
'marimo-1': '''
import pathlib, re, sys
root = pathlib.Path(__file__).parent; print(re.findall('requires-python.*', (root / 'pyproject.toml').read_text()))
import subprocess; print(subprocess.run(['grep', '-rn', 'sys.exception()', str(root / 'marimo'), '--include=*.py'], capture_output=True, text=True).stdout[-400:])''',
'packaging-1': '''
import sysconfig, packaging.tags as t
print(type(t._generic_abi()).__name__)
for v in ('.so', '.pypy311-pp73-x86_64-linux-gnu.so'):
    real = sysconfig.get_config_var; sysconfig.get_config_var = lambda n, r=real, v=v: v if n == 'EXT_SUFFIX' else r(n)
    old = t.interpreter_name; t.interpreter_name = lambda **k: 'pp'
    for f in [n for n in ('interpreter_abi', '_interpreter_abi') if hasattr(t, n)]:
        try: print(v, f, getattr(t, f)())
        except Exception as e: print(v, f, 'CRASH', type(e).__name__, str(e)[:100])
    try: print(v, [str(x) for x in t.sys_tags()][:2])
    except BaseException as e: print(v, 'sys_tags CRASH', type(e).__name__, str(e)[:100])
    sysconfig.get_config_var = real; t.interpreter_name = old''',
}
sh = lambda c, d=None, e=None: subprocess.run(c, cwd=d, env=e, capture_output=True, text=True, errors='replace', timeout=400)
for i in sys.argv[2:] or T:
    b = B[i]; src = LAB / 'src' / b['repo']; print('\n=====', i, b['repo'])
    for name, c in (('before the fix', b['fix'] + '^'), ('the fix', b['fix']), ('newest', 'origin/HEAD')):
        wt = LAB / 'wt2' / f'{i}-{name.split()[-1]}'; sh(['git', 'worktree', 'add', '-f', '--detach', str(wt), c], src); (wt / 'tryit.py').write_text(T[i])
        p = sh([str(LAB / 've' / b['repo'] / 'bin/python'), str(wt / 'tryit.py')], '/tmp', {**os.environ, 'PYTHONPATH': f'{wt}/src:{wt}', 'PYTHONDONTWRITEBYTECODE': '1'}); h = sh(['git', 'log', '-1', '--format=%h %cs'], wt).stdout.strip()
        print(f'-- {name} ({h}):', (p.stdout + p.stderr[-700:]).strip()); sh(['git', 'worktree', 'remove', '--force', str(wt)], src)
