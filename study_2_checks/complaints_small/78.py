import os, tempfile, dill
import pylint.lint.parallel as par, pylint.lint.pylinter as pl
from pylint.lint import PyLinter
from pylint.reporters.text import TextReporter
from pylint.config.config_initialization import _config_initialization
from pylint.typing import FileItem
import io
print(pl.__file__)
os.chdir(tempfile.mkdtemp())
open("loop.py","w").write("while True:\n    pass\n"); open("rc","w").write("[MAIN]\n")
linter = PyLinter(reporter=TextReporter(io.StringIO())); linter.load_default_plugins()
linter.load_plugin_modules(["pylint.extensions.while_used"])
_config_initialization(linter, ["--disable=all", "--enable=while-used"], config_file="rc")
s = linter._registered_dynamic_plugin_checkers
print("set element types", {type(x).__name__ for x in s}, "size", len(s))
par._worker_initialize(linter=dill.dumps(linter))
w = par._worker_linter
print("worker set", len(w._registered_dynamic_plugin_checkers), "while_used checkers", len(w._checkers["while_used"]))
print([m.symbol for m in par._worker_check_single_file(FileItem("loop", os.path.abspath("loop.py"), "loop"))[4]])
w._deregister_checkers(w._registered_dynamic_plugin_checkers)
print("after deregister: set", len(w._registered_dynamic_plugin_checkers), "while_used", len(w._checkers["while_used"]))
