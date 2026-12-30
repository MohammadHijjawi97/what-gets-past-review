import packaging.pylock as m
from packaging.version import Version
print(m.__file__)
p = m.Pylock.from_dict({"lock-version": "1.0", "created-by": "t", "environments": [], "packages": []})
try: p.validate(); print("validate ok, environments =", p.environments)
except Exception as e: print("validate ->", type(e).__name__, e)
try: print("select ->", list(p.select()))
except Exception as e: print("select ->", type(e).__name__, e)
