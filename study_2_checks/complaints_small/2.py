import griffe; print(griffe.__file__)
from griffe import temporary_visited_package as pkg_, Alias
with pkg_("pkg", {"base.py": "class Base:\n    from extdist import thing\n",
                  "sub.py": "from pkg.base import Base\nclass Sub(Base): ...\nclass SubSub(Sub): ...\n",
                  "re.py": "from pkg.sub import Sub as R\n"}) as p:
    for path in ["sub.Sub", "sub.SubSub", "re.R"]:
        m = p[path].all_members["thing"]
        for attr in ("public", "is_public"):
            try: print(path, attr, getattr(m, attr))
            except Exception as e: print(path, attr, type(e).__name__, e)
a = Alias("x", "nowhere.x", inherited=True)
try: print("manual", a.public)
except Exception as e: print("manual", type(e).__name__)
