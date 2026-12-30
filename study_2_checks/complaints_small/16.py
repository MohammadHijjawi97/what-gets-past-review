import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ml import *
import threading
d, h, lg = make(); h.rolloverAt = int(time.time()) - 1
calls = []; owned = []
def bad(*a):
    calls.append(1); owned.append(h.lock._is_owned()); time.sleep(0.01); raise PermissionError
def go():
    for i in range(200): lg.warning("m %s", i)
with patch.object(h, "rotate", bad):
    ts = [threading.Thread(target=go) for _ in range(16)]
    r = run(lambda: ([t.start() for t in ts], [t.join() for t in ts]))
print("result", r, "rotate calls", len(calls), "lock held", all(owned), "lines", len((d / "marimo.log").read_text().splitlines()))
