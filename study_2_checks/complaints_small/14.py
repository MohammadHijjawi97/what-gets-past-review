import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ml import *
import builtins
real = builtins.open
def deny(f, *a, **k):
    if "marimo.log" in str(f): raise PermissionError("denied")
    return real(f, *a, **k)
d, h, lg = make(); h.close(); h.stream = None
with patch("builtins.open", deny), patch("io.open", deny):
    print("emit with unreadable log:", run(lambda: lg.warning("a")))
    os.environ["XDG_CACHE_HOME"] = str(d)
    print("marimo_logger() at start:", run(lambda: L.marimo_logger().warning("z"))[0])
