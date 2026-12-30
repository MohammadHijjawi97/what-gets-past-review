import celery.backends.base as b
from celery import Celery
print(b.__file__)
for mr in [0, 2]:
    app = Celery(set_as_current=False)
    app.conf.update(result_backend_always_retry=True, result_backend_max_retries=mr, result_backend_base_sleep_between_retries_ms=1)
    be = b.KeyValueStoreBackend(app); be._sleep = lambda s: None; be.exception_safe_to_retry = lambda e: True
    n = [0]
    def f():
        n[0] += 1
        if n[0] > 50: raise SystemExit("looped")
        raise ValueError("down")
    try: be._ensure_retryable(f)
    except BaseException as e: print("max_retries", mr, "->", type(e).__name__, e, "calls", n[0])
