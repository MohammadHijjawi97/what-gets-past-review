import os
import poetry.config.config as c; print(c.__file__)
cfg = c.Config()
names = [n for n, s in c.Config.settings.items() if s.normalizer is c.int_normalizer]
print("int settings", names, "validators none:", [n for n in names if c.Config.get_validator(n) is None])
print("unknown key validator:", c.Config.get_validator("no.such"))
for n in names:
    env = "POETRY_" + n.upper().replace(".", "_").replace("-", "_")
    os.environ[env] = "3"
    try: print(n, cfg.get(n))
    except Exception as e: print(n, type(e).__name__, e)
