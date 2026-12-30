import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ml import *
print(sys.version.split()[0], "sys.exception exists:", hasattr(sys, "exception"))
for cls in (None, L.WindowsSafeRotatingFileHandler):
    d, h, lg = make(cls); h.close(); h.stream = None
    with patch.object(h, "_open", side_effect=PermissionError("denied")):
        print(type(h).__name__, "reopen denied:", run(lambda: lg.warning("a")))
    h.rolloverAt = int(time.time()) - 1
    with patch.object(h, "rotate", side_effect=PermissionError("locked")):
        print("rotate denied:", run(lambda: lg.warning("b")))
