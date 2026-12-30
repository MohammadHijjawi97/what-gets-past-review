import nox.project as m
print(m.__file__)
pp = {"project": {"requires-python": ">=3.12"}}
for v in ["3.14.1+t", "3.14+t", "3.14.1"]:
    try: print(v, "->", m.python_versions(pp, max_version=v))
    except Exception as e: print(v, "->", type(e).__name__, e)
