import celery.backends.base as b
from celery import Celery
print(b.__file__)
for conf in [{}, {"result_backend_max_retries": None}]:
    app = Celery(set_as_current=False)
    app.conf.update(result_backend_always_retry=True, **conf)
    be = b.KeyValueStoreBackend(app); be._sleep = lambda s: None; be.exception_safe_to_retry = lambda e: True
    n = [0]
    def f():
        n[0] += 1
        if n[0] > 5: return "recovered"
        raise ValueError("down")
    try: print(conf, "max_retries=", be.max_retries, "->", be._ensure_retryable(f))
    except BaseException as e: print(conf, "max_retries=", be.max_retries, "->", type(e).__name__, e)
