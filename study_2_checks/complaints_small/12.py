import sys; sys.path.append(__file__.rsplit("/", 1)[0]); from ml import *
d, h, lg = make(L.WindowsSafeRotatingFileHandler)
lg.warning("first"); h.rolloverAt = int(time.time()) - 1
with patch.object(h, "rotate", side_effect=PermissionError("locked")):
    print("emit:", run(lambda: lg.warning("second")))
    h.rolloverAt = int(time.time()) - 1; h._retry_at = 0
    print("direct doRollover:", run(h.doRollover))
t = (d / "marimo.log").read_text(); print("both lines in log:", "first" in t and "second" in t)
