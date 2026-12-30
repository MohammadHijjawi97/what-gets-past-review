# needs a stub src/<pkg>/version.py in the checkout (generated file, absent from a plain worktree)
import tox.util.redact as r; print(r.__file__)
for v in [[""], [str(Exception())], ["a", ""]]:
    print(v, r.redact_argv(v), r.redact_argv(v)[0] == "")
