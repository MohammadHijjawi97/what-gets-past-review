import os, sys, pytest
import marimo; print(marimo.__file__)
co = os.environ["CO"]
sys.exit(pytest.main(["-q", "-p", "no:cacheprovider", "-c", co + "/pyproject.toml", "--rootdir", co, co + "/tests/test_loggers.py", "-k", "recreate_deleted", "-rA"]))
