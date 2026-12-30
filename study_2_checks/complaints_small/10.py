import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ml import *
for cls in (None, L.WindowsSafeRotatingFileHandler):
    d, h, lg = make(cls); h.close(); h.stream = None
    with patch.object(h, "_open", side_effect=PermissionError("denied")):
        print(type(h).__name__, "denied:", run(lambda: [lg.warning("a"), lg.warning("b")]), "stream", h.stream)
    print("after:", run(lambda: lg.warning("c")), "c" in (d / "marimo.log").read_text())
