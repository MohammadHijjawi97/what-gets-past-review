import sys, os
import nox.tox_to_nox as t; print(t.__file__)
ini = "".join(f"[testenv:{n}]\nbase_python = py312\npy_impl = cpython\npy_dot_ver = 3.12\nset_env =\ncommands = pytest\ndeps = pytest\ndescription =\nchange_dir = {os.getcwd()}\n\n" for n in ("py3.12-lint", "py3_12_lint", "3.12"))
t.check_output = lambda *a, **k: ini
sys.argv = ["tox-to-nox", "--output", "/tmp/noxfile_ss_%s.py" % os.environ["SIDE"]]
try:
    t.main(); s = open(sys.argv[2]).read(); print([l for l in s.splitlines() if l.startswith("def ")])
except Exception as e: print(type(e).__name__, e)
