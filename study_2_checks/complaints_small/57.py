import isort, isort.output as m
print(m.__file__)
src = "import os.path\nimport collections.abc\nimport concurrent.futures\nimport email.mime.multipart\nimport xml.etree.ElementTree\n"
plain = "import os\nimport sys\nimport json\nimport collections\nimport itertools\nimport functools\nimport subprocess\n"
for cn, c in {"default": {}, "black": {"profile": "black"}}.items():
    for sn, s in {"dotted": src, "plain": plain}.items():
        out = isort.code(s, combine_straight_imports=True, line_length=50, **c)
        try: compile(out, "x", "exec"); ok = "valid"
        except SyntaxError as e: ok = "SYNTAXERROR " + str(e.msg)
        import ast
        names = lambda c: sorted(a.name for n in ast.parse(c).body for a in n.names)
        print(cn, sn, ok, repr(out), "same modules:", names(out) == names(s) if ok == "valid" else "n/a")
