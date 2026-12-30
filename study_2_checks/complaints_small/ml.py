# shared helper for the marimo checks
import logging, sys, io, contextlib, tempfile, os, time
from pathlib import Path
from unittest.mock import patch
import marimo._loggers as L; print(L.__file__)
def make(cls=None):
    d = Path(tempfile.mkdtemp(prefix="ss_ml_"))
    cls = cls or getattr(L, "_MarimoFileHandler", L.TimedRotatingFileHandler)
    h = cls(d / "marimo.log", when="D", interval=1, backupCount=7, encoding="utf-8")
    lg = logging.Logger("x"); lg.addHandler(h)
    return d, h, lg
def run(f):
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        try: f(); crashed = None
        except Exception as e: crashed = repr(e)
    s = err.getvalue()
    return crashed, len(s), ([l for l in s.splitlines() if "Error" in l][:2])
