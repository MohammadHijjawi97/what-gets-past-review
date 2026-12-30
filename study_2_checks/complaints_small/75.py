import pickle, packaging.requirements as m
print(m.__file__)
r = m.Requirement("foo"); print("parsed type", type(r.specifier).__name__, "pickle ok", str(pickle.loads(pickle.dumps(r))))
r.specifier = None
print("str", str(r))
try: pickle.dumps(r); print("None specifier pickles")
except Exception as e: print("None specifier ->", type(e).__name__, e)
