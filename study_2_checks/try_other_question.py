"""The complaints about fixes that only came up with the other question, tried like the rest: before the fix, with the fix, newest version.
usage: try_other.py bugs.json [id ...]"""
import json, os, pathlib, subprocess, sys
LAB = pathlib.Path('/lab'); B = {b['id']: b for b in json.load(open(sys.argv[1]))}
T = {
'urllib3-1': '''
import sys, types; m = types.ModuleType('urllib3._version'); m.__version__ = '3'; sys.modules['urllib3._version'] = m
from urllib3.poolmanager import PoolManager
from urllib3.util.url import parse_url
for z in ('%25251', '%25eth0', '%25250'):
    u = 'http://[fe80::1' + z + ']/'
    try:
        p = PoolManager().connection_from_url(u); c = p._new_conn(); print(u, 'parsed', parse_url(u).host, '| pool', p.host, '| connects to', getattr(c, '_dns_host', c.host), '| same host', p.is_same_host(u))
    except Exception as e: print(u, 'CRASH', type(e).__name__, e)''',
'astroid-2': '''
import pathlib, tempfile
from astroid.modutils import get_source_file
d = pathlib.Path(tempfile.mkdtemp())
for n in ('a.cpython-312-x86_64-linux-gnu.so', 'b.abi3.so', 'c.so'): (d / n).write_bytes(b''); (d / (n.split('.')[0] + '.pyi')).write_text('')
for n in ('a.cpython-312-x86_64-linux-gnu.so', 'b.abi3.so', 'c.so'):
    try: print(n, '->', pathlib.Path(get_source_file(str(d / n), prefer_stubs=True)).name)
    except Exception as e: print(n, 'CRASH', type(e).__name__)''',
'marimo-1': '''
import logging, pathlib, shutil, tempfile, inspect
from marimo import _loggers as L
H = L._MarimoFileHandler if hasattr(L, '_MarimoFileHandler') else logging.handlers.TimedRotatingFileHandler
d = pathlib.Path(tempfile.mkdtemp()) / 'logs'; d.mkdir(); f = d / 'x.log'; print(H.__name__, inspect.signature(H.__init__))
h = H(str(f), when='midnight') if 'when' in str(inspect.signature(H.__init__)) else H(str(f)); lg = logging.getLogger('x'); lg.propagate = False; lg.addHandler(h); lg.warning('one'); print('first line written', f.exists())
shutil.rmtree(d); lg.warning('two'); print('folder deleted, next line written', f.exists())''',
'sqlglot-1': '''
import sqlglot
for q in ("SELECT GET_JSON_STRING(x, '$.1.a')", "SELECT GET_JSON_STRING(x, '$.k:1.b')", "SELECT GET_JSON_STRING(x, '$.k.1.b')", "SELECT GET_JSON_STRING(x, '$.a.b')"): print(q[25:-2], '->', sqlglot.transpile(q, read='doris', write='doris')[0][25:-2], '|', sqlglot.transpile(q, read='doris', write='duckdb')[0])''',
'kombu-2': '''
from kombu.utils.functional import LRUCache
c = LRUCache(limit=10); [c.__setitem__(k, 1) for k in 'abc']
for how in ('items', 'keys'):
    try:
        for x in getattr(c, how)(): c[x[0] if how == 'items' else x] = 2
        print(how, 'ok', dict(c.items()))
    except Exception as e: print(how, 'CRASH', type(e).__name__, e)''',
'sympy-1': '''
from sympy import *
from sympy.calculus.singularities import singularities
x = Symbol('x')
for f in ((x**2 + 1)**(x**2), (x**2 + 1)**(x**2 - 5), 1/(x**2 + 1)):
    try: print(f, singularities(f, x), '| at I:', f.subs(x, I))
    except Exception as e: print(f, 'CRASH', type(e).__name__, str(e)[:90], '| at I:', f.subs(x, I))''',
'celery-1': '''
import time, signal
from unittest.mock import Mock, patch
from billiard.einfo import ExceptionInfo
from billiard.exceptions import WorkerLostError
from celery import Celery
from celery.worker.request import Request
app = Celery('x', broker='memory://', backend='cache+memory://'); app.conf.result_backend_always_retry = True
@app.task
def t(): pass
b = t.backend; b.exception_safe_to_retry = lambda e: True; n = {'read': 0, 'store': 0}
def boom(k):
    def f(*a, **kw): n[k] += 1; raise ConnectionError('backend is down')
    return f
b._get_task_meta_for = boom('read'); b._store_result = boom('store'); b.max_sleep_between_retries_ms = 10; b.base_sleep_between_retries_ms = 1
m = app.amqp.as_task_v2('id1', t.name, (), {}); msg = Mock(headers=m.headers, body=__import__('json').dumps(m.body), content_type='application/json', content_encoding='utf-8', properties=m.properties, delivery_info={'redelivered': False, 'exchange': '', 'routing_key': 'celery'}, payload=m.body)
r = Request(msg, app=app, task=t, on_ack=Mock(), on_reject=Mock(), decoded=True, headers=m.headers, body=m.body, content_type='application/json', content_encoding='utf-8')
try: raise WorkerLostError('lost')
except WorkerLostError: e = ExceptionInfo()
def stop(*a): print('STILL RETRYING after 6 seconds', n, flush=True); __import__('os')._exit(0)
signal.signal(signal.SIGALRM, stop); signal.alarm(6)
try: r.on_failure(e, send_failed_event=False); print('returned', n)
except TimeoutError: print('STILL RETRYING after 6 seconds', n)
except Exception as x: print('raised', type(x).__name__, x, n)''',
}
sh = lambda c, d=None, e=None: subprocess.run(c, cwd=d, env=e, capture_output=True, text=True, errors='replace', timeout=400)
for i in sys.argv[2:] or T:
    b = B[i]; src = LAB / 'src' / b['repo']; print('\n=====', i, b['repo'])
    for name, c in (('before the fix', b['fix'] + '^'), ('the fix', b['fix']), ('newest', 'origin/HEAD')):
        wt = LAB / 'wt2' / f'{i}-{name.split()[-1]}'; sh(['git', 'worktree', 'add', '-f', '--detach', str(wt), c], src); (wt / 'tryit.py').write_text(T[i])
        p = sh([str(LAB / 've' / b['repo'] / 'bin/python'), str(wt / 'tryit.py')], '/tmp', {**os.environ, 'PYTHONPATH': f'{wt}/src:{wt}', 'PYTHONDONTWRITEBYTECODE': '1'}); h = sh(['git', 'log', '-1', '--format=%h %cs'], wt).stdout.strip()
        print(f'-- {name} ({h}):', (p.stdout + p.stderr[-700:]).strip()); sh(['git', 'worktree', 'remove', '--force', str(wt)], src)
