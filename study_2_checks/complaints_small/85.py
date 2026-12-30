import sqlfluff.core.templaters.python as m
print(m.__file__)
ctx = {"foo": "bar", "sqlfluff": {"foo.bar": "foobar", "n.x": 42, "a.b!c": 1}}
for s in ["{foo!r}", "{foo!s}", "{foo.bar}", "{foo.bar!r}", "{foo.bar!s}", "{foo.bar!a}", "{foo.bar:>10}", "{foo.bar!r:>10}", "{foo.bar:!^10}", "{foo.bar!s:!<10}", "{n.x:04d}", "{n.x!r:0>4}", "{foo:.2}", "{foo!r:.2}", "{foo.bar:.3}", "{foo.bar: >9}"]:
    try: out = str(m.PythonTemplater(override_context=ctx).process(in_str=s, fname="f")[0])
    except Exception as e: out = type(e).__name__
    exp = None
    print(repr(s), "->", repr(out))
