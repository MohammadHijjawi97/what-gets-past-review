import os, sys, pytest
import agents; print(agents.__file__)
co = os.environ["CO"]
sys.exit(pytest.main(["-q", "-p", "no:cacheprovider", "-c", co + "/pyproject.toml", "--rootdir", co, co + "/tests/models/test_openai_chatcompletions_stream.py", "-k", "preserves_model_and_usage_on_truncation", "-rA"]))
