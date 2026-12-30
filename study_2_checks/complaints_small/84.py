import sqlfluff.core.templaters.python as m
from sqlfluff.core import FluffConfig
print(m.__file__)
cfg = FluffConfig(overrides={"dialect": "ansi", "ignore": "templating", "templater": "python"})
for ctx in [{}, {"sqlfluff": {"e.k": 1}}]:
    for s in ["{a.b}", "x_{a.b}_y", "{a.b!r}", "{a.b!s}", "{a.b:>10}", "{a.b!r:>10}", "{a.b:d}", "{missing:>10}", "{a[k]}", "{a[k][0]}"]:
        try: out = repr(str(m.PythonTemplater(override_context=ctx).process(in_str=s, fname="f", config=cfg)[0]))
        except Exception as e: out = type(e).__name__ + " " + str(e)[:60]
        print(ctx, repr(s), "->", out)
from sqlfluff.core import Linter
try: print("lint", [v.rule_code() for v in Linter(config=cfg).lint_string("SELECT {cols[main][0]} FROM t\n").violations])
except Exception as e: print("lint ->", type(e).__name__, e)
