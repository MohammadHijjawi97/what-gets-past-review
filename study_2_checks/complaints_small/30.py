import os
import poetry.config.config as c; print(c.__file__)
cfg = c.Config()
for n, s in c.Config.settings.items():
    if s.normalizer is not c.int_normalizer: continue
    env = "POETRY_" + n.upper().replace(".", "_").replace("-", "_")
    os.environ[env] = "0"
    try: r = repr(cfg.get(n))
    except Exception as e: r = f"{type(e).__name__} {e}"
    print(n, "validator('0') =", s.validator("0"), "->", r)
