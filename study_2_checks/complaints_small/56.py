import isort, isort.output as m
from isort.wrap_modes import WrapModes
print(m.__file__)
tail = "# this comment is rather long and pushes the line past the limit ok"
srcs = {"head": f"from os import (  {tail}\n    path as p,\n)\n",
        "head_dotted": f"from os.path import (  {tail}\n    join as j,\n)\n",
        "head_noqa": "from os import (  # noqa: F401 and a long tail of words here to push\n    path as p,\n)\n",
        "head_importword": "from os import (  # we import this as a shortcut. import it here ok\n    path as p,\n)\n",
        "nested": f"from os import path as p  {tail}\n",
        "straight": f"import os.path  {tail}\n"}
cfgs = {"default": {}, "black": {"profile": "black"}, "noqa": {"multi_line_output": WrapModes.NOQA}, "vhi": {"multi_line_output": WrapModes.VERTICAL_HANGING_INDENT}}
for cn, c in cfgs.items():
    for sn, s in srcs.items():
        out = isort.code(s, line_length=60, **c)
        try: compile(out, "x", "exec"); ok = "valid"
        except SyntaxError as e: ok = "SYNTAXERROR " + str(e.msg)
        again = isort.code(out, line_length=60, **c)
        print(cn, sn, ok, "stable" if again == out else "UNSTABLE", repr(out))
# force_single_line: run isort twice on its own output and see if the comment survives
s = "from os import sep as s  # " + "x" * 30 + "\n"
for o in [{"profile": "black"}, {}, {"use_parentheses": True, "include_trailing_comma": True}]:
    a = isort.code(s, line_length=30, force_single_line=True, **o)
    print(o, "run1", repr(a), "run2", repr(isort.code(a, line_length=30, force_single_line=True, **o)))
