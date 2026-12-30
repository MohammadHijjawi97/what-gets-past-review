import os
import poetry.config.config as c; print(c.__file__)
cfg = c.Config()
for n, s in c.Config.settings.items():
    if s.normalizer is not c.int_normalizer: continue
    env = "POETRY_" + n.upper().replace(".", "_").replace("-", "_")
    for v in ["abc", "", "1.5", "0x1", "None", "-1", " 5 ", "9" * 5000]:
        os.environ[env] = v
        try: r = repr(cfg.get(n))[:40]
        except Exception as e: r = type(e).__name__
        print(n, repr(v[:10]), r)
