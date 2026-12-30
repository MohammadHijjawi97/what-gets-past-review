import os, ssl, tempfile, logging
import virtualenv.seed.wheels.index as m; print(m.__file__)
logging.basicConfig(level=logging.WARNING, format="LOG %(message)s")
d = tempfile.mkdtemp(prefix="ss_ca_")
def go(settings):
    try: print("_handlers:", [type(h).__name__ for h in m._handlers(settings)])
    except Exception as e: print("_handlers raises", type(e).__name__, e)
    env = {"PIP_CONFIG_FILE": os.devnull, "PIP_INDEX_URL": "https://127.0.0.1:1/simple/"}
    env.update({"PIP_" + k.upper().replace("-", "_"): v for k, v in settings.items()})
    try: print("yanked_files ->", m.yanked_files("pip", env))
    except Exception as e: print("yanked_files raises", type(e).__name__, e)
