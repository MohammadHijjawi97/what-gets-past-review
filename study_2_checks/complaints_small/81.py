import os, tempfile, subprocess, sys, pytest
print(pytest.__file__, __import__("_pytest.config").config.__file__)
d = tempfile.mkdtemp(); os.chdir(d)
for sub in ["", "a", "tests", "testing_other"]:
    os.makedirs(sub or ".", exist_ok=True)
    open(os.path.join(sub or ".", "conftest.py"), "w").write(f"import sys\ndef pytest_configure(config):\n    pass\nprint('LOADED {sub or 'root'}', file=sys.__stderr__)\n")
open("a/test_x.py", "w").write("def test_x():\n    pass\n")
from _pytest.config import PytestPluginManager
from pathlib import Path
for args in [["a"], [], ["--nosuch"]]:
    pm = PytestPluginManager(); seen = []
    pm._loadconftestmodules = lambda anchor, *a, **k: seen.append(os.path.relpath(anchor, d))
    pm._set_initial_conftests(args=args, pyargs=False, noconftest=False, rootpath=Path(d), confcutdir=None, invocation_dir=Path(d), importmode="prepend", consider_namespace_packages=False)
    print("args", args, "anchors", sorted(seen))
