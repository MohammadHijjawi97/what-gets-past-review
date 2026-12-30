# needs a stub src/<pkg>/version.py in the checkout (generated file, absent from a plain worktree)
import ssl, tempfile, os, inspect
import virtualenv.seed.wheels.index as m; print(m.__file__)
print(inspect.signature(ssl.create_default_context))
d = tempfile.mkdtemp(prefix="ss_ca_")
try: print(m._handlers({"cert": d}))
except Exception as e: print(type(e).__name__, e)
